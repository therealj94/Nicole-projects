-- Honduras Secreta · esquema completo de la base de datos
-- Pegar en Supabase → SQL Editor → New query → Run (una sola vez, en un proyecto vacío).

-- ===== esquema_inicial =====
-- Catálogos
create table public.episodes (
  id text primary key,
  title text not null,
  series text not null,
  points int not null default 10,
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
  select coalesce((select sum(e.points) from public.episode_views v join public.episodes e on e.id = v.episode_id where v.user_id = auth.uid()), 0)::int
       - coalesce((select sum(cost) from public.coupons where user_id = auth.uid()), 0)::int
$$;

create or replace function public.complete_episode(ep text)
returns int language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'Necesitas iniciar sesión'; end if;
  if not exists (select 1 from public.episodes where id = ep and active) then raise exception 'Episodio no válido'; end if;
  insert into public.episode_views (user_id, episode_id) values (auth.uid(), ep) on conflict do nothing;
  return public.my_points();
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
alter table public.events enable row level security;

create policy "episodios visibles" on public.episodes for select using (true);
create policy "recompensas visibles" on public.rewards for select using (true);
create policy "ver mi perfil" on public.profiles for select to authenticated using (id = (select auth.uid()) or (select public.is_admin()));
create policy "editar mi perfil" on public.profiles for update to authenticated using (id = (select auth.uid())) with check (id = (select auth.uid()));
create policy "ver mis episodios" on public.episode_views for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
create policy "ver mis cupones" on public.coupons for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
create policy "registrar eventos" on public.events for insert to anon, authenticated
  with check (user_id is null or user_id = (select auth.uid()));
create policy "admin ve eventos" on public.events for select to authenticated using ((select public.is_admin()));

-- Nadie cambia is_admin desde la app
revoke update on public.profiles from anon, authenticated;
grant update (name, avatar, notif, country) on public.profiles to authenticated;
revoke all on function public.complete_episode(text) from anon, public;
revoke all on function public.redeem(int) from anon, public;
grant execute on function public.complete_episode(text) to authenticated;
grant execute on function public.redeem(int) to authenticated;

-- Datos iniciales
insert into public.episodes (id, title, series) values
 ('nav3','Navidad catracha: 3 maneras','Colmillín y sus amigos'),
 ('amap','El secreto de Amapala','Colmillín y sus amigos'),
 ('talg','Cuevas de Talgua','Colmillín y sus amigos'),
 ('yoj','Lago de Yojoa','Colmillín y sus amigos'),
 ('val','Valle de Ángeles','Colmillín y sus amigos'),
 ('plat','Río Plátano','Colmillín y sus amigos'),
 ('len','Los lencas','Pueblos de Honduras'),
 ('isl','Los isleños','Pueblos de Honduras'),
 ('wan','Wanaragua','Pueblos de Honduras'),
 ('omo','Fuerte de Omoa','Rutas secretas'),
 ('cop','El reino de Copán','Kevin y las estatuas'),
 ('roa','Arrecife de Roatán','Rutas secretas');
insert into public.rewards (id, title, description, cost) values
 (0,'10% de descuento','En cualquier producto de la tienda',50),
 (1,'Stickers gratis','Un paquete de stickers de los personajes',100),
 (2,'20% de descuento','En peluches y libros',150),
 (3,'Peluche a mitad de precio','50% en el peluche de Colmillín',250);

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
      'points_issued', (select coalesce(sum(e.points),0) from public.episode_views v join public.episodes e on e.id = v.episode_id where v.created_at >= since),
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
          (select count(*) from ev where type = 'visit' and created_at::date = g::date) as visits,
          (select count(distinct session_id) from ev where created_at::date = g::date) as visitors,
          (select count(*) from ev where type not in ('visit') and created_at::date = g::date) as clicks,
          (select count(*) from public.profiles where created_at::date = g::date) as signups,
          (select count(*) from public.episode_views where created_at::date = g::date) as completions
        from generate_series(since::date, now()::date, interval '1 day') g) d),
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
        select type, target, count(*) as n from ev where type in ('operator_contact','operator_save','dest_select','product_notify','tab','search') and coalesce(target,'') <> ''
        group by 1,2 order by 3 desc limit 60) x),
    'rewards', (select coalesce(jsonb_agg(x order by x.n desc), '[]') from (
        select r.title, count(c.id) as n from public.rewards r left join public.coupons c on c.reward_id = r.id and c.created_at >= since group by r.title) x)
  ) into r;
  return r;
end $$;

create or replace function public.admin_users()
returns table (id uuid, email text, name text, avatar text, country text, is_admin boolean, points int, episodes int, coupons int, created_at timestamptz, last_sign_in timestamptz, confirmed boolean)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query
  select p.id, u.email::text, p.name, p.avatar, p.country, p.is_admin,
    (coalesce((select sum(e.points) from public.episode_views v join public.episodes e on e.id = v.episode_id where v.user_id = p.id),0)
     - coalesce((select sum(c.cost) from public.coupons c where c.user_id = p.id),0))::int,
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

do $$ declare f text; begin
  foreach f in array array['admin_stats(int)','admin_users()','admin_recent(int)','admin_coupons()','admin_use_coupon(bigint)','admin_set_admin(uuid,boolean)','my_points()'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
revoke all on function public.handle_new_user() from anon, authenticated, public;

-- ===== cerrar_is_admin_anon =====
revoke all on function public.is_admin() from anon, public; grant execute on function public.is_admin() to authenticated;
