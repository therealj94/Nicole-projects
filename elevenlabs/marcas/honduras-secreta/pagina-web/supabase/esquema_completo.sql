-- Honduras Secreta · esquema completo de la base de datos
-- Pegar en Supabase → SQL Editor → New query → Run (una sola vez, en un proyecto vacío).

-- ===== esquema_inicial =====
-- Catálogos
create table public.episodes (
  id text primary key,
  title text not null,
  series text not null,
  descr text check (char_length(descr) <= 120),
  img text check (char_length(img) <= 60),
  youtube_id text check (youtube_id ~ '^[A-Za-z0-9_-]{11}$'),
  duration_s int check (duration_s between 0 and 14400),
  sort int not null default 100,
  active boolean not null default true,
  created_at timestamptz not null default now()
);
create table public.rewards (
  id int primary key,
  title text not null,
  description text,
  cost int not null check (cost > 0),
  active boolean not null default true
);

-- Perfiles
create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  name text check (char_length(name) <= 40),
  avatar text check (char_length(avatar) <= 40),
  country text check (char_length(country) <= 2),
  notif jsonb,
  is_admin boolean not null default false,
  watch_tick_at timestamptz,
  guest_claimed boolean not null default false,
  created_at timestamptz not null default now()
);

create table public.episode_views (
  user_id uuid not null references public.profiles(id) on delete cascade,
  episode_id text not null references public.episodes(id),
  created_at timestamptz not null default now(),
  primary key (user_id, episode_id)
);

create table public.coupons (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  reward_id int not null references public.rewards(id),
  cost int not null,
  code text not null unique,
  used_at timestamptz,
  created_at timestamptz not null default now()
);

-- Minutos vistos por usuario y episodio (validados por el servidor)
create table public.watch (
  user_id uuid not null references public.profiles(id) on delete cascade,
  episode_id text not null references public.episodes(id) on delete cascade,
  watched_s int not null default 0,
  credited_min int not null default 0,
  max_pos_s int not null default 0,
  completed_at timestamptz,
  updated_at timestamptz not null default now(),
  primary key (user_id, episode_id)
);

-- Libro de puntos: cada punto ganado queda registrado
create table public.points_log (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  amount int not null check (amount > 0),
  kind text not null check (kind in ('min','bonus','guest','extra')),
  episode_id text references public.episodes(id) on delete set null,
  created_at timestamptz not null default now()
);
create index points_log_user_idx on public.points_log (user_id, created_at desc);

create table public.events (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  session_id text check (char_length(session_id) <= 64),
  user_id uuid references auth.users(id) on delete set null,
  type text not null check (char_length(type) <= 32),
  target text check (char_length(target) <= 120),
  country text check (char_length(country) <= 2),
  device text check (char_length(device) <= 16),
  os text check (char_length(os) <= 16),
  browser text check (char_length(browser) <= 16),
  referrer text check (char_length(referrer) <= 120),
  lang text check (char_length(lang) <= 12),
  standalone boolean
);
create index events_created_idx on public.events (created_at desc);
create index events_type_idx on public.events (type, created_at desc);
create index episode_views_ep_idx on public.episode_views (episode_id);
create index coupons_user_idx on public.coupons (user_id);

-- Perfil automático al registrarse
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profiles (id, name, avatar, country)
  values (
    new.id,
    left(coalesce(new.raw_user_meta_data->>'name', ''), 40),
    left(coalesce(new.raw_user_meta_data->>'avatar', 'hero'), 40),
    upper(left(coalesce(new.raw_user_meta_data->>'country', ''), 2))
  );
  return new;
end $$;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Ayudantes
create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select is_admin from public.profiles where id = auth.uid()), false)
$$;

create or replace function public.my_points()
returns int language sql stable security definer set search_path = '' as $$
  select coalesce((select sum(amount) from public.points_log where user_id = auth.uid()), 0)::int
       - coalesce((select sum(cost) from public.coupons where user_id = auth.uid()), 0)::int
$$;

-- Puntos ganados hoy (hora de Honduras), para el máximo diario
create or replace function public.points_today(uid uuid)
returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::int from public.points_log
  where user_id = uid and (created_at at time zone 'America/Tegucigalpa')::date = (now() at time zone 'America/Tegucigalpa')::date
$$;

-- La app avisa cada ~30 s cuántos segundos se vieron. El servidor nunca acepta
-- más tiempo del que pasó de verdad ni más de lo que dura el video.
-- Reglas: 1 punto por minuto (cada minuto de cada video cuenta una vez), máximo 60 puntos por día.
create or replace function public.watch_tick(ep text, sec int, pos int default 0)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); d int; w public.watch%rowtype; last timestamptz; allow int; got int; credit int; today int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select duration_s into d from public.episodes where id = ep and active and youtube_id is not null and duration_s > 0;
  if d is null then raise exception 'Episodio sin video'; end if;
  select watch_tick_at into last from public.profiles where id = uid;
  allow := least(greatest(coalesce(sec, 0), 0), 45,
                 coalesce(ceil(extract(epoch from now() - last))::int + 3, 45));
  insert into public.watch (user_id, episode_id) values (uid, ep) on conflict do nothing;
  select * into w from public.watch where user_id = uid and episode_id = ep for update;
  got := least(d, w.watched_s + greatest(allow, 0));
  today := public.points_today(uid);
  credit := greatest(0, least(got / 60 - w.credited_min, 60 - today));
  update public.watch set watched_s = got, credited_min = credited_min + credit,
    max_pos_s = greatest(max_pos_s, least(greatest(coalesce(pos, 0), 0), d)), updated_at = now()
    where user_id = uid and episode_id = ep;
  update public.profiles set watch_tick_at = now() where id = uid;
  if credit > 0 then insert into public.points_log (user_id, amount, kind, episode_id) values (uid, credit, 'min', ep); end if;
  return jsonb_build_object('credited', credit, 'points', public.my_points(), 'watched_s', got, 'duration_s', d,
    'credited_min', w.credited_min + credit, 'today', today + credit);
end $$;

-- Bono de 5 puntos al terminar el episodio (una vez; se exige haber visto al menos el 85 %)
create or replace function public.watch_complete(ep text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); d int; w public.watch%rowtype; bonus int := 0;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select duration_s into d from public.episodes where id = ep and active and duration_s > 0;
  select * into w from public.watch where user_id = uid and episode_id = ep for update;
  if d is null or w.user_id is null or w.watched_s < d * 0.85 then
    return jsonb_build_object('bonus', 0, 'points', public.my_points(), 'ok', false);
  end if;
  if w.completed_at is null then
    bonus := greatest(0, least(5, 60 - public.points_today(uid)));
    update public.watch set completed_at = now() where user_id = uid and episode_id = ep;
    insert into public.episode_views (user_id, episode_id) values (uid, ep) on conflict do nothing;
    if bonus > 0 then insert into public.points_log (user_id, amount, kind, episode_id) values (uid, bonus, 'bonus', ep); end if;
  end if;
  return jsonb_build_object('bonus', bonus, 'points', public.my_points(), 'ok', true);
end $$;

-- Al crear la cuenta, los minutos vistos como visitante pasan a la cuenta (una sola vez, máximo 60 puntos)
create or replace function public.claim_guest(items jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); it jsonb; d int; ws int; m int; total int := 0; n int := 0;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  if (select guest_claimed from public.profiles where id = uid) then
    return jsonb_build_object('added', 0, 'points', public.my_points());
  end if;
  for it in select * from jsonb_array_elements(coalesce(items, '[]'::jsonb)) limit 50 loop
    select duration_s into d from public.episodes where id = it->>'ep' and active and duration_s > 0;
    continue when d is null or exists (select 1 from public.watch where user_id = uid and episode_id = it->>'ep');
    ws := least(d, greatest(0, coalesce((it->>'w')::int, 0)));
    m := ws / 60 + case when ws >= d * 0.85 then 5 else 0 end;
    m := least(m, 60 - total);
    insert into public.watch (user_id, episode_id, watched_s, credited_min, completed_at)
      values (uid, it->>'ep', ws, ws / 60, case when ws >= d * 0.85 then now() end);
    if ws >= d * 0.85 then insert into public.episode_views (user_id, episode_id) values (uid, it->>'ep') on conflict do nothing; end if;
    total := total + greatest(m, 0);
    exit when total >= 60;
  end loop;
  update public.profiles set guest_claimed = true where id = uid;
  if total > 0 then insert into public.points_log (user_id, amount, kind) values (uid, total, 'guest'); end if;
  return jsonb_build_object('added', total, 'points', public.my_points());
end $$;

create or replace function public.redeem(rid int)
returns text language plpgsql security definer set search_path = '' as $$
declare c int; code text;
begin
  if auth.uid() is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(auth.uid()::text));
  select cost into c from public.rewards where id = rid and active;
  if c is null then raise exception 'Recompensa no válida'; end if;
  if public.my_points() < c then raise exception 'No tienes puntos suficientes'; end if;
  code := 'HS-' || upper(substr(md5(gen_random_uuid()::text), 1, 6));
  insert into public.coupons (user_id, reward_id, cost, code) values (auth.uid(), rid, c, code);
  return code;
end $$;

-- Seguridad (RLS)
alter table public.episodes enable row level security;
alter table public.rewards enable row level security;
alter table public.profiles enable row level security;
alter table public.episode_views enable row level security;
alter table public.coupons enable row level security;
alter table public.watch enable row level security;
alter table public.points_log enable row level security;
alter table public.events enable row level security;

create policy "episodios visibles" on public.episodes for select using (true);
create policy "recompensas visibles" on public.rewards for select using (true);
create policy "ver mi perfil" on public.profiles for select to authenticated using (id = (select auth.uid()) or (select public.is_admin()));
create policy "editar mi perfil" on public.profiles for update to authenticated using (id = (select auth.uid())) with check (id = (select auth.uid()));
create policy "ver mis episodios" on public.episode_views for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
create policy "ver mis cupones" on public.coupons for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
create policy "ver mis minutos" on public.watch for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
create policy "ver mis puntos" on public.points_log for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
create policy "registrar eventos" on public.events for insert to anon, authenticated
  with check (user_id is null or user_id = (select auth.uid()));
create policy "admin ve eventos" on public.events for select to authenticated using ((select public.is_admin()));

-- Nadie cambia is_admin desde la app
revoke update on public.profiles from anon, authenticated;
grant update (name, avatar, notif, country) on public.profiles to authenticated;
revoke all on function public.redeem(int) from anon, public;
grant execute on function public.redeem(int) to authenticated;
revoke all on function public.watch_tick(text,int,int) from anon, public;
revoke all on function public.watch_complete(text) from anon, public;
revoke all on function public.claim_guest(jsonb) from anon, public;
revoke all on function public.points_today(uuid) from anon, authenticated, public;
grant execute on function public.watch_tick(text,int,int) to authenticated;
grant execute on function public.watch_complete(text) to authenticated;
grant execute on function public.claim_guest(jsonb) to authenticated;

-- Datos iniciales
insert into public.episodes (id, title, series, descr, img, sort) values
 ('nav3','Navidad catracha: 3 maneras','Colmillín y sus amigos','Chimeneas, posadas y Wanaragua','m_navidad',1),
 ('amap','El secreto de Amapala','Colmillín y sus amigos','Don Amapo cuenta su historia','m_amapala',2),
 ('talg','Cuevas de Talgua','Colmillín y sus amigos','Las calaveras que brillan','m_talgua',3),
 ('yoj','Lago de Yojoa','Colmillín y sus amigos','Un secreto maya bajo el agua','m_yojoa',4),
 ('val','Valle de Ángeles','Colmillín y sus amigos','Un pueblo colonial de artistas','m_valle',5),
 ('plat','Río Plátano','Colmillín y sus amigos','Apawsa y la biosfera','m_platano',6),
 ('len','Los lencas','Pueblos de Honduras','Barro, maíz y tradición','m_lencas',7),
 ('isl','Los isleños','Pueblos de Honduras','Honduras también habla inglés','m_islenos',8),
 ('wan','Wanaragua','Pueblos de Honduras','La danza de las máscaras','m_wanaragua',9),
 ('omo','Fuerte de Omoa','Rutas secretas','Secretos de la fortaleza','m_omoa',10),
 ('cop','El reino de Copán','Kevin y las estatuas','Partes 1 y 2','m_copan',11),
 ('roa','Arrecife de Roatán','Rutas secretas','Partes 1 y 2','m_roatan',12);
insert into public.rewards (id, title, description, cost) values
 (0,'10% de descuento','En cualquier producto de la tienda',30),
 (1,'Stickers gratis','Un paquete de stickers de los personajes',60),
 (2,'20% de descuento','En peluches y libros',100),
 (3,'Peluche a mitad de precio','50% en el peluche de Colmillín',160);

-- ===== funciones_admin =====
create or replace function public.admin_stats(days int default 30)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare since timestamptz := now() - make_interval(days => greatest(1, least(days, 365))); r jsonb;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  with ev as (select * from public.events where created_at >= since)
  select jsonb_build_object(
    'since', since,
    'totals', jsonb_build_object(
      'visits', (select count(*) from ev where type = 'visit'),
      'visitors', (select count(distinct session_id) from ev),
      'clicks', (select count(*) from ev where type not in ('visit')),
      'users_total', (select count(*) from public.profiles),
      'users_new', (select count(*) from public.profiles where created_at >= since),
      'completions', (select count(*) from public.episode_views where created_at >= since),
      'points_issued', (select coalesce(sum(amount),0) from public.points_log where created_at >= since),
      'watch_minutes', (select count(*) from ev where type = 'watch_min'),
      'watch_viewers', (select count(distinct session_id) from ev where type = 'watch_min'),
      'coupons', (select count(*) from public.coupons where created_at >= since),
      'points_redeemed', (select coalesce(sum(cost),0) from public.coupons where created_at >= since),
      'installs', (select count(*) from ev where type = 'install'),
      'app_visits', (select count(*) from ev where type = 'visit' and standalone),
      'notif_optins', (select count(*) from ev where type = 'notif_optin'),
      'contacts', (select count(*) from ev where type = 'operator_contact'),
      'countries', (select count(distinct country) from ev where coalesce(country,'') <> '')
    ),
    'daily', (select coalesce(jsonb_agg(d order by d.day), '[]') from (
        select g::date as day,
          (select count(*) from ev where type = 'visit' and (created_at at time zone 'America/Tegucigalpa')::date = g::date) as visits,
          (select count(distinct session_id) from ev where (created_at at time zone 'America/Tegucigalpa')::date = g::date) as visitors,
          (select count(*) from ev where type not in ('visit') and (created_at at time zone 'America/Tegucigalpa')::date = g::date) as clicks,
          (select count(*) from public.profiles where (created_at at time zone 'America/Tegucigalpa')::date = g::date) as signups,
          (select count(*) from public.episode_views where (created_at at time zone 'America/Tegucigalpa')::date = g::date) as completions
        from generate_series((since at time zone 'America/Tegucigalpa')::date, (now() at time zone 'America/Tegucigalpa')::date, interval '1 day') g) d),
    'countries', (select coalesce(jsonb_agg(x order by x.visitors desc), '[]') from (
        select coalesce(nullif(country,''),'??') as country, count(distinct session_id) as visitors, count(*) filter (where type = 'visit') as visits, count(*) filter (where type <> 'visit') as clicks
        from ev group by 1) x),
    'devices', (select coalesce(jsonb_agg(x order by x.n desc), '[]') from (select coalesce(device,'?') as k, count(distinct session_id) as n from ev group by 1) x),
    'os', (select coalesce(jsonb_agg(x order by x.n desc), '[]') from (select coalesce(os,'?') as k, count(distinct session_id) as n from ev group by 1) x),
    'browsers', (select coalesce(jsonb_agg(x order by x.n desc), '[]') from (select coalesce(browser,'?') as k, count(distinct session_id) as n from ev group by 1) x),
    'referrers', (select coalesce(jsonb_agg(x order by x.n desc), '[]') from (select coalesce(nullif(referrer,''),'Directo') as k, count(*) as n from ev where type = 'visit' group by 1 order by 2 desc limit 15) x),
    'hours', (select coalesce(jsonb_agg(x order by x.h), '[]') from (select extract(hour from created_at at time zone 'America/Tegucigalpa')::int as h, count(*) as n from ev group by 1) x),
    'episodes', (select coalesce(jsonb_agg(x order by x.completions desc, x.plays desc), '[]') from (
        select e.id, e.title, e.series,
          (select count(*) from ev where type = 'episode_play' and target = e.id) as plays,
          (select count(*) from public.episode_views v where v.episode_id = e.id and v.created_at >= since) as completions
        from public.episodes e) x),
    'actions', (select coalesce(jsonb_agg(x order by x.n desc), '[]') from (select type as k, count(*) as n from ev group by 1) x),
    'targets', (select coalesce(jsonb_agg(x order by x.n desc), '[]') from (
        select type, target, count(*) as n from ev where type in ('operator_contact','operator_save','dest_select','product_notify','tab','search','chat_msg','itinerary','product_order','news_open') and coalesce(target,'') <> ''
        group by 1,2 order by 3 desc limit 150) x),
    'rewards', (select coalesce(jsonb_agg(x order by x.n desc), '[]') from (
        select r.title, count(c.id) as n from public.rewards r left join public.coupons c on c.reward_id = r.id and c.created_at >= since group by r.title) x),
    'watch_eps', (select coalesce(jsonb_agg(x order by x.minutes desc, x.sort), '[]') from (
        select e.id, e.title, e.sort, e.duration_s, e.youtube_id is not null as has_video,
          (select count(*) from ev where type = 'watch_min' and target = e.id) as minutes,
          (select count(distinct session_id) from ev where type = 'watch_min' and target = e.id) as viewers,
          (select count(*) from public.episode_views v where v.episode_id = e.id and v.created_at >= since) as completions,
          (select coalesce(jsonb_agg(jsonb_build_object('m', h.m, 'n', h.n) order by h.m), '[]') from (
             select split_part(target, '|', 2)::int as m, count(*) as n from ev
             where type = 'watch_stop' and split_part(target, '|', 1) = e.id and split_part(target, '|', 2) ~ '^[0-9]{1,3}$'
             group by 1) h) as dropoff
        from public.episodes e) x)
  ) into r;
  return r;
end $$;

create or replace function public.admin_users()
returns table (id uuid, email text, name text, avatar text, country text, is_admin boolean, points int, minutes int, episodes int, coupons int, created_at timestamptz, last_sign_in timestamptz, confirmed boolean)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query
  select p.id, u.email::text, p.name, p.avatar, p.country, p.is_admin,
    (coalesce((select sum(l.amount) from public.points_log l where l.user_id = p.id),0)
     - coalesce((select sum(c.cost) from public.coupons c where c.user_id = p.id),0))::int,
    (coalesce((select sum(w.watched_s) from public.watch w where w.user_id = p.id),0) / 60)::int,
    (select count(*) from public.episode_views v where v.user_id = p.id)::int,
    (select count(*) from public.coupons c where c.user_id = p.id)::int,
    p.created_at, u.last_sign_in_at, u.email_confirmed_at is not null
  from public.profiles p join auth.users u on u.id = p.id
  order by p.created_at desc;
end $$;

create or replace function public.admin_recent(n int default 100)
returns table (created_at timestamptz, type text, target text, country text, device text, os text, user_name text)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query
  select e.created_at, e.type, e.target, e.country, e.device, e.os, p.name
  from public.events e left join public.profiles p on p.id = e.user_id
  order by e.created_at desc limit least(greatest(n,1), 500);
end $$;

create or replace function public.admin_coupons()
returns table (id bigint, code text, reward text, cost int, user_name text, email text, created_at timestamptz, used_at timestamptz)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query
  select c.id, c.code, r.title, c.cost, p.name, u.email::text, c.created_at, c.used_at
  from public.coupons c join public.rewards r on r.id = c.reward_id
  join public.profiles p on p.id = c.user_id join auth.users u on u.id = c.user_id
  order by c.created_at desc limit 500;
end $$;

create or replace function public.admin_use_coupon(cid bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  update public.coupons set used_at = coalesce(used_at, now()) where id = cid;
end $$;

create or replace function public.admin_set_admin(uid uuid, val boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if uid = auth.uid() and not val then raise exception 'No puedes quitarte el acceso a ti mismo'; end if;
  update public.profiles set is_admin = val where id = uid;
end $$;

-- Episodios: el panel admin pega el enlace de YouTube y la duración
create or replace function public.admin_episodes()
returns setof public.episodes language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select * from public.episodes order by sort, created_at;
end $$;

create or replace function public.admin_save_episode(p_id text, p_title text, p_series text, p_descr text, p_youtube text, p_duration int, p_sort int, p_active boolean)
returns text language plpgsql security definer set search_path = '' as $$
declare nid text := nullif(trim(p_id), '');
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p_title), '') = '' or coalesce(trim(p_series), '') = '' then raise exception 'Falta el título o la serie'; end if;
  if nid is null then nid := 'e' || substr(md5(gen_random_uuid()::text), 1, 7); end if;
  insert into public.episodes (id, title, series, descr, youtube_id, duration_s, sort, active)
  values (nid, left(trim(p_title), 80), left(trim(p_series), 60), left(nullif(trim(p_descr), ''), 120), nullif(p_youtube, ''), p_duration, coalesce(p_sort, 100), coalesce(p_active, true))
  on conflict (id) do update set title = excluded.title, series = excluded.series, descr = excluded.descr,
    youtube_id = excluded.youtube_id, duration_s = excluded.duration_s, sort = excluded.sort, active = excluded.active;
  return nid;
end $$;

do $$ declare f text; begin
  foreach f in array array['admin_stats(int)','admin_users()','admin_recent(int)','admin_coupons()','admin_use_coupon(bigint)','admin_set_admin(uuid,boolean)','my_points()','admin_episodes()','admin_save_episode(text,text,text,text,text,int,int,boolean)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
revoke all on function public.handle_new_user() from anon, authenticated, public;

-- ===== cerrar_is_admin_anon =====
revoke all on function public.is_admin() from anon, public; grant execute on function public.is_admin() to authenticated;


-- ===== 02_lugares_empresas =====
-- Honduras Secreta · lugares, empresas aliadas, Pasaporte Secreto y solicitudes de negocios.
-- Se puede correr más de una vez sin dañar nada.

create table if not exists public.places (
  id text primary key check (id ~ '^[a-z0-9-]{2,40}$'),
  name text not null check (char_length(name) <= 60),
  dept text check (char_length(dept) <= 40),
  zone text not null default 'centro' check (zone in ('occidente','norte','islas','centro','sur','oriente','mosquitia')),
  tags text[] not null default '{}',
  descr text check (char_length(descr) <= 300),
  highlights text[] not null default '{}',
  img text check (char_length(img) <= 400),
  episode_id text references public.episodes(id) on delete set null,
  days int not null default 1 check (days between 1 and 5),
  sort int not null default 100,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.operators (
  id bigint generated always as identity primary key,
  place_id text not null references public.places(id) on delete cascade,
  name text not null check (char_length(name) <= 80),
  type text not null default 'Tour' check (type in ('Hotel','Tour','Restaurante','Transporte','Tienda','Otro')),
  descr text check (char_length(descr) <= 300),
  whatsapp text check (whatsapp ~ '^[0-9]{8,15}$'),
  phone text check (char_length(phone) <= 30),
  website text check (char_length(website) <= 200),
  instagram text check (char_length(instagram) <= 60),
  img text check (char_length(img) <= 400),
  price int check (price between 1 and 3),
  ally boolean not null default false,
  stamp_code text unique default upper(substr(md5(gen_random_uuid()::text), 1, 8)),
  stamp_points int not null default 20 check (stamp_points between 0 and 100),
  sort int not null default 100,
  active boolean not null default true,
  created_at timestamptz not null default now()
);
create index if not exists operators_place_idx on public.operators (place_id);

create table if not exists public.stamps (
  user_id uuid not null references public.profiles(id) on delete cascade,
  operator_id bigint not null references public.operators(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, operator_id)
);

create table if not exists public.leads (
  id bigint generated always as identity primary key,
  business text not null check (char_length(business) between 2 and 80),
  contact text not null check (char_length(contact) between 2 and 80),
  whatsapp text check (char_length(whatsapp) <= 20),
  place text check (char_length(place) <= 60),
  type text check (char_length(type) <= 20),
  note text check (char_length(note) <= 400),
  status text not null default 'nuevo' check (status in ('nuevo','contactado','aliado','descartado')),
  created_at timestamptz not null default now()
);

-- El libro de puntos acepta sellos del pasaporte
alter table public.points_log drop constraint if exists points_log_kind_check;
alter table public.points_log add constraint points_log_kind_check check (kind in ('min','bonus','guest','extra','stamp'));

alter table public.places enable row level security;
alter table public.operators enable row level security;
alter table public.stamps enable row level security;
alter table public.leads enable row level security;

drop policy if exists "lugares visibles" on public.places;
create policy "lugares visibles" on public.places for select to anon using (active);
drop policy if exists "lugares visibles admin" on public.places;
create policy "lugares visibles admin" on public.places for select to authenticated using (active or (select public.is_admin()));
drop policy if exists "empresas visibles" on public.operators;
create policy "empresas visibles" on public.operators for select to anon using (active);
drop policy if exists "empresas visibles admin" on public.operators;
create policy "empresas visibles admin" on public.operators for select to authenticated using (active or (select public.is_admin()));
drop policy if exists "ver mis sellos" on public.stamps;
create policy "ver mis sellos" on public.stamps for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "enviar solicitud" on public.leads;
create policy "enviar solicitud" on public.leads for insert to anon, authenticated with check (status = 'nuevo');
drop policy if exists "admin ve solicitudes" on public.leads;
create policy "admin ve solicitudes" on public.leads for select to authenticated using ((select public.is_admin()));

-- El código del sello nunca se muestra al público (solo el admin lo ve, para imprimir el QR)
revoke select on public.operators from anon, authenticated;
grant select (id, place_id, name, type, descr, whatsapp, phone, website, instagram, img, price, ally, stamp_points, sort, active) on public.operators to anon, authenticated;
revoke insert, update, delete on public.places, public.operators, public.stamps from anon, authenticated;
revoke update, delete on public.leads from anon, authenticated;

-- Sello del Pasaporte Secreto: el turista escanea el QR de la empresa aliada
create or replace function public.stamp(code text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); o public.operators%rowtype; pts int := 0;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into o from public.operators where stamp_code = upper(trim(code)) and active and ally;
  if o.id is null then raise exception 'Código no válido'; end if;
  if exists (select 1 from public.stamps where user_id = uid and operator_id = o.id) then
    return jsonb_build_object('new', false, 'operator', o.name, 'place', o.place_id, 'points', public.my_points(), 'added', 0);
  end if;
  insert into public.stamps (user_id, operator_id) values (uid, o.id);
  pts := o.stamp_points;
  if pts > 0 then insert into public.points_log (user_id, amount, kind) values (uid, pts, 'stamp'); end if;
  return jsonb_build_object('new', true, 'operator', o.name, 'place', o.place_id, 'points', public.my_points(), 'added', pts);
end $$;

-- Admin
create or replace function public.admin_operators()
returns table (id bigint, place_id text, name text, type text, descr text, whatsapp text, phone text, website text, instagram text, img text,
  price int, ally boolean, stamp_code text, stamp_points int, sort int, active boolean, stamps int, contacts int)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select o.id, o.place_id, o.name, o.type, o.descr, o.whatsapp, o.phone, o.website, o.instagram, o.img, o.price, o.ally,
    o.stamp_code, o.stamp_points, o.sort, o.active,
    (select count(*) from public.stamps s where s.operator_id = o.id)::int,
    (select count(*) from public.events e where e.type = 'operator_contact' and e.target = o.id::text)::int
  from public.operators o order by o.place_id, o.sort, o.name;
end $$;

create or replace function public.admin_save_place(p jsonb)
returns text language plpgsql security definer set search_path = '' as $$
declare nid text := nullif(trim(p->>'id'), '');
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'name'), '') = '' then raise exception 'Falta el nombre'; end if;
  if nid is null then
    nid := trim(both '-' from regexp_replace(lower(translate(p->>'name', 'áéíóúüñÁÉÍÓÚÜÑ', 'aeiouunaeiouun')), '[^a-z0-9]+', '-', 'g'));
    nid := left(nid, 36);
    if exists (select 1 from public.places where id = nid) then nid := left(nid, 32) || '-' || substr(md5(random()::text), 1, 3); end if;
  end if;
  insert into public.places (id, name, dept, zone, tags, descr, highlights, img, episode_id, days, sort, active)
  values (nid, trim(p->>'name'), nullif(p->>'dept', ''), coalesce(nullif(p->>'zone', ''), 'centro'),
    coalesce(array(select jsonb_array_elements_text(p->'tags')), '{}'), nullif(p->>'descr', ''),
    coalesce(array(select jsonb_array_elements_text(p->'highlights')), '{}'), nullif(p->>'img', ''),
    nullif(p->>'episode_id', ''), coalesce((p->>'days')::int, 1), coalesce((p->>'sort')::int, 100), coalesce((p->>'active')::boolean, true))
  on conflict (id) do update set name = excluded.name, dept = excluded.dept, zone = excluded.zone, tags = excluded.tags, descr = excluded.descr,
    highlights = excluded.highlights, img = excluded.img, episode_id = excluded.episode_id, days = excluded.days, sort = excluded.sort, active = excluded.active;
  return nid;
end $$;

create or replace function public.admin_save_operator(p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare oid bigint := nullif(p->>'id', '')::bigint; wa text := nullif(regexp_replace(coalesce(p->>'whatsapp', ''), '[^0-9]', '', 'g'), '');
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'name'), '') = '' or coalesce(p->>'place_id', '') = '' then raise exception 'Falta el nombre o el lugar'; end if;
  if wa is not null and char_length(wa) = 8 then wa := '504' || wa; end if;
  if oid is null then
    insert into public.operators (place_id, name, type, descr, whatsapp, phone, website, instagram, img, price, ally, stamp_points, sort, active)
    values (p->>'place_id', trim(p->>'name'), coalesce(nullif(p->>'type', ''), 'Tour'), nullif(p->>'descr', ''), wa, nullif(p->>'phone', ''),
      nullif(p->>'website', ''), nullif(ltrim(p->>'instagram', '@'), ''), nullif(p->>'img', ''), nullif(p->>'price', '')::int,
      coalesce((p->>'ally')::boolean, false), coalesce((p->>'stamp_points')::int, 20), coalesce((p->>'sort')::int, 100), coalesce((p->>'active')::boolean, true))
    returning id into oid;
  else
    update public.operators set place_id = p->>'place_id', name = trim(p->>'name'), type = coalesce(nullif(p->>'type', ''), 'Tour'), descr = nullif(p->>'descr', ''),
      whatsapp = wa, phone = nullif(p->>'phone', ''), website = nullif(p->>'website', ''), instagram = nullif(ltrim(p->>'instagram', '@'), ''),
      img = nullif(p->>'img', ''), price = nullif(p->>'price', '')::int, ally = coalesce((p->>'ally')::boolean, false),
      stamp_points = coalesce((p->>'stamp_points')::int, 20), sort = coalesce((p->>'sort')::int, 100), active = coalesce((p->>'active')::boolean, true)
    where id = oid;
  end if;
  return oid;
end $$;

create or replace function public.admin_delete(kind text, key text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if kind = 'place' then delete from public.places where id = key;
  elsif kind = 'operator' then delete from public.operators where id = key::bigint;
  elsif kind = 'lead' then delete from public.leads where id = key::bigint;
  else raise exception 'Tipo no válido'; end if;
end $$;

create or replace function public.admin_leads()
returns setof public.leads language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select * from public.leads order by created_at desc limit 500;
end $$;

create or replace function public.admin_lead_status(lid bigint, st text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  update public.leads set status = st where id = lid;
end $$;

do $$ declare f text; begin
  foreach f in array array['stamp(text)','admin_operators()','admin_save_place(jsonb)','admin_save_operator(jsonb)','admin_delete(text,text)','admin_leads()','admin_lead_status(bigint,text)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;

-- Fotos subidas desde el panel (carpeta pública "media")
do $$ begin
  if exists (select 1 from pg_namespace where nspname = 'storage') then
    insert into storage.buckets (id, name, public) values ('media', 'media', true) on conflict (id) do update set public = true;
    drop policy if exists "admin sube fotos" on storage.objects;
    create policy "admin sube fotos" on storage.objects for insert to authenticated with check (bucket_id = 'media' and (select public.is_admin()));
    drop policy if exists "admin cambia fotos" on storage.objects;
    create policy "admin cambia fotos" on storage.objects for update to authenticated using (bucket_id = 'media' and (select public.is_admin()));
    drop policy if exists "admin borra fotos" on storage.objects;
    create policy "admin borra fotos" on storage.objects for delete to authenticated using (bucket_id = 'media' and (select public.is_admin()));
  end if;
end $$;

-- Lugares iniciales (datos de las investigaciones de los episodios). Las empresas se agregan desde el panel.
insert into public.places (id, name, dept, zone, tags, descr, highlights, img, episode_id, days, sort) values
 ('copan-ruinas','Copán Ruinas','Copán','occidente','{historia,cultura}',
  'Pueblo de calles empedradas junto a la gran ciudad maya de Copán, Patrimonio de la Humanidad.',
  '{"Parque Arqueológico de Copán y la Escalinata de los Jeroglíficos","Réplica del templo Rosalila en el Museo de Escultura","Caminar el pueblo colonial y su parque central"}','d_copan','cop',2,1),
 ('roatan','Roatán','Islas de la Bahía','islas','{playa,naturaleza,aventura,cultura}',
  'La isla más grande de las Islas de la Bahía, frente al Sistema Arrecifal Mesoamericano.',
  '{"Snorkel o buceo en el arrecife","Playas de arena blanca y aguas turquesa","Conocer la cultura isleña de habla inglesa"}','d_roatan','roa',3,2),
 ('omoa','Omoa','Cortés','norte','{historia,playa}',
  'Pueblo costero del Caribe con la Fortaleza de San Fernando, construida en el siglo XVIII.',
  '{"Recorrer la Fortaleza de San Fernando de Omoa","Atardecer en la playa de Omoa","Probar comida de mar del Caribe hondureño"}','d_omoa','omo',1,3),
 ('lago-yojoa','Lago de Yojoa','Cortés, Comayagua y Santa Bárbara','centro','{naturaleza,historia,aventura}',
  'El lago natural más grande de Honduras, rodeado de montañas, sitios arqueológicos y cascadas.',
  '{"Paseo en lancha por el lago","Sitio arqueológico Los Naranjos","Cascada de Pulhapanzak, muy cerca del lago"}','d_yojoa','yoj',2,4),
 ('cuevas-talgua','Cuevas de Talgua','Olancho','oriente','{historia,aventura,naturaleza}',
  'Cerca de Catacamas, guardan la famosa Cueva de las Calaveras Brillantes.',
  '{"Recorrido guiado por las cuevas","Conocer la historia de las Calaveras Brillantes","Naturaleza de Olancho"}','d_talgua','talg',1,5),
 ('amapala','Amapala','Valle','sur','{playa,cultura,naturaleza}',
  'Pueblo histórico en la Isla del Tigre, en el Golfo de Fonseca.',
  '{"Vuelta a la Isla del Tigre","Playas del Golfo de Fonseca","Pueblo y muelle históricos"}','d_amapala','amap',1,6),
 ('valle-angeles','Valle de Ángeles','Francisco Morazán','centro','{cultura,compras,historia}',
  'Pueblo colonial de artesanos muy cerca de Tegucigalpa.',
  '{"Calles coloniales y su iglesia","Tiendas de artesanías","Comida típica en el pueblo"}','d_valle','val',1,7),
 ('rio-platano','Río Plátano','Gracias a Dios y Colón','mosquitia','{naturaleza,aventura,cultura}',
  'La Reserva de la Biosfera del Río Plátano, Patrimonio de la Humanidad por la UNESCO, en La Mosquitia.',
  '{"Selva tropical y vida silvestre","Viaje por río con guías locales","Cultura de los pueblos de La Mosquitia"}','d_platano','plat',3,8)
on conflict (id) do nothing;


-- ===== 03_tienda_novedades =====
-- Honduras Secreta · tienda, novedades (campanita) y ajustes. Se puede correr más de una vez.

create table if not exists public.products (
  id bigint generated always as identity primary key,
  name text not null check (char_length(name) <= 80),
  descr text check (char_length(descr) <= 300),
  price numeric(10,2) check (price >= 0),
  img text check (char_length(img) <= 400),
  status text not null default 'venta' check (status in ('venta','pronto','agotado')),
  sort int not null default 100,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.news (
  id bigint generated always as identity primary key,
  kind text not null default 'aviso' check (kind in ('video','aliado','producto','aviso')),
  title text not null check (char_length(title) <= 90),
  body text check (char_length(body) <= 300),
  url text check (char_length(url) <= 300),
  img text check (char_length(img) <= 400),
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.settings (
  key text primary key check (key in ('whatsapp','instagram','tiktok','facebook','youtube','email')),
  value text check (char_length(value) <= 200)
);

alter table public.products enable row level security;
alter table public.news enable row level security;
alter table public.settings enable row level security;
drop policy if exists "productos visibles" on public.products;
create policy "productos visibles" on public.products for select using (active);
drop policy if exists "novedades visibles" on public.news;
create policy "novedades visibles" on public.news for select using (active);
drop policy if exists "ajustes visibles" on public.settings;
create policy "ajustes visibles" on public.settings for select using (true);
revoke insert, update, delete on public.products, public.news, public.settings from anon, authenticated;

create or replace function public.admin_products()
returns setof public.products language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select * from public.products order by sort, id; end $$;

create or replace function public.admin_news()
returns setof public.news language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select * from public.news order by created_at desc limit 200; end $$;

create or replace function public.admin_save_product(p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare pid bigint := nullif(p->>'id', '')::bigint;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'name'), '') = '' then raise exception 'Falta el nombre'; end if;
  if pid is null then
    insert into public.products (name, descr, price, img, status, sort, active)
    values (trim(p->>'name'), nullif(p->>'descr', ''), nullif(p->>'price', '')::numeric, nullif(p->>'img', ''),
      coalesce(nullif(p->>'status', ''), 'venta'), coalesce(nullif(p->>'sort', '')::int, 100), coalesce((p->>'active')::boolean, true))
    returning id into pid;
  else
    update public.products set name = trim(p->>'name'), descr = nullif(p->>'descr', ''), price = nullif(p->>'price', '')::numeric,
      img = nullif(p->>'img', ''), status = coalesce(nullif(p->>'status', ''), 'venta'), sort = coalesce(nullif(p->>'sort', '')::int, 100),
      active = coalesce((p->>'active')::boolean, true) where id = pid;
  end if;
  return pid;
end $$;

create or replace function public.admin_save_news(p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare nid bigint := nullif(p->>'id', '')::bigint;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'title'), '') = '' then raise exception 'Falta el título'; end if;
  if nid is null then
    insert into public.news (kind, title, body, url, img, active)
    values (coalesce(nullif(p->>'kind', ''), 'aviso'), trim(p->>'title'), nullif(p->>'body', ''), nullif(p->>'url', ''), nullif(p->>'img', ''), coalesce((p->>'active')::boolean, true))
    returning id into nid;
  else
    update public.news set kind = coalesce(nullif(p->>'kind', ''), 'aviso'), title = trim(p->>'title'), body = nullif(p->>'body', ''),
      url = nullif(p->>'url', ''), img = nullif(p->>'img', ''), active = coalesce((p->>'active')::boolean, true) where id = nid;
  end if;
  return nid;
end $$;

create or replace function public.admin_set_setting(k text, v text)
returns void language plpgsql security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  insert into public.settings (key, value) values (k, nullif(trim(v), '')) on conflict (key) do update set value = excluded.value; end $$;

create or replace function public.admin_delete2(kind text, key bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if kind = 'product' then delete from public.products where id = key;
  elsif kind = 'news' then delete from public.news where id = key;
  else raise exception 'Tipo no válido'; end if;
end $$;

do $$ declare f text; begin
  foreach f in array array['admin_products()','admin_news()','admin_save_product(jsonb)','admin_save_news(jsonb)','admin_set_setting(text,text)','admin_delete2(text,bigint)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;

-- Productos "próximamente" de arranque (sin precio). Edítalos o bórralos desde el panel.
insert into public.products (name, descr, img, status, sort)
select * from (values
  ('Peluche de Colmillín', 'La guacamaya guía de Honduras Secreta.', 'hero', 'pronto', 1),
  ('Libro para colorear', 'Colorea los lugares y personajes de la serie.', 'p_kevin', 'pronto', 2),
  ('Stickers de los personajes', 'Paquete de stickers de Colmillín y sus amigos.', 'p_dulce', 'pronto', 3),
  ('Camiseta Honduras Secreta', 'Camiseta con el logo de la serie.', 'p_camila', 'pronto', 4)) v(name, descr, img, status, sort)
where not exists (select 1 from public.products);


-- ===== 04_permisos =====
-- Honduras Secreta · permisos de la API (Supabase ya no los da solo en proyectos nuevos).
-- Se puede correr más de una vez. Solo da lo mínimo: la seguridad fila por fila (RLS) sigue igual.
grant usage on schema public to anon, authenticated, service_role;

-- Lectura pública (todo el mundo, con o sin cuenta)
grant select on public.episodes, public.rewards, public.places, public.products, public.news, public.settings to anon, authenticated;
revoke select on public.operators from anon, authenticated;
grant select (id, place_id, name, type, descr, whatsapp, phone, website, instagram, img, price, ally, stamp_points, sort, active) on public.operators to anon, authenticated;

-- Datos propios de cada usuario (las reglas RLS limitan cada quien a lo suyo; el admin ve todo)
grant select on public.profiles, public.episode_views, public.coupons, public.watch, public.points_log, public.stamps to authenticated;
grant update (name, avatar, notif, country) on public.profiles to authenticated;

-- Estadísticas anónimas y solicitudes de negocios
grant insert on public.events, public.leads to anon, authenticated;
grant select on public.events, public.leads to authenticated;
grant usage on all sequences in schema public to anon, authenticated;

-- Llave secreta del servidor (solo para mantenimiento)
grant all on all tables in schema public to service_role;
grant all on all sequences in schema public to service_role;
grant execute on all functions in schema public to service_role;


-- ===== 05_bienvenida =====
-- Honduras Secreta · regalo de bienvenida. Se puede correr más de una vez.
-- Cada cuenta recibe un regalo una sola vez al entrar a la app:
--   30 puntos si entra hasta el 1 de enero de 2027 (hora de Honduras), 10 puntos después.
alter table public.points_log drop constraint if exists points_log_kind_check;
alter table public.points_log add constraint points_log_kind_check check (kind in ('min','bonus','guest','extra','stamp','welcome'));

-- El regalo no cuenta para el máximo de 60 puntos diarios por ver videos.
create or replace function public.points_today(uid uuid)
returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::int from public.points_log
  where user_id = uid and kind <> 'welcome'
    and (created_at at time zone 'America/Tegucigalpa')::date = (now() at time zone 'America/Tegucigalpa')::date
$$;
revoke all on function public.points_today(uuid) from anon, authenticated, public;

create or replace function public.claim_welcome()
returns int language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); amt int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  if exists (select 1 from public.points_log where user_id = uid and kind = 'welcome') then return 0; end if;
  amt := case when now() < timestamp '2027-01-02 00:00' at time zone 'America/Tegucigalpa' then 30 else 10 end;
  insert into public.points_log (user_id, amount, kind) values (uid, amt, 'welcome');
  return amt;
end $$;
revoke all on function public.claim_welcome() from anon, public;
grant execute on function public.claim_welcome() to authenticated;
grant execute on function public.claim_welcome() to service_role;


-- ===== 06_usuarios =====
-- Honduras Secreta · ficha completa de usuarios en el panel: detalle, regalar puntos y borrar. Se puede correr más de una vez.

create or replace function public.admin_user_detail(uid uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r jsonb;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  select jsonb_build_object(
    'id', p.id, 'name', p.name, 'avatar', p.avatar, 'country', p.country, 'is_admin', p.is_admin, 'notif', p.notif,
    'email', u.email, 'created_at', p.created_at, 'last_sign_in', u.last_sign_in_at, 'confirmed', u.email_confirmed_at is not null,
    'earned', coalesce((select sum(amount) from public.points_log where user_id = p.id), 0),
    'spent', coalesce((select sum(cost) from public.coupons where user_id = p.id), 0),
    'today', public.points_today(p.id),
    'by_kind', coalesce((select jsonb_object_agg(kind, s) from (select kind, sum(amount) s from public.points_log where user_id = p.id group by kind) k), '{}'::jsonb),
    'log', coalesce((select jsonb_agg(x order by x->>'at' desc) from (select jsonb_build_object('at', l.created_at, 'kind', l.kind, 'amount', l.amount, 'episode', e.title) x
        from public.points_log l left join public.episodes e on e.id = l.episode_id where l.user_id = p.id order by l.created_at desc limit 150) q), '[]'::jsonb),
    'watch', coalesce((select jsonb_agg(jsonb_build_object('episode', e.title, 'minutes', round(w.watched_s / 60.0, 1), 'credited', w.credited_min,
        'duration', e.duration_s, 'completed', w.completed_at, 'updated', w.updated_at) order by w.updated_at desc)
        from public.watch w join public.episodes e on e.id = w.episode_id where w.user_id = p.id), '[]'::jsonb),
    'coupons', coalesce((select jsonb_agg(jsonb_build_object('code', c.code, 'reward', rw.title, 'cost', c.cost, 'used', c.used_at, 'at', c.created_at) order by c.created_at desc)
        from public.coupons c join public.rewards rw on rw.id = c.reward_id where c.user_id = p.id), '[]'::jsonb),
    'stamps', coalesce((select jsonb_agg(jsonb_build_object('business', o.name, 'at', s.created_at) order by s.created_at desc)
        from public.stamps s join public.operators o on o.id = s.operator_id where s.user_id = p.id), '[]'::jsonb),
    'activity', coalesce((select jsonb_agg(x) from (select jsonb_build_object('at', ev.created_at, 'type', ev.type, 'target', ev.target, 'device', ev.device, 'os', ev.os) x
        from public.events ev where ev.user_id = p.id order by ev.created_at desc limit 40) q), '[]'::jsonb),
    'visits', (select count(*) from public.events ev where ev.user_id = p.id and ev.type = 'visit')
  ) into r
  from public.profiles p join auth.users u on u.id = p.id where p.id = uid;
  if r is null then raise exception 'Usuario no encontrado'; end if;
  return r;
end $$;

-- Regalar puntos (premios, concursos, compensaciones). Solo suma; máximo 500 por vez.
create or replace function public.admin_give_points(uid uuid, amt int)
returns int language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if amt is null or amt < 1 or amt > 500 then raise exception 'Escribe entre 1 y 500 puntos'; end if;
  if not exists (select 1 from public.profiles where id = uid) then raise exception 'Usuario no encontrado'; end if;
  insert into public.points_log (user_id, amount, kind) values (uid, amt, 'extra');
  return amt;
end $$;

-- Borrar la cuenta por completo (perfil, puntos, minutos, cupones y sellos). Las visitas quedan anónimas.
create or replace function public.admin_delete_user(uid uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if uid = auth.uid() then raise exception 'No puedes borrar tu propia cuenta desde aquí'; end if;
  if exists (select 1 from public.profiles where id = uid and is_admin) then raise exception 'Primero quítale el permiso de administrador'; end if;
  delete from auth.users where id = uid;
  if not found then raise exception 'Usuario no encontrado'; end if;
end $$;

do $$ declare f text; begin
  foreach f in array array['admin_user_detail(uuid)','admin_give_points(uuid,int)','admin_delete_user(uuid)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated, service_role', f);
  end loop;
end $$;
