-- Honduras Secreta · "Mi Colmillín": mascota virtual, tienda de la mascota, caja misteriosa,
-- misiones con foto, calendario de 7 días y avisos push. Se puede correr más de una vez.
-- Todo lo que da o gasta puntos pasa por funciones del servidor (security definer) con límites.

-- ===== Ajustes editables desde el panel (tabla settings) =====
alter table public.settings drop constraint if exists settings_key_check;
alter table public.settings add constraint settings_key_check check (key ~ '^[a-z0-9_]{2,40}$');
insert into public.settings (key, value) values
  ('pet_care_pts', '1'),          -- puntos por cada tipo de cuidado distinto al día (comer, bañar, dormir, jugar, mimos)
  ('pet_care_cap', '5'),          -- máximo de puntos por cuidados al día
  ('pet_streak_bonus_max', '2'),  -- bono por racha: +1 desde 3 días seguidos, +2 desde 7 (tope)
  ('login_rewards', '1,1,2,2,3,3,8'), -- calendario de 7 días (puntos por entrar)
  ('box_cost', '40'),             -- precio de la caja misteriosa
  ('box_daily_max', '3'),         -- cajas por día como máximo (incluida la gratis)
  ('box_free_streak', '3'),       -- con esta racha de cuidados hay una caja gratis al día
  ('box_odds', '{"comun":70,"raro":22,"epico":7,"legendario":1}'),
  ('box_dup', '{"comun":3,"raro":8,"epico":20,"legendario":60}'), -- monedas si sale algo repetido
  ('push_on', 'true'),            -- avisos automáticos encendidos
  ('push_max_day', '2')           -- avisos automáticos por persona al día
on conflict (key) do nothing;

create or replace function public.setting_int(k text, d int)
returns int language sql stable security definer set search_path = '' as $$
  select coalesce((select nullif(regexp_replace(value, '[^0-9-]', '', 'g'), '')::int from public.settings where key = k), d)
$$;
create or replace function public.setting_json(k text, d jsonb)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare v text; begin select value into v from public.settings where key = k;
  begin return coalesce(v::jsonb, d); exception when others then return d; end; end $$;

-- ===== Libro de puntos: nuevos tipos =====
alter table public.points_log drop constraint if exists points_log_kind_check;
alter table public.points_log add constraint points_log_kind_check
  check (kind in ('min','bonus','guest','extra','stamp','welcome','pet','mission','daily','box'));
alter table public.points_log add column if not exists note text check (char_length(note) <= 80);

-- El tope de 60 diarios sigue siendo solo para videos (los puntos de la mascota no lo gastan)
create or replace function public.points_today(uid uuid)
returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::int from public.points_log
  where user_id = uid and kind not in ('welcome','pet','mission','daily','box')
    and (created_at at time zone 'America/Tegucigalpa')::date = (now() at time zone 'America/Tegucigalpa')::date
$$;
revoke all on function public.points_today(uuid) from anon, authenticated, public;

create or replace function public.hn_today() returns date language sql stable set search_path = '' as $$
  select (now() at time zone 'America/Tegucigalpa')::date $$;

-- ===== Catálogo de la mascota =====
create table if not exists public.pet_items (
  id text primary key check (id ~ '^[a-z0-9_]{2,30}$'),
  kind text not null check (kind in ('food','hat','eyes','neck','body','back','room','ride')),
  name text not null check (char_length(name) <= 40),
  name_en text check (char_length(name_en) <= 40),
  img text not null check (char_length(img) <= 60),
  cost int not null default 0 check (cost between 0 and 100000),
  rarity text not null default 'comun' check (rarity in ('comun','raro','epico','legendario')),
  in_shop boolean not null default true,
  in_box boolean not null default true,
  effect jsonb not null default '{}'::jsonb,
  sort int not null default 100,
  active boolean not null default true
);
insert into public.pet_items (id, kind, name, name_en, img, cost, rarity, in_shop, in_box, effect, sort) values
 ('mango','food','Mango','Mango','f_mango',0,'comun',true,false,'{"hunger":15,"fun":2}',1),
 ('semita','food','Semita','Semita sweet bread','f_semita',3,'comun',true,true,'{"hunger":25,"fun":4}',2),
 ('coco','food','Agua de coco','Coconut water','f_coco',4,'comun',true,true,'{"hunger":12,"energy":12,"fun":5}',3),
 ('tajadas','food','Tajadas','Fried plantain chips','f_tajadas',4,'comun',true,true,'{"hunger":30,"fun":5}',4),
 ('baleada','food','Baleada','Baleada','f_baleada',6,'comun',true,true,'{"hunger":45,"fun":7}',5),
 ('tipico','food','Plato típico','Honduran platter','f_tipico',25,'epico',true,true,'{"hunger":100,"fun":25,"energy":15}',6),
 ('explorer','hat','Sombrero explorador','Explorer hat','hat_explorer',0,'comun',false,false,'{}',10),
 ('mono','neck','Corbatín dorado','Golden bow tie','acc_mono',40,'comun',true,true,'{}',11),
 ('lentes','eyes','Lentes de corazón','Heart sunglasses','acc_lentes',50,'raro',true,true,'{}',12),
 ('navidad','hat','Gorro navideño','Christmas hat','hat_navidad',60,'raro',true,true,'{}',13),
 ('bufanda','neck','Bufanda catracha','Honduran scarf','acc_bufanda',70,'raro',true,true,'{}',14),
 ('pescador','hat','Sombrero de pescador','Fisherman hat','hat_pescador',80,'raro',true,true,'{}',15),
 ('paja','hat','Sombrero de palma','Palm straw hat','hat_paja',120,'epico',true,true,'{}',16),
 ('camisa','body','Camiseta catracha','Honduras jersey','acc_camisa',150,'epico',true,true,'{}',17),
 ('capa','back','Capa de héroe','Hero cape','acc_capa',350,'epico',true,true,'{}',18),
 ('maya','hat','Penacho real maya','Royal Maya headdress','hat_maya',900,'legendario',true,true,'{}',19),
 ('arbol','room','Casa del árbol','Tree house','bg_arbol',0,'comun',false,false,'{}',30),
 ('roatan','room','Casita en Roatán','Roatán beach house','bg_roatan',500,'epico',true,true,'{}',31),
 ('ceiba','room','Carnaval de La Ceiba','La Ceiba Carnival','bg_ceiba',700,'legendario',true,true,'{}',32),
 ('copan','room','Templo de Copán','Copán temple','bg_copan',1000,'legendario',true,true,'{}',33),
 ('carro','ride','Carrito rojo','Little red car','v_carro',1200,'legendario',true,true,'{}',40),
 ('lancha','ride','Lancha caribeña','Caribbean boat','v_lancha',1500,'legendario',true,true,'{}',41)
on conflict (id) do nothing;

-- ===== Estado de cada mascota =====
create table if not exists public.pets (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  hunger real not null default 70, clean real not null default 80, fun real not null default 70, energy real not null default 80,
  at timestamptz not null default now(),
  asleep boolean not null default false,
  outfit jsonb not null default '{"hat":"explorer","room":"arbol"}'::jsonb,
  streak int not null default 0, streak_day date,
  login_day date, login_idx int not null default -1,
  box_day date, boxes_today int not null default 0, free_box_day date,
  last_act_at timestamptz,
  act_day date, act_counts jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);
alter table public.pets add column if not exists act_day date;
alter table public.pets add column if not exists act_counts jsonb not null default '{}'::jsonb;
create table if not exists public.pet_inv (
  user_id uuid not null references public.profiles(id) on delete cascade,
  item_id text not null references public.pet_items(id) on delete cascade,
  qty int not null default 1 check (qty between 0 and 999),
  created_at timestamptz not null default now(),
  primary key (user_id, item_id)
);
create table if not exists public.pet_spend (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  item_id text references public.pet_items(id) on delete set null,
  kind text not null check (kind in ('buy','box')),
  cost int not null check (cost >= 0),
  prize text, rarity text,
  created_at timestamptz not null default now()
);
create index if not exists pet_spend_user_idx on public.pet_spend (user_id, created_at desc);
create table if not exists public.pet_care (
  user_id uuid not null references public.profiles(id) on delete cascade,
  day date not null, action text not null,
  primary key (user_id, day, action)
);

alter table public.pet_items enable row level security;
alter table public.pets enable row level security;
alter table public.pet_inv enable row level security;
alter table public.pet_spend enable row level security;
alter table public.pet_care enable row level security;
drop policy if exists "catalogo visible" on public.pet_items;
create policy "catalogo visible" on public.pet_items for select using (active);
drop policy if exists "mi mascota" on public.pets;
create policy "mi mascota" on public.pets for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mi inventario" on public.pet_inv;
create policy "mi inventario" on public.pet_inv for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mis compras" on public.pet_spend;
create policy "mis compras" on public.pet_spend for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mis cuidados" on public.pet_care;
create policy "mis cuidados" on public.pet_care for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
revoke insert, update, delete on public.pet_items, public.pets, public.pet_inv, public.pet_spend, public.pet_care from anon, authenticated;
grant select on public.pet_items to anon, authenticated;
grant select on public.pets, public.pet_inv, public.pet_spend, public.pet_care to authenticated;

-- ===== Saldo: lo gastado en la mascota también se descuenta =====
create or replace function public.my_points()
returns int language sql stable security definer set search_path = '' as $$
  select coalesce((select sum(amount) from public.points_log where user_id = auth.uid()), 0)::int
       - coalesce((select sum(cost) from public.coupons where user_id = auth.uid()), 0)::int
       - coalesce((select sum(cost) from public.pet_spend where user_id = auth.uid()), 0)::int
$$;
create or replace function public.points_of(uid uuid)
returns int language sql stable security definer set search_path = '' as $$
  select coalesce((select sum(amount) from public.points_log where user_id = uid), 0)::int
       - coalesce((select sum(cost) from public.coupons where user_id = uid), 0)::int
       - coalesce((select sum(cost) from public.pet_spend where user_id = uid), 0)::int
$$;
revoke all on function public.points_of(uuid) from anon, authenticated, public;

-- Estado actual calculado (las barras bajan con el tiempo; dormido recupera energía)
create or replace function public.pet_now(p public.pets)
returns jsonb language plpgsql stable set search_path = '' as $$
declare h real := greatest(0, least(48, extract(epoch from now() - p.at) / 3600.0));
begin
  return jsonb_build_object(
    'hunger', round(greatest(0, least(100, p.hunger - 4 * h))::numeric, 1),
    'clean', round(greatest(0, least(100, p.clean - 2.5 * h))::numeric, 1),
    'fun', round(greatest(0, least(100, p.fun - (case when p.asleep then 1 else 3 end) * h))::numeric, 1),
    'energy', round(greatest(0, least(100, p.energy + (case when p.asleep then 15 else -2.5 end) * h))::numeric, 1));
end $$;

create or replace function public.pet_row(uid uuid)
returns public.pets language plpgsql security definer set search_path = '' as $$
declare p public.pets;
begin
  insert into public.pets (user_id) values (uid) on conflict do nothing;
  select * into p from public.pets where user_id = uid for update;
  return p;
end $$;
revoke all on function public.pet_row(uuid) from anon, authenticated, public;

create or replace function public.pet_json(uid uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare p public.pets; d date := public.hn_today(); cap int := public.setting_int('box_daily_max', 3);
begin
  select * into p from public.pets where user_id = uid;
  return jsonb_build_object(
    'stats', public.pet_now(p), 'asleep', p.asleep, 'outfit', p.outfit,
    'streak', case when p.streak_day >= d - 1 then p.streak else 0 end, 'streak_day', p.streak_day,
    'login_idx', p.login_idx, 'login_day', p.login_day,
    'cared_today', coalesce((select jsonb_agg(action) from public.pet_care where user_id = uid and day = d), '[]'::jsonb),
    'care_pts_today', coalesce((select sum(amount) from public.points_log where user_id = uid and kind = 'pet' and (created_at at time zone 'America/Tegucigalpa')::date = d), 0),
    'boxes_left', greatest(0, cap - case when p.box_day = d then p.boxes_today else 0 end),
    'free_box', (case when p.streak_day >= d - 1 then p.streak else 0 end) >= public.setting_int('box_free_streak', 3) and coalesce(p.free_box_day, d - 1) < d
                and greatest(0, cap - case when p.box_day = d then p.boxes_today else 0 end) > 0,
    'inv', coalesce((select jsonb_object_agg(item_id, qty) from public.pet_inv where user_id = uid and qty > 0), '{}'::jsonb),
    'points', public.points_of(uid));
end $$;
revoke all on function public.pet_json(uuid) from anon, authenticated, public;

-- Abrir la habitación: crea la mascota y da el premio del calendario de 7 días (una vez al día)
create or replace function public.pet_open()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); p public.pets; d date := public.hn_today(); arr int[]; idx int; got int := 0;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  p := public.pet_row(uid);
  if p.login_day is null or p.login_day < d then
    arr := coalesce(string_to_array(regexp_replace((select value from public.settings where key = 'login_rewards'), '[^0-9,]', '', 'g'), ',')::int[], array[1,1,2,2,3,3,8]);
    idx := case when p.login_day = d - 1 then (p.login_idx + 1) % 7 else 0 end;
    got := least(greatest(coalesce(arr[idx + 1], 1), 0), 50);
    update public.pets set login_day = d, login_idx = idx where user_id = uid;
    if got > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, got, 'daily', 'Día ' || (idx + 1)); end if;
  end if;
  return public.pet_json(uid) || jsonb_build_object('login_reward', got, 'login_rewards', (select value from public.settings where key = 'login_rewards'));
end $$;

-- Cuidar: comer, bañar, dormir/despertar, jugar, mimos. Da puntos solo la primera vez de cada cuidado al día, con tope diario.
create or replace function public.pet_act(act text, item text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); p public.pets; s jsonb; d date := public.hn_today(); it public.pet_items;
  hu real; cl real; fu real; en real; added int := 0; bonus int := 0; per int; cap int; today int; first boolean;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if act not in ('feed','bath','sleep','wake','play','pet') then raise exception 'Acción no válida'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  p := public.pet_row(uid);
  if p.last_act_at is not null and now() - p.last_act_at < interval '700 milliseconds' then raise exception 'Más despacio'; end if;
  s := public.pet_now(p);
  hu := (s->>'hunger')::real; cl := (s->>'clean')::real; fu := (s->>'fun')::real; en := (s->>'energy')::real;
  if act = 'feed' then
    select * into it from public.pet_items where id = coalesce(item, 'mango') and kind = 'food' and active;
    if it.id is null then raise exception 'Comida no válida'; end if;
    if p.asleep then raise exception 'Está dormido'; end if;
    if hu >= 97 then raise exception 'Ya está lleno'; end if;
    if it.cost > 0 then
      update public.pet_inv set qty = qty - 1 where user_id = uid and item_id = it.id and qty > 0;
      if not found then raise exception 'No tienes esa comida'; end if;
    end if;
    hu := hu + coalesce((it.effect->>'hunger')::real, 0); fu := fu + coalesce((it.effect->>'fun')::real, 0); en := en + coalesce((it.effect->>'energy')::real, 0);
  elsif act = 'bath' then
    if p.asleep then raise exception 'Está dormido'; end if;
    cl := 100; fu := fu + 4;
  elsif act = 'sleep' then
    p.asleep := true;
  elsif act = 'wake' then
    p.asleep := false;
  elsif act = 'play' then
    if p.asleep then raise exception 'Está dormido'; end if;
    if en < 8 then raise exception 'Está muy cansado'; end if;
    fu := fu + 20; en := en - 8; hu := hu - 3;
  elsif act = 'pet' then
    fu := fu + 6;
  end if;
  update public.pets set hunger = greatest(0, least(100, hu)), clean = greatest(0, least(100, cl)), fun = greatest(0, least(100, fu)),
    energy = greatest(0, least(100, en)), at = now(), asleep = p.asleep, last_act_at = now(),
    act_counts = (case when act_day = d then act_counts else '{}'::jsonb end) || jsonb_build_object(act, coalesce((case when act_day = d then act_counts->>act end)::int, 0) + 1),
    act_day = d where user_id = uid;
  -- racha de días cuidándolo
  first := not exists (select 1 from public.pet_care where user_id = uid and day = d);
  if first then
    update public.pets set streak = case when streak_day = d - 1 then streak + 1 else 1 end, streak_day = d where user_id = uid;
  end if;
  -- puntos: 1 por cada tipo de cuidado distinto al día (wake no cuenta), tope diario
  if act <> 'wake' then
    insert into public.pet_care (user_id, day, action) values (uid, d, case when act = 'sleep' then 'sleep' else act end) on conflict do nothing;
    if found then
      per := public.setting_int('pet_care_pts', 1); cap := public.setting_int('pet_care_cap', 5);
      today := coalesce((select sum(amount) from public.points_log where user_id = uid and kind = 'pet' and (created_at at time zone 'America/Tegucigalpa')::date = d), 0);
      added := greatest(0, least(per, cap - today));
      if added > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, added, 'pet', act); end if;
      if first then
        select streak into per from public.pets where user_id = uid;
        bonus := least(public.setting_int('pet_streak_bonus_max', 2), case when per >= 7 then 2 when per >= 3 then 1 else 0 end);
        if bonus > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, bonus, 'pet', 'racha ' || per); end if;
      end if;
    end if;
  end if;
  return public.pet_json(uid) || jsonb_build_object('added', added, 'bonus', bonus);
end $$;

-- Comprar en la tienda de Colmillín (comida se acumula; ropa, cuartos y vehículos una sola vez)
create or replace function public.pet_buy(item text, n int default 1)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); it public.pet_items; total int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into it from public.pet_items where id = item and active and in_shop;
  if it.id is null then raise exception 'Artículo no válido'; end if;
  if it.cost <= 0 then raise exception 'Este es gratis'; end if;
  n := case when it.kind = 'food' then greatest(1, least(coalesce(n, 1), 10)) else 1 end;
  if it.kind <> 'food' and exists (select 1 from public.pet_inv where user_id = uid and item_id = it.id and qty > 0) then raise exception 'Ya lo tienes'; end if;
  total := it.cost * n;
  if public.points_of(uid) < total then raise exception 'No tienes puntos suficientes'; end if;
  perform public.pet_row(uid);
  insert into public.pet_spend (user_id, item_id, kind, cost) values (uid, it.id, 'buy', total);
  insert into public.pet_inv (user_id, item_id, qty) values (uid, it.id, n)
    on conflict (user_id, item_id) do update set qty = least(999, public.pet_inv.qty + excluded.qty);
  return public.pet_json(uid);
end $$;

-- Vestidor: ponerle o quitarle lo que ya tiene
create or replace function public.pet_wear(slot text, item text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); it public.pet_items; o jsonb;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if slot not in ('hat','eyes','neck','body','back','room','ride') then raise exception 'Lugar no válido'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  perform public.pet_row(uid);
  select outfit into o from public.pets where user_id = uid;
  if item is null or item = '' then
    o := case when slot = 'hat' then o || '{"hat":"explorer"}' when slot = 'room' then o || '{"room":"arbol"}' else o - slot end;
  else
    select * into it from public.pet_items where id = item and kind = slot;
    if it.id is null then raise exception 'Artículo no válido'; end if;
    if it.kind = 'food' then raise exception 'Artículo no válido'; end if;
    if it.id not in ('explorer','arbol') and not exists (select 1 from public.pet_inv where user_id = uid and item_id = it.id and qty > 0) then raise exception 'Todavía no lo tienes'; end if;
    o := o || jsonb_build_object(slot, it.id);
  end if;
  update public.pets set outfit = o where user_id = uid;
  return public.pet_json(uid);
end $$;

-- Caja misteriosa: el sorteo se hace aquí. Siempre sale un objeto; si ya lo tenías, se convierte en monedas.
create or replace function public.pet_box(free boolean default false)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); p public.pets; d date := public.hn_today(); cap int := public.setting_int('box_daily_max', 3);
  cost int := public.setting_int('box_cost', 40); odds jsonb := public.setting_json('box_odds', '{"comun":70,"raro":22,"epico":7,"legendario":1}');
  dup jsonb := public.setting_json('box_dup', '{"comun":3,"raro":8,"epico":20,"legendario":60}');
  used int; r float; acc float := 0; tot float; rar text := 'comun'; k text; it public.pet_items; coins int := 0; streak int; isdup boolean := false;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  p := public.pet_row(uid);
  used := case when p.box_day = d then p.boxes_today else 0 end;
  if used >= cap then raise exception 'Ya abriste todas las cajas de hoy'; end if;
  streak := case when p.streak_day >= d - 1 then p.streak else 0 end;
  if free then
    if streak < public.setting_int('box_free_streak', 3) or coalesce(p.free_box_day, d - 1) >= d then raise exception 'La caja gratis no está lista'; end if;
    cost := 0;
  elsif public.points_of(uid) < cost then raise exception 'No tienes puntos suficientes';
  end if;
  -- elegir rareza según probabilidades
  select sum(greatest(0, (value)::text::float)) into tot from jsonb_each(odds);
  r := random() * coalesce(nullif(tot, 0), 100);
  foreach k in array array['comun','raro','epico','legendario'] loop
    acc := acc + greatest(0, coalesce((odds->>k)::float, 0));
    if r < acc then rar := k; exit; end if;
  end loop;
  select * into it from public.pet_items where active and in_box and rarity = rar order by random() limit 1;
  if it.id is null then select * into it from public.pet_items where active and in_box order by random() limit 1; end if;
  if it.id is null then raise exception 'La caja está vacía'; end if;
  rar := it.rarity;
  if it.kind <> 'food' and exists (select 1 from public.pet_inv where user_id = uid and item_id = it.id and qty > 0) then
    isdup := true; coins := least(500, greatest(1, coalesce((dup->>rar)::int, 3)));
    insert into public.points_log (user_id, amount, kind, note) values (uid, coins, 'box', 'repetido ' || it.id);
  else
    insert into public.pet_inv (user_id, item_id, qty) values (uid, it.id, 1)
      on conflict (user_id, item_id) do update set qty = least(999, public.pet_inv.qty + 1);
  end if;
  insert into public.pet_spend (user_id, item_id, kind, cost, prize, rarity) values (uid, it.id, 'box', cost, it.id, rar);
  update public.pets set box_day = d, boxes_today = used + 1, free_box_day = case when free then d else free_box_day end where user_id = uid;
  return public.pet_json(uid) || jsonb_build_object('prize', jsonb_build_object('id', it.id, 'kind', it.kind, 'name', it.name, 'name_en', it.name_en, 'img', it.img, 'rarity', rar), 'dup', isdup, 'coins', coins, 'paid', cost);
end $$;

-- ===== Misiones (diarias y semanales que rotan) =====
create table if not exists public.missions (
  id text primary key check (id ~ '^[a-z0-9_]{2,30}$'),
  kind text not null check (kind in ('photo','episode','minutes','stamp','care','box','feed')),
  period text not null default 'daily' check (period in ('daily','weekly')),
  title text not null check (char_length(title) <= 80),
  title_en text check (char_length(title_en) <= 80),
  descr text check (char_length(descr) <= 200),
  descr_en text check (char_length(descr_en) <= 200),
  icon text check (char_length(icon) <= 8),
  target int not null default 1 check (target between 1 and 600),
  points int not null default 5 check (points between 0 and 200),
  always boolean not null default false,  -- siempre visible (no rota)
  sort int not null default 100,
  active boolean not null default true
);
insert into public.missions (id, kind, period, title, title_en, descr, descr_en, icon, target, points, always, sort) values
 ('ep_day','episode','daily','Mira un episodio completo','Watch a full episode','Termina cualquier episodio de Honduras Secreta.','Finish any Honduras Secreta episode.','📺',1,5,true,1),
 ('min_10','minutes','daily','Mira 10 minutos de episodios','Watch 10 minutes of episodes','Los minutos que ya ganan puntos también cuentan aquí.','Minutes that already earn points count here too.','⏱️',10,3,false,2),
 ('care_3','care','daily','Cuida a Colmillín 3 veces','Take care of Colmillín 3 times','Dale de comer, báñalo, juega o hazle mimos.','Feed him, bathe him, play or cuddle.','💛',3,2,false,3),
 ('feed_2','feed','daily','Dale de comer 2 veces','Feed him twice','Arrastra la comida a su pico.','Drag the food to his beak.','🥭',2,2,false,4),
 ('ph_baleada','photo','daily','Foto de una baleada','Photo of a baleada','Tómale una foto a una baleada (solo la comida, sin personas).','Take a photo of a baleada (just the food, no people).','📸',1,10,false,5),
 ('ph_paisaje','photo','daily','Foto de un paisaje catracho','Photo of a Honduran landscape','Un cerro, un río, un atardecer… solo el lugar, sin personas.','A hill, a river, a sunset… only the place, no people.','🏞️',1,10,false,6),
 ('ph_comida','photo','daily','Foto de comida típica','Photo of typical food','Tajadas, pupusas, sopa, semita… solo la comida.','Plantain chips, soup, sweet bread… just the food.','🍽️',1,10,false,7),
 ('ph_parque','photo','weekly','Foto en un parque central','Photo at a town square','Visita el parque central de tu pueblo o ciudad y fotografía el lugar.','Visit your town square and take a photo of the place.','⛲',1,15,false,20),
 ('ph_iglesia','photo','weekly','Foto de una iglesia colonial','Photo of a colonial church','Fotografía la fachada de una iglesia antigua.','Take a photo of an old church facade.','⛪',1,15,false,21),
 ('stamp_w','stamp','weekly','Visita un aliado y escanea su sello','Visit a partner and scan their stamp','Encuentra el QR del Pasaporte Secreto en un negocio aliado.','Find the Secret Passport QR at a partner business.','🏅',1,20,true,22),
 ('ep_w3','episode','weekly','Mira 3 episodios esta semana','Watch 3 episodes this week','Termina tres episodios distintos.','Finish three different episodes.','🎬',3,15,false,23),
 ('box_w','box','weekly','Abre una caja misteriosa','Open a mystery box','Cualquier caja cuenta, también la gratis.','Any box counts, also the free one.','🎁',1,5,false,24)
on conflict (id) do nothing;

create table if not exists public.mission_claims (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  mission_id text not null references public.missions(id) on delete cascade,
  period_key text not null check (char_length(period_key) <= 12),
  status text not null default 'done' check (status in ('pending','approved','rejected','done')),
  photo_path text check (char_length(photo_path) <= 200),
  points int not null default 0,
  note text check (char_length(note) <= 200),
  created_at timestamptz not null default now(),
  reviewed_at timestamptz,
  unique (user_id, mission_id, period_key)
);
create index if not exists mission_claims_status_idx on public.mission_claims (status, created_at desc);
alter table public.missions enable row level security;
alter table public.mission_claims enable row level security;
drop policy if exists "misiones visibles" on public.missions;
create policy "misiones visibles" on public.missions for select using (active);
drop policy if exists "mis misiones" on public.mission_claims;
create policy "mis misiones" on public.mission_claims for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
revoke insert, update, delete on public.missions, public.mission_claims from anon, authenticated;
grant select on public.missions to anon, authenticated;
grant select on public.mission_claims to authenticated;

create or replace function public.mission_key(per text)
returns text language sql stable set search_path = '' as $$
  select case when per = 'weekly' then to_char(public.hn_today(), 'IYYY-"W"IW') else to_char(public.hn_today(), 'YYYY-MM-DD') end $$;

-- Las misiones de hoy: las "always" más una rotación fija por día (3 diarias) y por semana (2 semanales)
create or replace function public.missions_current()
returns setof public.missions language sql stable security definer set search_path = '' as $$
  (select * from public.missions where active and always)
  union all
  (select * from public.missions where active and not always and period = 'daily'
     order by md5(id || public.mission_key('daily')) limit 3)
  union all
  (select * from public.missions where active and not always and period = 'weekly'
     order by md5(id || public.mission_key('weekly')) limit 2)
$$;
revoke all on function public.missions_current() from anon, authenticated, public;

create or replace function public.mission_progress(uid uuid, m public.missions)
returns int language plpgsql stable security definer set search_path = '' as $$
declare since date; d date := public.hn_today();
begin
  since := case when m.period = 'weekly' then date_trunc('week', d)::date else d end;
  return coalesce(case m.kind
    when 'episode' then (select count(*) from public.watch where user_id = uid and completed_at is not null and (completed_at at time zone 'America/Tegucigalpa')::date >= since)
    when 'minutes' then (select coalesce(sum(amount), 0) from public.points_log where user_id = uid and kind = 'min' and (created_at at time zone 'America/Tegucigalpa')::date >= since)
    when 'stamp' then (select count(*) from public.stamps where user_id = uid and (created_at at time zone 'America/Tegucigalpa')::date >= since)
    when 'care' then (select count(*) from public.pet_care where user_id = uid and day >= since)
    when 'feed' then (select coalesce((act_counts->>'feed')::int, 0) from public.pets where user_id = uid and act_day = d)
    when 'box' then (select count(*) from public.pet_spend where user_id = uid and kind = 'box' and (created_at at time zone 'America/Tegucigalpa')::date >= since)
    else 0 end, 0);
end $$;
revoke all on function public.mission_progress(uuid, public.missions) from anon, authenticated, public;

create or replace function public.missions_today()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  return coalesce((select jsonb_agg(jsonb_build_object('id', m.id, 'kind', m.kind, 'period', m.period, 'title', m.title, 'title_en', m.title_en,
      'descr', m.descr, 'descr_en', m.descr_en, 'icon', m.icon, 'target', m.target, 'points', m.points,
      'progress', case when uid is null or m.kind = 'photo' then 0 else least(m.target, public.mission_progress(uid, m)) end,
      'status', (select c.status from public.mission_claims c where c.user_id = uid and c.mission_id = m.id and c.period_key = public.mission_key(m.period)),
      'note', (select c.note from public.mission_claims c where c.user_id = uid and c.mission_id = m.id and c.period_key = public.mission_key(m.period)))
    order by m.period, m.sort) from public.missions_current() m), '[]'::jsonb);
end $$;

-- Cobrar una misión automática (video, minutos, sello, cuidados, caja)
create or replace function public.mission_claim(mid text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); m public.missions;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into m from public.missions_current() x where x.id = mid;
  if m.id is null then raise exception 'Esa misión no está activa hoy'; end if;
  if m.kind = 'photo' then raise exception 'Esta misión necesita una foto'; end if;
  if exists (select 1 from public.mission_claims where user_id = uid and mission_id = m.id and period_key = public.mission_key(m.period)) then raise exception 'Ya la cobraste'; end if;
  if public.mission_progress(uid, m) < m.target then raise exception 'Todavía no la completas'; end if;
  insert into public.mission_claims (user_id, mission_id, period_key, status, points) values (uid, m.id, public.mission_key(m.period), 'done', m.points);
  if m.points > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, m.points, 'mission', m.id); end if;
  return jsonb_build_object('added', m.points, 'points', public.points_of(uid));
end $$;

-- Enviar la foto de una misión: queda "en revisión" hasta que la administradora la apruebe
create or replace function public.mission_submit(mid text, path text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); m public.missions; k text; n int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into m from public.missions_current() x where x.id = mid;
  if m.id is null or m.kind <> 'photo' then raise exception 'Esa misión no está activa hoy'; end if;
  k := public.mission_key(m.period);
  if path is null or path !~ ('^' || uid::text || '/[0-9]{4}-[0-9]{2}-[0-9]{2}_[a-z0-9_]{2,30}\.jpg$') then raise exception 'Foto no válida'; end if;
  if not exists (select 1 from storage.objects where bucket_id = 'misiones' and name = path) then raise exception 'Primero sube la foto'; end if;
  select count(*) into n from public.mission_claims where user_id = uid and photo_path is not null and (created_at at time zone 'America/Tegucigalpa')::date = public.hn_today();
  if n >= 3 then raise exception 'Máximo 3 fotos por día'; end if;
  insert into public.mission_claims (user_id, mission_id, period_key, status, photo_path) values (uid, m.id, k, 'pending', path)
  on conflict (user_id, mission_id, period_key) do update set status = 'pending', photo_path = excluded.photo_path, created_at = now(), note = null
    where public.mission_claims.status = 'rejected';
  if not found then raise exception 'Ya enviaste esta misión'; end if;
  return jsonb_build_object('ok', true);
end $$;

-- Panel: revisar fotos
create or replace function public.admin_mission_queue(st text default 'pending')
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return coalesce((select jsonb_agg(x order by x->>'at' desc) from (select jsonb_build_object('id', c.id, 'at', c.created_at, 'status', c.status,
      'mission', m.title, 'points', m.points, 'path', c.photo_path, 'note', c.note, 'user', p.name, 'user_id', c.user_id, 'reviewed', c.reviewed_at) x
    from public.mission_claims c join public.missions m on m.id = c.mission_id join public.profiles p on p.id = c.user_id
    where c.photo_path is not null and (st = 'all' or c.status = st) order by c.created_at desc limit 200) q), '[]'::jsonb);
end $$;

create or replace function public.admin_mission_decide(cid bigint, ok boolean, why text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare c public.mission_claims; pts int;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  select * into c from public.mission_claims where id = cid for update;
  if c.id is null then raise exception 'No encontrada'; end if;
  if c.status <> 'pending' then raise exception 'Ya fue revisada'; end if;
  select points into pts from public.missions where id = c.mission_id;
  update public.mission_claims set status = case when ok then 'approved' else 'rejected' end, reviewed_at = now(),
    points = case when ok then pts else 0 end, note = left(nullif(trim(why), ''), 200) where id = cid;
  if ok and pts > 0 then insert into public.points_log (user_id, amount, kind, note) values (c.user_id, pts, 'mission', c.mission_id); end if;
  return jsonb_build_object('path', c.photo_path, 'points', case when ok then pts else 0 end);
end $$;

create or replace function public.admin_save_mission(p jsonb)
returns text language plpgsql security definer set search_path = '' as $$
declare mid text := lower(nullif(trim(p->>'id'), ''));
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'title'), '') = '' then raise exception 'Falta el título'; end if;
  if mid is null then mid := 'm' || substr(md5(gen_random_uuid()::text), 1, 7); end if;
  insert into public.missions (id, kind, period, title, title_en, descr, descr_en, icon, target, points, always, sort, active)
  values (mid, coalesce(nullif(p->>'kind', ''), 'photo'), coalesce(nullif(p->>'period', ''), 'daily'), left(trim(p->>'title'), 80), left(nullif(trim(p->>'title_en'), ''), 80),
    left(nullif(trim(p->>'descr'), ''), 200), left(nullif(trim(p->>'descr_en'), ''), 200), left(nullif(trim(p->>'icon'), ''), 8),
    greatest(1, least(600, coalesce(nullif(p->>'target', '')::int, 1))), greatest(0, least(200, coalesce(nullif(p->>'points', '')::int, 5))),
    coalesce((p->>'always')::boolean, false), coalesce(nullif(p->>'sort', '')::int, 100), coalesce((p->>'active')::boolean, true))
  on conflict (id) do update set kind = excluded.kind, period = excluded.period, title = excluded.title, title_en = excluded.title_en, descr = excluded.descr,
    descr_en = excluded.descr_en, icon = excluded.icon, target = excluded.target, points = excluded.points, always = excluded.always, sort = excluded.sort, active = excluded.active;
  return mid;
end $$;

create or replace function public.admin_missions()
returns setof public.missions language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select * from public.missions order by period, sort, id; end $$;

create or replace function public.admin_pet_items()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return coalesce((select jsonb_agg(to_jsonb(i) || jsonb_build_object('owners', (select count(*) from public.pet_inv v where v.item_id = i.id and v.qty > 0),
    'sold', (select count(*) from public.pet_spend s where s.item_id = i.id and s.kind = 'buy'), 'won', (select count(*) from public.pet_spend s where s.prize = i.id)) order by i.sort)
    from public.pet_items i), '[]'::jsonb); end $$;

create or replace function public.admin_save_pet_item(p jsonb)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  update public.pet_items set cost = greatest(0, least(100000, coalesce(nullif(p->>'cost', '')::int, cost))),
    rarity = coalesce(nullif(p->>'rarity', ''), rarity), in_shop = coalesce((p->>'in_shop')::boolean, in_shop), in_box = coalesce((p->>'in_box')::boolean, in_box),
    active = coalesce((p->>'active')::boolean, active), name = coalesce(left(nullif(trim(p->>'name'), ''), 40), name), name_en = coalesce(left(nullif(trim(p->>'name_en'), ''), 40), name_en)
  where id = p->>'id';
  if not found then raise exception 'Artículo no encontrado'; end if;
end $$;

create or replace function public.admin_pet_stats()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('pets', (select count(*) from public.pets), 'active_today', (select count(distinct user_id) from public.pet_care where day = public.hn_today()),
    'boxes_today', (select count(*) from public.pet_spend where kind = 'box' and (created_at at time zone 'America/Tegucigalpa')::date = public.hn_today()),
    'spent_total', (select coalesce(sum(cost), 0) from public.pet_spend), 'pending_photos', (select count(*) from public.mission_claims where status = 'pending'),
    'push_subs', (select count(*) from public.push_subs where enabled), 'push_sent_today', (select count(*) from public.push_log where (sent_at at time zone 'America/Tegucigalpa')::date = public.hn_today()));
end $$;

-- ===== Fotos de misiones: bucket PRIVADO (solo su dueño y administradores) =====
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('misiones', 'misiones', false, 2097152, array['image/jpeg'])
on conflict (id) do update set public = false, file_size_limit = 2097152, allowed_mime_types = array['image/jpeg'];
drop policy if exists "mision sube foto" on storage.objects;
create policy "mision sube foto" on storage.objects for insert to authenticated with check (
  bucket_id = 'misiones' and name ~ ('^' || (select auth.uid())::text || '/' || to_char((now() at time zone 'America/Tegucigalpa')::date, 'YYYY-MM-DD') || '_[a-z0-9_]{2,30}\.jpg$'));
drop policy if exists "mision cambia foto" on storage.objects;
create policy "mision cambia foto" on storage.objects for update to authenticated using (
  bucket_id = 'misiones' and (storage.foldername(name))[1] = (select auth.uid())::text) with check (
  bucket_id = 'misiones' and name ~ ('^' || (select auth.uid())::text || '/' || to_char((now() at time zone 'America/Tegucigalpa')::date, 'YYYY-MM-DD') || '_[a-z0-9_]{2,30}\.jpg$'));
drop policy if exists "mision ve foto" on storage.objects;
create policy "mision ve foto" on storage.objects for select to authenticated using (
  bucket_id = 'misiones' and ((storage.foldername(name))[1] = (select auth.uid())::text or (select public.is_admin())));
drop policy if exists "mision borra foto" on storage.objects;
create policy "mision borra foto" on storage.objects for delete to authenticated using (
  bucket_id = 'misiones' and ((storage.foldername(name))[1] = (select auth.uid())::text or (select public.is_admin())));

-- ===== Avisos push =====
create table if not exists public.push_subs (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  endpoint text not null unique check (char_length(endpoint) <= 600),
  p256dh text not null check (char_length(p256dh) <= 200),
  auth text not null check (char_length(auth) <= 100),
  lang text not null default 'es' check (lang in ('es','en')),
  enabled boolean not null default true,
  created_at timestamptz not null default now()
);
create table if not exists public.push_log (
  id bigint generated always as identity primary key,
  user_id uuid references public.profiles(id) on delete cascade,
  kind text not null check (char_length(kind) <= 20),
  title text check (char_length(title) <= 120),
  ok boolean not null default true,
  sent_at timestamptz not null default now()
);
create index if not exists push_log_user_idx on public.push_log (user_id, sent_at desc);
alter table public.push_subs enable row level security;
alter table public.push_log enable row level security;
drop policy if exists "mis avisos" on public.push_subs;
create policy "mis avisos" on public.push_subs for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "admin ve envios" on public.push_log;
create policy "admin ve envios" on public.push_log for select to authenticated using ((select public.is_admin()));
revoke insert, update, delete on public.push_subs, public.push_log from anon, authenticated;
grant select on public.push_subs, public.push_log to authenticated;

create or replace function public.push_subscribe(sub jsonb, lg text default 'es')
returns void language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if coalesce(sub->>'endpoint', '') !~ '^https://' then raise exception 'Suscripción no válida'; end if;
  if (select count(*) from public.push_subs where user_id = uid) >= 5 then
    delete from public.push_subs where id = (select id from public.push_subs where user_id = uid order by created_at limit 1);
  end if;
  insert into public.push_subs (user_id, endpoint, p256dh, auth, lang)
  values (uid, left(sub->>'endpoint', 600), left(sub->'keys'->>'p256dh', 200), left(sub->'keys'->>'auth', 100), case when lg = 'en' then 'en' else 'es' end)
  on conflict (endpoint) do update set user_id = uid, p256dh = excluded.p256dh, auth = excluded.auth, lang = excluded.lang, enabled = true;
end $$;
create or replace function public.push_unsubscribe(ep text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'Necesitas iniciar sesión'; end if;
  delete from public.push_subs where endpoint = ep and user_id = auth.uid();
end $$;

-- Quién recibe aviso automático ahora: solo si de verdad le falta algo, máximo N al día y 3 horas entre avisos.
-- Solo la usa la función del servidor (service_role).
create or replace function public.push_candidates()
returns table (sub_id bigint, user_id uuid, endpoint text, p256dh text, auth text, lang text, kind text, name text)
language plpgsql stable security definer set search_path = '' as $$
declare mx int := public.setting_int('push_max_day', 2); d date := public.hn_today();
begin
  if coalesce((select value from public.settings where key = 'push_on'), 'true') <> 'true' then return; end if;
  return query
  with st as (
    select p.user_id, public.pet_now(p) s, p.asleep, p.streak, p.streak_day, p.free_box_day, p.login_day from public.pets p),
  need as (
    select st.user_id, case
      when (st.s->>'hunger')::real < 35 and not st.asleep then 'hambre'
      when (st.s->>'clean')::real < 30 then 'bano'
      when st.login_day < d - 1 then 'extrano'
      when (st.s->>'fun')::real < 30 and not st.asleep then 'jugar'
      when (case when st.streak_day >= d - 1 then st.streak else 0 end) >= public.setting_int('box_free_streak', 3) and coalesce(st.free_box_day, d - 1) < d then 'caja'
      else null end k
    from st)
  select s.id, s.user_id, s.endpoint, s.p256dh, s.auth, s.lang, n.k, pr.name
  from need n join public.push_subs s on s.user_id = n.user_id and s.enabled join public.profiles pr on pr.id = n.user_id
  where n.k is not null
    and (select count(*) from public.push_log l where l.user_id = n.user_id and l.kind <> 'manual' and (l.sent_at at time zone 'America/Tegucigalpa')::date = d) < mx
    and not exists (select 1 from public.push_log l where l.user_id = n.user_id and l.sent_at > now() - interval '3 hours');
end $$;

do $$ declare f text; begin
  foreach f in array array['pet_open()','pet_act(text,text)','pet_buy(text,int)','pet_wear(text,text)','pet_box(boolean)','missions_today()',
    'mission_claim(text)','mission_submit(text,text)','admin_mission_queue(text)','admin_mission_decide(bigint,boolean,text)','admin_save_mission(jsonb)',
    'admin_missions()','admin_pet_items()','admin_save_pet_item(jsonb)','admin_pet_stats()','push_subscribe(jsonb,text)','push_unsubscribe(text)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated, service_role', f);
  end loop;
  foreach f in array array['setting_int(text,int)','setting_json(text,jsonb)','pet_now(public.pets)','hn_today()','mission_key(text)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated, service_role', f);
  end loop;
  execute 'revoke all on function public.push_candidates() from anon, authenticated, public';
  execute 'grant execute on function public.push_candidates() to service_role';
end $$;
grant all on public.pet_items, public.pets, public.pet_inv, public.pet_spend, public.pet_care, public.missions, public.mission_claims, public.push_subs, public.push_log to service_role;
grant usage on all sequences in schema public to service_role;

-- ===== Panel: los totales de cada usuario también restan lo gastado en la mascota =====
create or replace function public.admin_users()
returns table (id uuid, email text, name text, avatar text, country text, is_admin boolean, points int, minutes int, episodes int, coupons int, created_at timestamptz, last_sign_in timestamptz, confirmed boolean)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query
  select p.id, u.email::text, p.name, p.avatar, p.country, p.is_admin, public.points_of(p.id),
    (coalesce((select sum(w.watched_s) from public.watch w where w.user_id = p.id),0) / 60)::int,
    (select count(*) from public.episode_views v where v.user_id = p.id)::int,
    (select count(*) from public.coupons c where c.user_id = p.id)::int,
    p.created_at, u.last_sign_in_at, u.email_confirmed_at is not null
  from public.profiles p join auth.users u on u.id = p.id
  order by p.created_at desc;
end $$;

-- Ficha del usuario: lo gastado incluye la mascota y el historial muestra la nota de cada punto
create or replace function public.admin_user_detail(uid uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r jsonb;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  select jsonb_build_object(
    'id', p.id, 'name', p.name, 'avatar', p.avatar, 'country', p.country, 'is_admin', p.is_admin, 'notif', p.notif,
    'email', u.email, 'created_at', p.created_at, 'last_sign_in', u.last_sign_in_at, 'confirmed', u.email_confirmed_at is not null,
    'earned', coalesce((select sum(amount) from public.points_log where user_id = p.id), 0),
    'spent', coalesce((select sum(cost) from public.coupons where user_id = p.id), 0) + coalesce((select sum(cost) from public.pet_spend where user_id = p.id), 0),
    'balance', public.points_of(p.id),
    'today', public.points_today(p.id),
    'by_kind', coalesce((select jsonb_object_agg(kind, s) from (select kind, sum(amount) s from public.points_log where user_id = p.id group by kind) k), '{}'::jsonb),
    'log', coalesce((select jsonb_agg(x order by x->>'at' desc) from (select jsonb_build_object('at', l.created_at, 'kind', l.kind, 'amount', l.amount, 'episode', coalesce(e.title, l.note)) x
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

