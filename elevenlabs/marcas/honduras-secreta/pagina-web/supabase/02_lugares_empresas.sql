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


-- Estadísticas del panel: ahora incluyen los mensajes al chat de Colmillín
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
