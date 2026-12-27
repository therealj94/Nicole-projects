-- Honduras Secreta · Niveles de Colmillín y "Premios de verdad" (sorteos con boletos). Se puede correr más de una vez.
-- La experiencia (XP) la calcula el servidor: un disparador sobre points_log convierte cada punto ganado
-- (cuidados, racha, minutos de episodios, misiones, sellos, calendario) en XP, con tope diario.
-- Los boletos de sorteo se ganan al subir a ciertos niveles y con misiones especiales. Nada se compra con dinero.

-- ===== Ajustes =====
insert into public.settings (key, value) values
  ('xp_daily_cap', '150'),
  ('xp_rates', '{"min":2,"bonus":2,"stamp":3,"pet":5,"mission":2,"daily":3}')
on conflict (key) do nothing;

-- Nuevo tipo de puntos: premio por subir de nivel
alter table public.points_log drop constraint if exists points_log_kind_check;
alter table public.points_log add constraint points_log_kind_check
  check (kind in ('min','bonus','guest','extra','stamp','welcome','pet','mission','daily','box','level'));
-- el tope de 60 diarios de videos no cuenta los premios de nivel
create or replace function public.points_today(uid uuid)
returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::int from public.points_log
  where user_id = uid and kind not in ('welcome','pet','mission','daily','box','level')
    and (created_at at time zone 'America/Tegucigalpa')::date = (now() at time zone 'America/Tegucigalpa')::date
$$;
revoke all on function public.points_today(uuid) from anon, authenticated, public;

-- ===== Niveles =====
create table if not exists public.pet_levels (
  lvl int primary key check (lvl between 1 and 99),
  name text not null check (char_length(name) <= 40),
  name_en text check (char_length(name_en) <= 40),
  xp int not null check (xp >= 0),
  icon text not null default '⭐' check (char_length(icon) <= 8),
  coins int not null default 0 check (coins between 0 and 1000),
  tickets int not null default 0 check (tickets between 0 and 20),
  gift_boxes int not null default 0 check (gift_boxes between 0 and 10),
  perk text check (char_length(perk) <= 120),
  perk_en text check (char_length(perk_en) <= 120)
);
-- Curva: XP total = 30 × (nivel − 1)^1.7, redondeado a decenas. Monedas = 5 + 2 × nivel (+50 cada 5 niveles).
insert into public.pet_levels (lvl, name, name_en, xp, icon, coins, tickets, gift_boxes, perk, perk_en)
select l.n, l.nm, l.en, case when l.n = 1 then 0 else (round(30 * power(l.n - 1, 1.7) / 10) * 10)::int end, l.ic,
  case when l.n = 1 then 0 else 5 + 2 * l.n + case when l.n % 5 = 0 then 50 else 0 end end,
  case l.n when 5 then 1 when 10 then 2 when 15 then 2 when 20 then 3 when 25 then 3 when 30 then 5 else 0 end,
  case when l.n in (3,5,8,10,12,15,18,20,22,25,28,30) then 1 else 0 end, l.pk, l.pke
from (values
 (1,'Pichón','Hatchling','🥚',null,null),
 (2,'Pollito curioso','Curious chick','🐣','Frase nueva al subir de nivel','A new phrase when leveling up'),
 (3,'Plumita viajera','Traveling feather','🪶','Caja de regalo','Gift box'),
 (4,'Aprendiz de mapas','Map apprentice','🗺️',null,null),
 (5,'Explorador catracho','Catracho explorer','🧭','Insignia de bronce y tu primer boleto de sorteo','Bronze badge and your first raffle ticket'),
 (6,'Amigo de la guara','Macaw''s friend','🦜',null,null),
 (7,'Caminante de la capital','Capital city walker','🏙️',null,null),
 (8,'Cazador de baleadas','Baleada hunter','🌮','Caja de regalo','Gift box'),
 (9,'Remero del Yojoa','Lake Yojoa rower','🛶',null,null),
 (10,'Guía de Copán','Copán guide','🗿','Insignia de plata, 2 boletos y caja de regalo','Silver badge, 2 tickets and a gift box'),
 (11,'Buzo de Utila','Utila diver','🤿',null,null),
 (12,'Escalador de Celaque','Celaque climber','⛰️','Caja de regalo','Gift box'),
 (13,'Amigo del jaguar','Jaguar''s friend','🐆',null,null),
 (14,'Navegante de Roatán','Roatán sailor','⛵',null,null),
 (15,'Guardián de la Mosquitia','Mosquitia guardian','🌿','2 boletos y caja de regalo','2 tickets and a gift box'),
 (16,'Bailarín de La Ceiba','La Ceiba dancer','💃',null,null),
 (17,'Sabio de Gracias','Sage of Gracias','📜',null,null),
 (18,'Explorador del Cusuco','Cusuco explorer','🐸','Caja de regalo','Gift box'),
 (19,'Piloto de Pico Bonito','Pico Bonito pilot','🪂',null,null),
 (20,'Capitán del Caribe','Caribbean captain','🏴‍☠️','Insignia de oro, 3 boletos y caja de regalo','Gold badge, 3 tickets and a gift box'),
 (21,'Explorador de Talgua','Talgua explorer','🔦',null,null),
 (22,'Escriba maya','Maya scribe','🪶','Caja de regalo','Gift box'),
 (23,'Corsario de Trujillo','Trujillo corsair','⚓',null,null),
 (24,'Héroe del Río Plátano','Río Plátano hero','🌊',null,null),
 (25,'Embajador catracho','Catracho ambassador','🎖️','3 boletos y caja de regalo','3 tickets and a gift box'),
 (26,'Espíritu de Lempira','Spirit of Lempira','🛡️',null,null),
 (27,'Maestro de la selva','Jungle master','🌴',null,null),
 (28,'Gran guara roja','Great scarlet macaw','❤️‍🔥','Caja de regalo','Gift box'),
 (29,'Tesoro nacional','National treasure','💎',null,null),
 (30,'Leyenda de Honduras','Legend of Honduras','👑','Insignia de diamante, 5 boletos y caja de regalo','Diamond badge, 5 tickets and a gift box')
) as l(n, nm, en, ic, pk, pke)
on conflict (lvl) do nothing;

-- Nivel mínimo para comprar cada objeto (los que ya lo tienen lo conservan)
alter table public.pet_items add column if not exists min_level int not null default 1 check (min_level between 1 and 99);
do $$ begin
  if not exists (select 1 from public.pet_items where min_level > 1) then
    update public.pet_items i set min_level = v.l from (values
      ('coco',2),('tajadas',3),('baleada',4),('tipico',8),
      ('mono',3),('lentes',5),('navidad',6),('bufanda',7),('pescador',9),('paja',11),('camisa',13),('capa',16),('maya',22),
      ('roatan',10),('ceiba',15),('copan',20),('carro',18),('lancha',25)) v(id, l) where i.id = v.id;
  end if;
end $$;

-- Misiones especiales que dan boletos de sorteo (además de monedas; la misión debe dar al menos 1 moneda)
alter table public.missions add column if not exists tickets int not null default 0 check (tickets between 0 and 10);
update public.missions set tickets = 1 where id in ('stamp_w','ep_w3') and tickets = 0;

-- ===== Experiencia de cada persona =====
create table if not exists public.pet_xp (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  xp int not null default 0, level int not null default 1,
  day date, today int not null default 0,
  tickets int not null default 0 check (tickets >= 0),
  gift_boxes int not null default 0 check (gift_boxes >= 0),
  seen_level int not null default 1,
  updated_at timestamptz not null default now()
);
create table if not exists public.ticket_log (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  amount int not null, reason text not null check (char_length(reason) <= 80),
  created_at timestamptz not null default now()
);
create index if not exists ticket_log_user_idx on public.ticket_log (user_id, created_at desc);

create or replace function public.lvl_of(x int)
returns int language sql stable security definer set search_path = '' as $$
  select coalesce((select max(lvl) from public.pet_levels where xp <= x), 1) $$;

-- Suma XP (con tope diario) y entrega los premios de cada nivel nuevo
create or replace function public.lvl_add(uid uuid, amt int, why text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare r public.pet_xp; d date := public.hn_today(); cap int := public.setting_int('xp_daily_cap', 150); got int; nl int; l public.pet_levels;
begin
  if uid is null or amt is null or amt <= 0 then return 0; end if;
  insert into public.pet_xp (user_id) values (uid) on conflict do nothing;
  select * into r from public.pet_xp where user_id = uid for update;
  if r.day is distinct from d then r.today := 0; end if;
  got := greatest(0, least(amt, cap - r.today));
  if got = 0 then update public.pet_xp set day = d, today = r.today where user_id = uid; return 0; end if;
  nl := public.lvl_of(r.xp + got);
  update public.pet_xp set xp = r.xp + got, day = d, today = r.today + got, level = greatest(r.level, nl), updated_at = now() where user_id = uid;
  if nl > r.level then
    for l in select * from public.pet_levels where lvl > r.level and lvl <= nl order by lvl loop
      if l.coins > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, l.coins, 'level', 'Nivel ' || l.lvl); end if;
      if l.tickets > 0 then
        update public.pet_xp set tickets = tickets + l.tickets where user_id = uid;
        insert into public.ticket_log (user_id, amount, reason) values (uid, l.tickets, 'Nivel ' || l.lvl);
      end if;
      if l.gift_boxes > 0 then update public.pet_xp set gift_boxes = gift_boxes + l.gift_boxes where user_id = uid; end if;
    end loop;
  end if;
  return got;
end $$;
revoke all on function public.lvl_add(uuid, int, text) from anon, authenticated, public;

-- Disparador: cada punto ganado se convierte en XP. Nunca rompe la acción original.
create or replace function public.lvl_on_points()
returns trigger language plpgsql security definer set search_path = '' as $$
declare rates jsonb; x int; t int;
begin
  if new.amount <= 0 or new.kind in ('level','welcome','guest','extra','box') then return new; end if;
  begin
    rates := public.setting_json('xp_rates', '{"min":2,"bonus":2,"stamp":3,"pet":5,"mission":2,"daily":3}');
    x := new.amount * greatest(0, least(20, coalesce((rates->>new.kind)::int, 0)));
    if x > 0 then perform public.lvl_add(new.user_id, x, new.kind); end if;
    if new.kind = 'mission' and new.note is not null then
      select tickets into t from public.missions where id = new.note;
      if coalesce(t, 0) > 0 then
        insert into public.pet_xp (user_id) values (new.user_id) on conflict do nothing;
        update public.pet_xp set tickets = tickets + t where user_id = new.user_id;
        insert into public.ticket_log (user_id, amount, reason) values (new.user_id, t, 'Misión ' || new.note);
      end if;
    end if;
  exception when others then
    raise warning 'lvl_on_points: %', sqlerrm;
  end;
  return new;
end $$;
revoke all on function public.lvl_on_points() from anon, authenticated, public;
drop trigger if exists lvl_points on public.points_log;
create trigger lvl_points after insert on public.points_log for each row execute function public.lvl_on_points();

-- Candado de nivel en la tienda (se revisa al registrar la compra)
create or replace function public.lvl_check_buy()
returns trigger language plpgsql security definer set search_path = '' as $$
declare need int; have int;
begin
  if new.kind <> 'buy' or new.item_id is null then return new; end if;
  select min_level into need from public.pet_items where id = new.item_id;
  select level into have from public.pet_xp where user_id = new.user_id;
  if coalesce(need, 1) > coalesce(have, 1) then raise exception 'Se desbloquea en el nivel %', need; end if;
  return new;
end $$;
revoke all on function public.lvl_check_buy() from anon, authenticated, public;
drop trigger if exists lvl_buy on public.pet_spend;
create trigger lvl_buy before insert on public.pet_spend for each row execute function public.lvl_check_buy();

-- Estado para la app
create or replace function public.lvl_state()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.pet_xp; cur public.pet_levels; nxt public.pet_levels; d date := public.hn_today();
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  insert into public.pet_xp (user_id) values (uid) on conflict do nothing;
  select * into r from public.pet_xp where user_id = uid;
  select * into cur from public.pet_levels where lvl = r.level;
  select * into nxt from public.pet_levels where lvl > r.level order by lvl limit 1;
  return jsonb_build_object('xp', r.xp, 'level', r.level, 'name', cur.name, 'name_en', cur.name_en, 'icon', cur.icon,
    'xp_from', coalesce(cur.xp, 0), 'xp_to', nxt.xp, 'max', nxt.lvl is null,
    'today', case when r.day = d then r.today else 0 end, 'cap', public.setting_int('xp_daily_cap', 150),
    'tickets', r.tickets, 'gift_boxes', r.gift_boxes, 'seen_level', r.seen_level,
    'tickets_in', coalesce((select sum(e.tickets) from public.prize_entries e join public.prizes p on p.id = e.prize_id where e.user_id = uid and p.status in ('abierto','cerrado')), 0),
    'wins', coalesce((select jsonb_agg(jsonb_build_object('id', w.id, 'prize_id', w.prize_id, 'title', p.title, 'title_en', p.title_en, 'status', w.status, 'partner', p.partner, 'claimed', w.adult_name is not null) order by w.picked_at desc)
      from public.prize_draws w join public.prizes p on p.id = w.prize_id where w.user_id = uid and w.status <> 'anulado'), '[]'::jsonb));
end $$;

create or replace function public.lvl_seen(l int)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'Necesitas iniciar sesión'; end if;
  update public.pet_xp set seen_level = least(level, greatest(seen_level, coalesce(l, 1))) where user_id = auth.uid();
end $$;

-- Caja de regalo por nivel: mismo sorteo que la caja misteriosa, sin costo y sin gastar las cajas del día
create or replace function public.lvl_gift_box()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); odds jsonb := public.setting_json('box_odds', '{"comun":70,"raro":22,"epico":7,"legendario":1}');
  dup jsonb := public.setting_json('box_dup', '{"comun":3,"raro":8,"epico":20,"legendario":60}');
  r float; acc float := 0; tot float; rar text := 'comun'; k text; it public.pet_items; coins int := 0; isdup boolean := false;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  update public.pet_xp set gift_boxes = gift_boxes - 1 where user_id = uid and gift_boxes > 0;
  if not found then raise exception 'No tienes cajas de regalo'; end if;
  perform public.pet_row(uid);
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
    insert into public.points_log (user_id, amount, kind, note) values (uid, coins, 'box', 'regalo repetido ' || it.id);
  else
    insert into public.pet_inv (user_id, item_id, qty) values (uid, it.id, 1)
      on conflict (user_id, item_id) do update set qty = least(999, public.pet_inv.qty + 1);
  end if;
  insert into public.pet_spend (user_id, item_id, kind, cost, prize, rarity) values (uid, it.id, 'box', 0, it.id, rar);
  return jsonb_build_object('prize', jsonb_build_object('id', it.id, 'kind', it.kind, 'name', it.name, 'name_en', it.name_en, 'img', it.img, 'rarity', rar),
    'dup', isdup, 'coins', coins, 'points', public.points_of(uid), 'gift_boxes', (select gift_boxes from public.pet_xp where user_id = uid));
end $$;

-- ===== Premios de verdad =====
create table if not exists public.prizes (
  id bigint generated always as identity primary key,
  title text not null check (char_length(title) <= 80),
  title_en text check (char_length(title_en) <= 80),
  descr text check (char_length(descr) <= 400),
  descr_en text check (char_length(descr_en) <= 400),
  kind text not null default 'experiencia' check (kind in ('vuelo','tour','hotel','experiencia','producto','otro')),
  img text check (char_length(img) <= 300),
  partner text check (char_length(partner) <= 80),
  partner_url text check (char_length(partner_url) <= 300),
  stock int not null default 1 check (stock between 1 and 100),
  min_level int not null default 5 check (min_level between 1 and 99),
  max_tickets int not null default 10 check (max_tickets between 1 and 100),
  ends_at date,
  status text not null default 'proximamente' check (status in ('oculto','proximamente','abierto','cerrado','sorteado','entregado')),
  is_example boolean not null default false,
  sort int not null default 100,
  created_at timestamptz not null default now()
);
create table if not exists public.prize_entries (
  prize_id bigint not null references public.prizes(id) on delete cascade,
  user_id uuid not null references public.profiles(id) on delete cascade,
  tickets int not null check (tickets > 0),
  created_at timestamptz not null default now(), updated_at timestamptz not null default now(),
  primary key (prize_id, user_id)
);
create table if not exists public.prize_draws (
  id bigint generated always as identity primary key,
  prize_id bigint not null references public.prizes(id) on delete cascade,
  user_id uuid references public.profiles(id) on delete set null,
  seed text not null, pick bigint not null, total bigint not null,
  pool jsonb not null,              -- lista ordenada de participantes y boletos en el momento del sorteo (para auditar)
  status text not null default 'ganador' check (status in ('ganador','reclamado','entregado','anulado')),
  adult_name text check (char_length(adult_name) <= 80),
  adult_phone text check (char_length(adult_phone) <= 30),
  accepted_at timestamptz, delivered_at timestamptz,
  note text check (char_length(note) <= 300),
  picked_by uuid, picked_at timestamptz not null default now()
);
create table if not exists public.prize_rules (
  id int primary key default 1 check (id = 1),
  body text not null check (char_length(body) <= 12000),
  updated_at timestamptz not null default now()
);
insert into public.prize_rules (id, body) values (1,
'BASES DEL SORTEO "PREMIOS DE VERDAD" DE HONDURAS SECRETA (BORRADOR: la administración debe revisarlas con asesoría legal antes de publicar premios reales)

1. Organiza: Honduras Secreta. Participar es gratis: no se vende ni se compra ningún boleto con dinero.
2. Los boletos se ganan al subir de nivel a Colmillín y con misiones especiales dentro de la app.
3. Cada premio indica su nivel mínimo, cantidad disponible, aliado o patrocinador y fecha límite para participar.
4. El sorteo se hace al azar en el servidor, después de la fecha límite. Cada boleto es una oportunidad. Queda un registro auditable de cada sorteo.
5. Si quien gana es menor de 18 años, el premio lo reclama y lo recibe su madre, padre o adulto responsable, con su nombre completo, teléfono y aceptación de estas bases. Los viajes de menores deben hacerse con un adulto responsable.
6. Quien gana tiene 15 días para reclamar el premio. Si no lo reclama, se puede sortear otra vez.
7. Los premios no se cambian por dinero. Las condiciones de uso (fechas, traslados, impuestos) las indica cada aliado.
8. Datos personales: solo se usan para entregar el premio.
9. Honduras Secreta puede cambiar o cancelar un premio si el aliado no puede cumplir, avisando en la app.')
on conflict (id) do nothing;

-- Ejemplos claramente marcados: NO son premios reales. La administradora los reemplaza por los reales con sus aliados.
insert into public.prizes (title, title_en, descr, descr_en, kind, img, partner, stock, min_level, max_tickets, status, is_example, sort)
select * from (values
 ('Vuelo a Roatán para 2 (ejemplo)','Flight to Roatán for 2 (example)','Ejemplo de premio: un vuelo ida y vuelta a Roatán. Se confirmará con un aliado.','Sample prize: a round-trip flight to Roatán. To be confirmed with a partner.','vuelo','img/d_roatan.jpg','Aliado por confirmar',1,15,10,'proximamente',true,1),
 ('Tour por las Ruinas de Copán (ejemplo)','Copán Ruins tour (example)','Ejemplo de premio: tour guiado en familia por Copán Ruinas.','Sample prize: a guided family tour of the Copán Ruins.','tour','img/d_copan.jpg','Aliado por confirmar',2,10,10,'proximamente',true,2),
 ('Noche de hotel en el Lago de Yojoa (ejemplo)','Hotel night at Lake Yojoa (example)','Ejemplo de premio: una noche de hotel para la familia.','Sample prize: one hotel night for the family.','hotel','img/d_yojoa.jpg','Aliado por confirmar',1,10,10,'proximamente',true,3),
 ('Aventura en las Cuevas de Talgua (ejemplo)','Talgua Caves adventure (example)','Ejemplo de premio: experiencia guiada en las cuevas.','Sample prize: a guided caves experience.','experiencia','img/d_talgua.jpg','Aliado por confirmar',3,5,5,'proximamente',true,4)
) v(a,b,c,d,e,f,g,h,i,j,k,l,m)
where not exists (select 1 from public.prizes);

alter table public.pet_levels enable row level security;
alter table public.pet_xp enable row level security;
alter table public.ticket_log enable row level security;
alter table public.prizes enable row level security;
alter table public.prize_entries enable row level security;
alter table public.prize_draws enable row level security;
alter table public.prize_rules enable row level security;
drop policy if exists "niveles visibles" on public.pet_levels;
create policy "niveles visibles" on public.pet_levels for select to anon, authenticated using (true);
drop policy if exists "premios visibles" on public.prizes;
create policy "premios visibles" on public.prizes for select to anon, authenticated using (status <> 'oculto' or (select public.is_admin()));
drop policy if exists "bases visibles" on public.prize_rules;
create policy "bases visibles" on public.prize_rules for select to anon, authenticated using (true);
drop policy if exists "mi xp" on public.pet_xp;
create policy "mi xp" on public.pet_xp for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mis boletos" on public.ticket_log;
create policy "mis boletos" on public.ticket_log for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mis participaciones" on public.prize_entries;
create policy "mis participaciones" on public.prize_entries for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "sorteos admin" on public.prize_draws;
create policy "sorteos admin" on public.prize_draws for select to authenticated using ((select public.is_admin()));
revoke insert, update, delete on public.pet_levels, public.pet_xp, public.ticket_log, public.prizes, public.prize_entries, public.prize_draws, public.prize_rules from anon, authenticated;
grant select on public.pet_levels, public.prizes, public.prize_rules to anon, authenticated;
grant select on public.pet_xp, public.ticket_log, public.prize_entries, public.prize_draws to authenticated;

-- Lista de premios con mi participación
create or replace function public.prize_list()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  return coalesce((select jsonb_agg(to_jsonb(p) || jsonb_build_object(
      'mine', coalesce((select e.tickets from public.prize_entries e where e.prize_id = p.id and e.user_id = uid), 0),
      'people', (select count(*) from public.prize_entries e where e.prize_id = p.id),
      'total', coalesce((select sum(e.tickets) from public.prize_entries e where e.prize_id = p.id), 0)) order by p.sort, p.id)
    from public.prizes p where p.status <> 'oculto'), '[]'::jsonb);
end $$;

-- Meter boletos en un premio
create or replace function public.prize_enter(pid bigint, n int default 1)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); p public.prizes; r public.pet_xp; mine int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into p from public.prizes where id = pid;
  if p.id is null or p.status = 'oculto' then raise exception 'Premio no encontrado'; end if;
  if p.status <> 'abierto' then raise exception 'Este premio todavía no recibe boletos'; end if;
  if p.ends_at is not null and p.ends_at < public.hn_today() then raise exception 'Ya cerró la participación'; end if;
  insert into public.pet_xp (user_id) values (uid) on conflict do nothing;
  select * into r from public.pet_xp where user_id = uid for update;
  if r.level < p.min_level then raise exception 'Se desbloquea en el nivel %', p.min_level; end if;
  n := greatest(1, least(coalesce(n, 1), 20));
  if r.tickets < n then raise exception 'No tienes boletos suficientes'; end if;
  mine := coalesce((select tickets from public.prize_entries where prize_id = pid and user_id = uid), 0);
  if mine + n > p.max_tickets then raise exception 'Máximo % boletos por persona en este premio', p.max_tickets; end if;
  update public.pet_xp set tickets = tickets - n where user_id = uid;
  insert into public.ticket_log (user_id, amount, reason) values (uid, -n, 'Premio ' || pid);
  insert into public.prize_entries (prize_id, user_id, tickets) values (pid, uid, n)
    on conflict (prize_id, user_id) do update set tickets = public.prize_entries.tickets + n, updated_at = now();
  return public.lvl_state();
end $$;

-- Quien gana: un adulto responsable reclama el premio
create or replace function public.prize_claim(did bigint, adult text, phone text, accept boolean)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); w public.prize_draws;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  select * into w from public.prize_draws where id = did and user_id = uid and status = 'ganador';
  if w.id is null then raise exception 'No encontramos ese premio'; end if;
  if coalesce(accept, false) is not true then raise exception 'Debes aceptar las bases del sorteo'; end if;
  if char_length(trim(coalesce(adult, ''))) < 5 then raise exception 'Escribe el nombre completo del adulto responsable'; end if;
  if char_length(regexp_replace(coalesce(phone, ''), '[^0-9]', '', 'g')) < 8 then raise exception 'Escribe un teléfono válido'; end if;
  update public.prize_draws set adult_name = left(trim(adult), 80), adult_phone = left(trim(phone), 30), accepted_at = now(), status = 'reclamado' where id = did;
  return public.lvl_state();
end $$;

-- ===== Panel =====
create or replace function public.admin_lvl_overview()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object(
    'levels', coalesce((select jsonb_agg(to_jsonb(l) || jsonb_build_object('people', (select count(*) from public.pet_xp x where x.level = l.lvl)) order by l.lvl) from public.pet_levels l), '[]'::jsonb),
    'prizes', coalesce((select jsonb_agg(to_jsonb(p) || jsonb_build_object('people', (select count(*) from public.prize_entries e where e.prize_id = p.id),
      'total', coalesce((select sum(e.tickets) from public.prize_entries e where e.prize_id = p.id), 0),
      'winners', coalesce((select jsonb_agg(jsonb_build_object('id', w.id, 'user', pr.name, 'status', w.status, 'adult', w.adult_name, 'phone', w.adult_phone, 'seed', w.seed, 'pick', w.pick, 'total', w.total, 'at', w.picked_at, 'accepted', w.accepted_at, 'delivered', w.delivered_at) order by w.id)
        from public.prize_draws w left join public.profiles pr on pr.id = w.user_id where w.prize_id = p.id), '[]'::jsonb)) order by p.sort, p.id) from public.prizes p), '[]'::jsonb),
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', i.id, 'name', i.name, 'kind', i.kind, 'img', i.img, 'cost', i.cost, 'rarity', i.rarity, 'min_level', i.min_level) order by i.min_level, i.sort) from public.pet_items i where i.active), '[]'::jsonb),
    'missions', coalesce((select jsonb_agg(jsonb_build_object('id', m.id, 'title', m.title, 'period', m.period, 'points', m.points, 'tickets', m.tickets, 'icon', m.icon) order by m.period, m.sort) from public.missions m where m.active), '[]'::jsonb),
    'rules', (select body from public.prize_rules where id = 1),
    'people', (select count(*) from public.pet_xp), 'tickets_out', coalesce((select sum(tickets) from public.pet_xp), 0),
    'top', coalesce((select jsonb_agg(x) from (select jsonb_build_object('name', pr.name, 'level', x.level, 'xp', x.xp, 'tickets', x.tickets) x from public.pet_xp x join public.profiles pr on pr.id = x.user_id order by x.xp desc limit 10) q), '[]'::jsonb));
end $$;

create or replace function public.admin_save_level(p jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare n int := (p->>'lvl')::int;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if n is null or n < 1 or n > 99 then raise exception 'Nivel no válido'; end if;
  if coalesce(trim(p->>'name'), '') = '' then raise exception 'Falta el nombre'; end if;
  insert into public.pet_levels (lvl, name, name_en, xp, icon, coins, tickets, gift_boxes, perk, perk_en)
  values (n, left(trim(p->>'name'), 40), left(nullif(trim(p->>'name_en'), ''), 40), case when n = 1 then 0 else greatest(1, coalesce(nullif(p->>'xp', '')::int, 0)) end,
    coalesce(left(nullif(trim(p->>'icon'), ''), 8), '⭐'), greatest(0, least(1000, coalesce(nullif(p->>'coins', '')::int, 0))),
    greatest(0, least(20, coalesce(nullif(p->>'tickets', '')::int, 0))), greatest(0, least(10, coalesce(nullif(p->>'gift_boxes', '')::int, 0))),
    left(nullif(trim(p->>'perk'), ''), 120), left(nullif(trim(p->>'perk_en'), ''), 120))
  on conflict (lvl) do update set name = excluded.name, name_en = excluded.name_en, xp = excluded.xp, icon = excluded.icon, coins = excluded.coins,
    tickets = excluded.tickets, gift_boxes = excluded.gift_boxes, perk = excluded.perk, perk_en = excluded.perk_en;
end $$;

create or replace function public.admin_set_item_level(item text, lvl int)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  update public.pet_items set min_level = greatest(1, least(99, coalesce(lvl, 1))) where id = item;
  if not found then raise exception 'Artículo no encontrado'; end if;
end $$;

create or replace function public.admin_set_mission_tickets(mid text, n int)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  update public.missions set tickets = greatest(0, least(10, coalesce(n, 0))) where id = mid;
  if not found then raise exception 'Misión no encontrada'; end if;
end $$;

create or replace function public.admin_save_prize(p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare pid bigint := nullif(p->>'id', '')::bigint;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'title'), '') = '' then raise exception 'Falta el nombre del premio'; end if;
  if pid is null then
    insert into public.prizes (title) values (left(trim(p->>'title'), 80)) returning id into pid;
  end if;
  update public.prizes set title = left(trim(p->>'title'), 80), title_en = left(nullif(trim(p->>'title_en'), ''), 80),
    descr = left(nullif(trim(p->>'descr'), ''), 400), descr_en = left(nullif(trim(p->>'descr_en'), ''), 400),
    kind = coalesce(nullif(p->>'kind', ''), 'experiencia'), img = left(nullif(trim(p->>'img'), ''), 300),
    partner = left(nullif(trim(p->>'partner'), ''), 80), partner_url = left(nullif(trim(p->>'partner_url'), ''), 300),
    stock = greatest(1, least(100, coalesce(nullif(p->>'stock', '')::int, 1))), min_level = greatest(1, least(99, coalesce(nullif(p->>'min_level', '')::int, 5))),
    max_tickets = greatest(1, least(100, coalesce(nullif(p->>'max_tickets', '')::int, 10))), ends_at = nullif(p->>'ends_at', '')::date,
    status = coalesce(nullif(p->>'status', ''), 'proximamente'), is_example = coalesce((p->>'is_example')::boolean, false), sort = coalesce(nullif(p->>'sort', '')::int, 100)
  where id = pid;
  return pid;
end $$;

create or replace function public.admin_delete_prize(pid bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if exists (select 1 from public.prize_entries where prize_id = pid) then raise exception 'Este premio ya tiene participantes: ocúltalo en vez de borrarlo'; end if;
  delete from public.prizes where id = pid;
end $$;

create or replace function public.admin_prize_entries(pid bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('name', pr.name, 'email', u.email, 'tickets', e.tickets, 'level', x.level, 'at', e.created_at) order by e.tickets desc, e.created_at)
    from public.prize_entries e join public.profiles pr on pr.id = e.user_id left join auth.users u on u.id = e.user_id left join public.pet_xp x on x.user_id = e.user_id
    where e.prize_id = pid), '[]'::jsonb); end $$;

-- Sorteo auditable: con la semilla y la lista guardadas, cualquiera puede repetir el cálculo.
-- boleto ganador = (primeros 15 dígitos hex de md5(semilla || ':' || ronda) como número) mod total de boletos;
-- se recorre la lista ordenada por fecha de participación y el boleto cae en la persona cuyo rango lo contiene.
create or replace function public.admin_prize_draw(pid bigint)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare p public.prizes; seed text := gen_random_uuid()::text; rnd int := 0; pool jsonb; total bigint; pick bigint; acc bigint; e jsonb; winner uuid;
  have int; excl uuid[] := '{}'; out jsonb := '[]'::jsonb;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  select * into p from public.prizes where id = pid for update;
  if p.id is null then raise exception 'Premio no encontrado'; end if;
  if p.is_example then raise exception 'Es un premio de ejemplo: cámbialo por uno real antes de sortear'; end if;
  if p.status not in ('abierto','cerrado','sorteado') then raise exception 'Primero abre o cierra el premio'; end if;
  excl := coalesce((select array_agg(user_id) from public.prize_draws where prize_id = pid and status <> 'anulado' and user_id is not null), '{}');
  have := (select count(*) from public.prize_draws where prize_id = pid and status <> 'anulado');
  if have >= p.stock then raise exception 'Ya se sortearon todas las unidades de este premio'; end if;
  while have < p.stock loop
    select jsonb_agg(jsonb_build_object('u', e.user_id, 't', e.tickets) order by e.created_at, e.user_id), sum(e.tickets) into pool, total
      from public.prize_entries e where e.prize_id = pid and not (e.user_id = any(excl));
    if coalesce(total, 0) = 0 then exit; end if;
    rnd := rnd + 1;
    pick := ('x' || substr(md5(seed || ':' || rnd), 1, 15))::bit(60)::bigint % total;
    acc := 0; winner := null;
    for e in select * from jsonb_array_elements(pool) loop
      acc := acc + (e->>'t')::bigint;
      if pick < acc then winner := (e->>'u')::uuid; exit; end if;
    end loop;
    insert into public.prize_draws (prize_id, user_id, seed, pick, total, pool, picked_by) values (pid, winner, seed || ':' || rnd, pick, total, pool, auth.uid());
    excl := excl || winner; have := have + 1;
    out := out || jsonb_build_object('user', winner, 'pick', pick, 'total', total);
  end loop;
  if jsonb_array_length(out) = 0 then raise exception 'No hay participantes'; end if;
  update public.prizes set status = 'sorteado' where id = pid;
  return out;
end $$;

create or replace function public.admin_prize_mark(did bigint, st text, why text default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if st not in ('ganador','reclamado','entregado','anulado') then raise exception 'Estado no válido'; end if;
  update public.prize_draws set status = st, delivered_at = case when st = 'entregado' then now() else delivered_at end,
    note = coalesce(left(nullif(trim(why), ''), 300), note) where id = did;
  if not found then raise exception 'Sorteo no encontrado'; end if;
  if st = 'entregado' then
    update public.prizes set status = 'entregado' where id = (select prize_id from public.prize_draws where id = did)
      and not exists (select 1 from public.prize_draws w where w.prize_id = prizes.id and w.status in ('ganador','reclamado'));
  end if;
end $$;

create or replace function public.admin_save_rules(body text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if char_length(coalesce(trim(body), '')) < 20 then raise exception 'Las bases están muy cortas'; end if;
  insert into public.prize_rules (id, body, updated_at) values (1, left(body, 12000), now())
  on conflict (id) do update set body = excluded.body, updated_at = now();
end $$;

do $$ declare f text; begin
  foreach f in array array['lvl_state()','lvl_seen(int)','lvl_gift_box()','prize_list()','prize_enter(bigint,int)','prize_claim(bigint,text,text,boolean)',
    'admin_lvl_overview()','admin_save_level(jsonb)','admin_set_item_level(text,int)','admin_set_mission_tickets(text,int)','admin_save_prize(jsonb)',
    'admin_delete_prize(bigint)','admin_prize_entries(bigint)','admin_prize_draw(bigint)','admin_prize_mark(bigint,text,text)','admin_save_rules(text)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated, service_role', f);
  end loop;
  execute 'revoke all on function public.lvl_of(int) from anon, authenticated, public';
end $$;
grant all on public.pet_levels, public.pet_xp, public.ticket_log, public.prizes, public.prize_entries, public.prize_draws, public.prize_rules to service_role;

-- XP inicial para quien ya tenía puntos (sin premios retroactivos ni pantalla de "subiste de nivel")
insert into public.pet_xp (user_id, xp, level, seen_level)
select l.user_id, s.x, public.lvl_of(s.x), public.lvl_of(s.x) from (select distinct user_id from public.points_log) l
cross join lateral (select coalesce(sum(amount * coalesce((public.setting_json('xp_rates', '{}')->>kind)::int, 0)), 0)::int x from public.points_log where user_id = l.user_id and amount > 0 and kind not in ('level','welcome','guest','extra','box')) s
on conflict (user_id) do nothing;
