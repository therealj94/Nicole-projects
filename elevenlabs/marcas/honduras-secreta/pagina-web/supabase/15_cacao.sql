-- Honduras Secreta · FICHAS y CACAO ("tickets de arcade") de Mi Colmillín: "¡Cruzá, Colmillín!", Modo Reto y premios reales.
-- Se puede correr más de una vez.
--
-- COMO EN LAS MÁQUINAS DE TICKETS: juegas con fichas, ganas cacao y lo cambias por premios. NADA se compra con dinero real.
--  * FICHAS: para jugar y retar. Se meten en "¡Cruzá, Colmillín!" y en el Modo Reto de Vuelo, Trivia, Memoria y Atrapa.
--    Mínimo 2 fichas por partida (más en los niveles altos). Salen gratis: premio diario, episodios, misiones, cuidar a Colmillín,
--    metas, logros y cambio de monedas (con tope diario). Compran premios de la app (ropa, cuartos, títulos, marcos, trofeo).
--    Las fichas NO se cambian directamente por cacao, monedas, cupones ni boletos.
--  * CACAO: el "ticket". Se cambia por premios reales de bajo valor (stickers, llavero o pin, boleto extra del Giveaway, peluche)
--    con la confirmación de un adulto. Nunca se mete en un juego ni se arriesga. Sale de:
--      - ¡Cruzá, Colmillín! al COBRAR: unos pocos granos de cacao según qué tan lejos llegó (10 granos = 1 cacao), con máximo por
--        partida proporcional a las casillas avanzadas. Si lo atropellan: 0.
--      - Modo Reto CUMPLIDO (habilidad): bono de cacao mayor, según el nivel, con máximo por reto y por día.
--      - Episodios completos, misiones, racha diaria, niveles de Colmillín, logros de habilidad y metas semanales.
--  * Todo el azar, los saldos y las metas se deciden AQUÍ (funciones security definer), nunca en el teléfono.
-- Fórmulas, probabilidades, simulaciones, tiempos para cada premio y reglas oficiales: ../cacao_reglas.md

-- ===== Ajustes (editables en el panel) =====
alter table public.settings drop constraint if exists settings_value_check;
alter table public.settings add constraint settings_value_check check (char_length(value) <= 2000);
insert into public.settings (key, value) values
 ('fichas_cfg', '{"on":true,"edge":0.04,"bet_max":100,
   "lv":{"facil":{"p":0.90,"n":16,"min":2,"t":0.07,"cap":1},"medio":{"p":0.78,"n":12,"min":4,"t":0.16,"cap":2},"hard":{"p":0.60,"n":8,"min":6,"t":0.36,"cap":4}},
   "daily":10,"daily_step":2,"daily_max":20,"welcome":30,"ex_rate":2,"ex_max":50,
   "episode":3,"episode_max":3,"mission":2,"mission_max":6,"care":2,
   "rate_min":20,"rate_day":200,"goal":5,"step_ms":350,"stale_min":30}'),
 ('reto_cfg', '{"tiers":{"facil":{"m":1.4,"min":2,"max":10,"c":0.5,"cap":4},"medio":{"m":2,"min":4,"max":15,"c":0.8,"cap":8},"hard":{"m":3.5,"min":6,"max":20,"c":1.2,"cap":16}},
   "cacao_day":30,"day_max":10,
   "games":{"vuelo":{"facil":{"zb":0,"goal":10},"medio":{"zb":3,"goal":15},"hard":{"zb":6,"goal":20}},
            "atrapa":{"facil":{"lv":3},"medio":{"lv":6},"hard":{"lv":9}},
            "memoria":{"facil":{"lv":2},"medio":{"lv":5},"hard":{"lv":8}},
            "trivia":{"facil":{"lv":2,"need":3,"tl":16},"medio":{"lv":5,"need":4,"tl":12},"hard":{"lv":8,"need":5,"tl":9}}}}'),
 ('cacao_cfg', '{"daily":6,"daily_cap":13,"streak":{"7":20,"14":40,"30":100},"episode":6,"episode_max":3,"mission":3,"mission_max":3,
   "pet_level":15,"record":3,"record_max":4,"game_level":2,"game_level_max":5,"gold":10,
   "weekly":{"dias5":40,"misiones8":30,"episodios3":30}}'),
 ('cacao_real_on', 'true'),
 ('giveaway_end', '2027-01-30T05:59:59Z')   -- 29 de enero, 11:59 p. m. hora de Honduras: después ya no se canjean boletos
on conflict (key) do nothing;

create or replace function public.fichas_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(public.setting_json('fichas_cfg', null), '{}'::jsonb) $$;
create or replace function public.reto_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(public.setting_json('reto_cfg', null), '{}'::jsonb) $$;
create or replace function public.cacao_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(public.setting_json('cacao_cfg', null), '{}'::jsonb) $$;
revoke all on function public.fichas_cfg(), public.reto_cfg(), public.cacao_cfg() from anon, public;

-- ===== Tablas =====
create table if not exists public.fichas_log (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  amount int not null check (amount between -100000 and 100000),
  kind text not null check (kind in ('welcome','daily','exchange','bet','win','refund','reto_bet','reto_win','mission','social','episode','care','goal','ach','buy','admin')),
  ref text check (char_length(ref) <= 80),
  created_at timestamptz not null default now()
);
create index if not exists fichas_log_user_idx on public.fichas_log (user_id, created_at desc);
create table if not exists public.cacao_log (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  amount int not null check (amount between -100000 and 100000),
  kind text not null check (kind in ('daily','streak','episode','mission','pet_level','record','game_level','medal','weekly','reto','cruza','redeem','refund','admin')),
  ref text check (char_length(ref) <= 80),
  created_at timestamptz not null default now()
);
create index if not exists cacao_log_user_idx on public.cacao_log (user_id, created_at desc);
create index if not exists cacao_log_time_idx on public.cacao_log (created_at);

-- Partidas con fichas. "crash" = casillas seguras sorteadas al empezar; nunca sale al teléfono mientras la partida está abierta.
create table if not exists public.fichas_runs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  kind text not null check (kind in ('cruza','reto')),
  lvl text not null check (lvl in ('facil','medio','hard')),
  game text check (game in ('vuelo','atrapa','memoria','trivia')),
  game_run uuid unique references public.game_runs(id) on delete set null,
  bet int not null check (bet between 1 and 100000),
  p numeric, n int, edge numeric, crash int, mult numeric,
  cfg jsonb not null default '{}'::jsonb, data jsonb not null default '{}'::jsonb,
  step int not null default 0,
  status text not null default 'open' check (status in ('open','cashed','lost','won','auto','rejected')),
  payout int not null default 0, cacao int not null default 0, granos int not null default 0,
  started_at timestamptz not null default now(), step_at timestamptz, ended_at timestamptz,
  day date not null default public.hn_today()
);
create index if not exists fichas_runs_user_idx on public.fichas_runs (user_id, started_at desc);
create index if not exists fichas_runs_week_idx on public.fichas_runs (ended_at desc) where status in ('cashed','won','auto');

create table if not exists public.fichas_wallet (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  daily_day date, daily_streak int not null default 0,
  ex_day date, ex_coins int not null default 0,
  bonus_day date, bonus jsonb not null default '{}'::jsonb,
  week date, week_done text[] not null default '{}',
  streak_paid int[] not null default '{}',
  granos int not null default 0 check (granos between 0 and 9),   -- granos de cacao que aún no completan 1 cacao
  cash_streak int not null default 0, best_streak int not null default 0,
  goals_day date, goals_done text[] not null default '{}',
  title text, frame text, seen_help boolean not null default false,
  created_at timestamptz not null default now()
);

create table if not exists public.fichas_items (
  id text primary key check (id ~ '^[a-z0-9_]{2,30}$'),
  kind text not null check (kind in ('pet','title','frame','trophy')),
  pet_item text references public.pet_items(id) on delete cascade,
  name text not null check (char_length(name) <= 40), name_en text check (char_length(name_en) <= 40),
  descr text check (char_length(descr) <= 120), descr_en text check (char_length(descr_en) <= 120),
  icon text check (char_length(icon) <= 60),
  cost int not null check (cost between 1 and 100000),
  sort int not null default 100, active boolean not null default true
);
create table if not exists public.fichas_inv (
  user_id uuid not null references public.profiles(id) on delete cascade,
  item_id text not null references public.fichas_items(id) on delete cascade,
  at timestamptz not null default now(),
  primary key (user_id, item_id)
);
create table if not exists public.fichas_ach (
  user_id uuid not null references public.profiles(id) on delete cascade,
  ach text not null check (ach ~ '^[a-z0-9_]{2,30}$'),
  at timestamptz not null default now(),
  primary key (user_id, ach)
);
create table if not exists public.cacao_rewards (
  id text primary key check (id ~ '^[a-z0-9_]{2,30}$'),
  kind text not null default 'fisico' check (kind in ('fisico','boleto')),
  name text not null check (char_length(name) <= 60), name_en text check (char_length(name_en) <= 60),
  descr text check (char_length(descr) <= 200), descr_en text check (char_length(descr_en) <= 200),
  img text check (char_length(img) <= 120),
  cost int not null check (cost between 1 and 1000000),
  stock int check (stock >= 0),
  per_user int not null default 1 check (per_user between 1 and 100),
  cost_lps numeric not null default 0,
  active boolean not null default true,
  sort int not null default 100
);
create table if not exists public.cacao_orders (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  reward_id text not null references public.cacao_rewards(id),
  cost int not null check (cost > 0),
  status text not null default 'pendiente' check (status in ('pendiente','preparando','enviado','entregado','cancelado')),
  adult_name text check (char_length(adult_name) <= 80), adult_phone text check (char_length(adult_phone) <= 30),
  address text check (char_length(address) <= 300), note text check (char_length(note) <= 200),
  user_seen boolean not null default true,
  created_at timestamptz not null default now(), updated_at timestamptz
);
create index if not exists cacao_orders_user_idx on public.cacao_orders (user_id, created_at desc);

alter table public.fichas_log enable row level security;
alter table public.cacao_log enable row level security;
alter table public.fichas_runs enable row level security;
alter table public.fichas_wallet enable row level security;
alter table public.fichas_items enable row level security;
alter table public.fichas_inv enable row level security;
alter table public.fichas_ach enable row level security;
alter table public.cacao_rewards enable row level security;
alter table public.cacao_orders enable row level security;
drop policy if exists "mis fichas" on public.fichas_log;
create policy "mis fichas" on public.fichas_log for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mi cacao" on public.cacao_log;
create policy "mi cacao" on public.cacao_log for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "premios de fichas" on public.fichas_items;
create policy "premios de fichas" on public.fichas_items for select using (active);
drop policy if exists "mis premios de fichas" on public.fichas_inv;
create policy "mis premios de fichas" on public.fichas_inv for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mis logros de fichas" on public.fichas_ach;
create policy "mis logros de fichas" on public.fichas_ach for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "premios reales" on public.cacao_rewards;
create policy "premios reales" on public.cacao_rewards for select using (active);
revoke all on public.fichas_log, public.cacao_log, public.fichas_runs, public.fichas_wallet, public.fichas_items, public.fichas_inv, public.fichas_ach,
  public.cacao_rewards, public.cacao_orders from anon, authenticated;
grant select on public.fichas_log, public.cacao_log, public.fichas_inv, public.fichas_ach to authenticated;
grant select on public.fichas_items, public.cacao_rewards to anon, authenticated;

-- ===== Catálogos =====
insert into public.pet_items (id, kind, name, name_en, img, cost, rarity, in_shop, in_box, effect, sort) values
 ('cc_corona','hat','Corona de cacao','Cacao crown','hat_cc_corona',0,'legendario',false,false,'{}',50),
 ('cc_sombrero','hat','Sombrero de oro','Golden explorer hat','hat_cc_sombrero',0,'legendario',false,false,'{}',51),
 ('cc_traje','body','Traje de carnaval','Carnival outfit','acc_cc_traje',0,'legendario',false,false,'{}',52),
 ('cc_capa','back','Capa de cacao','Cacao cape','acc_cc_capa',0,'legendario',false,false,'{}',53),
 ('cc_mirador','room','Mirador de Tegus','Tegus lookout','bg_cc_mirador',0,'legendario',false,false,'{}',54),
 ('cc_casa','room','La casa grande','The big house','bg_cc_casa',0,'legendario',false,false,'{}',55)
on conflict (id) do update set in_shop = false, in_box = false;

insert into public.fichas_items (id, kind, pet_item, name, name_en, descr, descr_en, icon, cost, sort) values
 ('t_cipote','title',null,'Cipote valiente','Brave kid','Título junto a tu apodo en los rankings','Title next to your nickname in the rankings','🏷️',60,10),
 ('t_catracho','title',null,'Catracho de oro','Golden catracho','Título junto a tu apodo en los rankings','Title next to your nickname in the rankings','🏷️',150,11),
 ('t_rapidito','title',null,'Rey del rapidito','Rapidito king','Título junto a tu apodo en los rankings','Title next to your nickname in the rankings','🚌',250,12),
 ('t_copan','title',null,'Leyenda de Copán','Copán legend','Título junto a tu apodo en los rankings','Title next to your nickname in the rankings','🗿',400,13),
 ('f_jade','frame',null,'Marco de jade maya','Maya jade frame','Marco para tu foto en los rankings','Frame for your picture in the rankings','🟢',120,20),
 ('f_carnaval','frame',null,'Marco de carnaval','Carnival frame','Marco para tu foto en los rankings','Frame for your picture in the rankings','🎉',220,21),
 ('f_cacao','frame',null,'Marco de cacao dorado','Golden cacao frame','Marco para tu foto en los rankings','Frame for your picture in the rankings','🟡',450,22),
 ('p_corona','pet','cc_corona','Corona de cacao','Cacao crown','Sombrero legendario para Colmillín','Legendary hat for Colmillín','hat_cc_corona',500,30),
 ('p_sombrero','pet','cc_sombrero','Sombrero de oro','Golden explorer hat','Su sombrero de explorador, pero de oro','His explorer hat, but in gold','hat_cc_sombrero',800,31),
 ('p_traje','pet','cc_traje','Traje de carnaval','Carnival outfit','Traje legendario de La Ceiba','Legendary La Ceiba outfit','acc_cc_traje',600,32),
 ('p_capa','pet','cc_capa','Capa de cacao','Cacao cape','Capa legendaria bordada en oro','Legendary gold-embroidered cape','acc_cc_capa',700,33),
 ('p_mirador','pet','cc_mirador','Mirador de Tegus','Tegus lookout','Cuarto premium con vista a la ciudad','Premium room with a city view','bg_cc_mirador',900,34),
 ('p_casa','pet','cc_casa','La casa grande','The big house','La mansión colonial de Colmillín','Colmillín''s colonial mansion','bg_cc_casa',1500,35),
 ('trofeo','trophy',null,'Trofeo Cacao de Oro','Golden Cacao Trophy','Brilla junto a tu apodo en todos los rankings','Shines next to your nickname in every ranking','🏆',2500,40)
on conflict (id) do nothing;

insert into public.cacao_rewards (id, kind, name, name_en, descr, descr_en, img, cost, stock, per_user, sort) values
 ('sticker','fisico','Stickers de Colmillín','Colmillín stickers','Paquete de stickers oficiales de Honduras Secreta','Pack of official Honduras Secreta stickers','img/cacao/r_sticker.webp',300,100,5,1),
 ('llavero','fisico','Llavero o pin de Colmillín','Colmillín keychain or pin','Llavero o pin oficial (según disponibilidad)','Official keychain or pin (as available)','img/cacao/r_llavero.webp',800,50,2,2),
 ('boleto','boleto','Boleto extra del Giveaway','Extra Giveaway ticket','Un boleto más para el sorteo del viaje a Roatán (máximo 20 boletos por persona, hasta el 29 de enero)','One more ticket for the Roatán trip giveaway (max 20 tickets per person, until January 29)','img/cacao/r_boleto.webp',1500,null,20,3),
 ('peluche','fisico','Peluche de Colmillín','Colmillín plush toy','Peluche oficial de la guara Colmillín','Official plush of Colmillín the macaw','img/cacao/r_peluche.webp',3000,20,1,4)
on conflict (id) do nothing;

-- ===== Ayudantes =====
create or replace function public.fichas_of(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::int from public.fichas_log where user_id = uid $$;
create or replace function public.cacao_of(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::int from public.cacao_log where user_id = uid $$;
create or replace function public.fichas_rand() returns float8 language sql volatile security definer set search_path = '' as $$
  select ((('x' || encode(extensions.gen_random_bytes(7), 'hex'))::bit(56)::bigint)::float8 + 1) / 72057594037927936.0 $$;
-- multiplicador de la casilla k: (1 − ventaja) / p^k, truncado a 2 decimales
create or replace function public.cruza_mult(p numeric, edge numeric, k int) returns numeric language sql immutable set search_path = '' as $$
  select case when k <= 0 then 1 else floor((1 - edge) / power(p, k) * 100) / 100 end $$;
-- granos de cacao al cobrar en la casilla k: bet × t × k, con máximo cap × 10 × k (10 granos = 1 cacao)
create or replace function public.cruza_granos(bet int, t numeric, cap numeric, k int) returns int language sql immutable set search_path = '' as $$
  select greatest(0, least(floor(coalesce(cap, 1) * 10 * k), floor(bet * coalesce(t, 0) * k)))::int $$;
create or replace function public.fichas_wallet_row(uid uuid) returns public.fichas_wallet language plpgsql security definer set search_path = '' as $$
declare w public.fichas_wallet;
begin
  insert into public.fichas_wallet (user_id) values (uid) on conflict do nothing;
  select * into w from public.fichas_wallet where user_id = uid;
  return w;
end $$;
-- Premio con tope diario por fuente: cur = 'f' (fichas) o 'c' (cacao). Devuelve lo entregado.
create or replace function public.hs_bonus(uid uuid, cur text, src text, amt int, cap int, ref text default null) returns int language plpgsql security definer set search_path = '' as $$
declare w public.fichas_wallet; d date := public.hn_today(); b jsonb; k text := cur || '_' || src; n int;
begin
  if uid is null or coalesce(amt, 0) <= 0 then return 0; end if;
  perform public.fichas_wallet_row(uid);
  select * into w from public.fichas_wallet where user_id = uid for update;
  b := case when w.bonus_day = d then w.bonus else '{}'::jsonb end;
  n := coalesce((b->>k)::int, 0);
  if cap is not null and n >= cap then return 0; end if;
  update public.fichas_wallet set bonus_day = d, bonus = b || jsonb_build_object(k, n + 1) where user_id = uid;
  if cur = 'f' then insert into public.fichas_log (user_id, amount, kind, ref) values (uid, amt, src, ref);
  else insert into public.cacao_log (user_id, amount, kind, ref) values (uid, amt, src, ref); end if;
  return amt;
end $$;
create or replace function public.fichas_badge(uid uuid) returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('nick', public.game_nick_of(uid), 'av', public.game_av_of(uid),
    'title', (select case when exists (select 1 from public.fichas_inv v where v.user_id = uid and v.item_id = w.title) then w.title end from public.fichas_wallet w where w.user_id = uid),
    'frame', (select case when exists (select 1 from public.fichas_inv v where v.user_id = uid and v.item_id = w.frame) then w.frame end from public.fichas_wallet w where w.user_id = uid),
    'trophy', exists (select 1 from public.fichas_inv v where v.user_id = uid and v.item_id = 'trofeo')) $$;
revoke all on function public.fichas_of(uuid), public.cacao_of(uuid), public.fichas_rand(), public.fichas_wallet_row(uuid),
  public.hs_bonus(uuid, text, text, int, int, text), public.fichas_badge(uuid) from anon, authenticated, public;

-- Límites anti-trampa (holgados): una partida abierta a la vez, ≤ rate_min por minuto, ≤ rate_day por día
create or replace function public.fichas_rate(uid uuid) returns void language plpgsql security definer set search_path = '' as $$
declare c jsonb := public.fichas_cfg(); n1 int; nd int; last timestamptz;
begin
  select max(started_at), count(*) filter (where started_at > now() - interval '1 minute'), count(*) filter (where day = public.hn_today())
    into last, n1, nd from public.fichas_runs where user_id = uid and started_at > now() - interval '2 days';
  if last is not null and now() - last < interval '700 milliseconds' then raise exception 'Más despacio'; end if;
  if n1 >= coalesce((c->>'rate_min')::int, 20) then raise exception 'Muchas partidas seguidas: espera un minuto'; end if;
  if nd >= coalesce((c->>'rate_day')::int, 600) then raise exception 'Llegaste al máximo de partidas de hoy'; end if;
end $$;
revoke all on function public.fichas_rate(uuid) from anon, authenticated, public;

-- Pagar un cobro de Cruza: fichas × multiplicador + granos de cacao (los granos sueltos se guardan para la próxima)
create or replace function public.cruza_pay(rid uuid, k int, st text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare r public.fichas_runs; w public.fichas_wallet; m numeric; pay int; gr int; tot int; ca int;
begin
  select * into r from public.fichas_runs where id = rid;
  m := public.cruza_mult(r.p, r.edge, k);
  pay := floor(r.bet * m)::int;
  gr := public.cruza_granos(r.bet, (r.cfg->>'t')::numeric, (r.cfg->>'cap')::numeric, k);
  w := public.fichas_wallet_row(r.user_id);
  tot := w.granos + gr; ca := tot / 10;
  update public.fichas_runs set step = k, status = st, payout = pay, mult = m, granos = gr, cacao = ca, ended_at = now(), step_at = now() where id = rid;
  insert into public.fichas_log (user_id, amount, kind, ref) values (r.user_id, pay, 'win', rid::text);
  if ca > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (r.user_id, ca, 'cruza', r.lvl || ' ' || k); end if;
  update public.fichas_wallet set granos = tot % 10, cash_streak = cash_streak + 1, best_streak = greatest(best_streak, cash_streak + 1) where user_id = r.user_id;
  return jsonb_build_object('payout', pay, 'mult', m, 'granos', gr, 'cacao_won', ca, 'granos_left', tot % 10, 'streak', w.cash_streak + 1);
end $$;
revoke all on function public.cruza_pay(uuid, int, text) from anon, authenticated, public;

-- Partidas abandonadas: Cruza se cobra sola donde quedó (o devuelve lo metido si no avanzó); un Reto abandonado cuenta como no cumplido
create or replace function public.fichas_close_stale(uid uuid) returns void language plpgsql security definer set search_path = '' as $$
declare r record;
begin
  for r in select * from public.fichas_runs where user_id = uid and status = 'open'
      and started_at < now() - make_interval(mins => case when kind = 'cruza' then coalesce((public.fichas_cfg()->>'stale_min')::int, 30) else 40 end) for update loop
    if r.kind = 'cruza' then
      if r.step = 0 then
        update public.fichas_runs set status = 'auto', payout = r.bet, mult = 1, ended_at = now() where id = r.id;
        insert into public.fichas_log (user_id, amount, kind, ref) values (uid, r.bet, 'refund', 'auto ' || r.id::text);
      else perform public.cruza_pay(r.id, r.step, 'auto'); end if;
    else
      update public.fichas_runs set status = 'lost', ended_at = now() where id = r.id;
      update public.game_runs set status = 'rejected', ended_at = now() where id = r.game_run and status = 'open';
    end if;
  end loop;
end $$;
revoke all on function public.fichas_close_stale(uuid) from anon, authenticated, public;

-- ===== Metas del día y logros (pagan fichas) =====
create or replace function public.fichas_goals_list() returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(g order by o), '[]'::jsonb) from (
    select g, row_number() over (order by md5(g->>'id' || public.hn_today()::text)) o from jsonb_array_elements('[
      {"id":"cobra3","es":"Cobrá 3 veces en ¡Cruzá, Colmillín!","en":"Cash out 3 times in Colmillín Crossing","n":3},
      {"id":"casillas5","es":"Pasá 5 casillas en una partida","en":"Cross 5 tiles in one run","n":5},
      {"id":"x3","es":"Cobrá con ×3 o más","en":"Cash out at ×3 or more","n":1},
      {"id":"medio","es":"Cobrá una vez en nivel Medio","en":"Cash out once on Medium","n":1},
      {"id":"reto1","es":"Cumplí un Modo Reto en cualquier juego","en":"Complete a Challenge Mode in any game","n":1},
      {"id":"zonas","es":"Llegá a Roatán (zona 3)","en":"Reach Roatán (zone 3)","n":1}]'::jsonb) g) x where o <= 3 $$;
create or replace function public.cruza_passed(r public.fichas_runs) returns int language sql immutable set search_path = '' as $$
  select case when r.status = 'lost' then r.step - 1 else r.step end $$;
create or replace function public.fichas_goal_progress(uid uuid, gid text) returns int language sql stable security definer set search_path = '' as $$
  select coalesce(case gid
    when 'cobra3' then (select count(*) from public.fichas_runs where user_id = uid and day = public.hn_today() and kind = 'cruza' and status in ('cashed','auto') and step > 0)
    when 'casillas5' then (select coalesce(max(public.cruza_passed(r)), 0) from public.fichas_runs r where user_id = uid and day = public.hn_today() and kind = 'cruza')
    when 'x3' then (select count(*) from public.fichas_runs where user_id = uid and day = public.hn_today() and kind = 'cruza' and status in ('cashed','auto') and mult >= 3)
    when 'medio' then (select count(*) from public.fichas_runs where user_id = uid and day = public.hn_today() and kind = 'cruza' and lvl = 'medio' and status in ('cashed','auto') and step > 0)
    when 'reto1' then (select count(*) from public.fichas_runs where user_id = uid and day = public.hn_today() and kind = 'reto' and status = 'won')
    when 'zonas' then (select count(*) from public.fichas_runs r where user_id = uid and day = public.hn_today() and kind = 'cruza'
                        and public.cruza_passed(r) > 0 and floor((public.cruza_passed(r) - 1) * 5.0 / n) >= 2)
    else 0 end, 0)::int $$;

create or replace function public.fichas_rewards(uid uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare w public.fichas_wallet := public.fichas_wallet_row(uid); g jsonb; got jsonb := '[]'::jsonb; amt int := coalesce((public.fichas_cfg()->>'goal')::int, 5);
  a record; d date := public.hn_today();
begin
  if w.goals_day is distinct from d then update public.fichas_wallet set goals_day = d, goals_done = '{}' where user_id = uid; w.goals_done := '{}'; end if;
  for g in select * from jsonb_array_elements(public.fichas_goals_list()) loop
    if not (g->>'id' = any(w.goals_done)) and public.fichas_goal_progress(uid, g->>'id') >= (g->>'n')::int then
      update public.fichas_wallet set goals_done = array_append(goals_done, g->>'id') where user_id = uid;
      w.goals_done := array_append(w.goals_done, g->>'id');
      insert into public.fichas_log (user_id, amount, kind, ref) values (uid, amt, 'goal', g->>'id');
      got := got || jsonb_build_object('type', 'goal', 'id', g->>'id', 'es', g->>'es', 'en', g->>'en', 'fichas', amt);
    end if;
  end loop;
  for a in select * from (values
      ('primer_cobro', 5, exists (select 1 from public.fichas_runs where user_id = uid and kind = 'cruza' and status = 'cashed' and step > 0)),
      ('tegus', 5, exists (select 1 from public.fichas_runs r where user_id = uid and kind = 'cruza' and public.cruza_passed(r) > 0 and floor((public.cruza_passed(r) - 1) * 5.0 / n) >= 1)),
      ('racha5', 15, (select best_streak from public.fichas_wallet where user_id = uid) >= 5),
      ('valiente', 20, exists (select 1 from public.fichas_runs where user_id = uid and kind = 'cruza' and lvl = 'hard' and status = 'cashed' and mult >= 5)),
      ('honduras', 25, exists (select 1 from public.fichas_runs where user_id = uid and kind = 'cruza' and status = 'cashed' and step >= n)),
      ('leyenda', 100, exists (select 1 from public.fichas_runs where user_id = uid and kind = 'cruza' and lvl = 'hard' and status = 'cashed' and step >= n)),
      ('retador', 10, exists (select 1 from public.fichas_runs where user_id = uid and kind = 'reto' and status = 'won')),
      ('hardcore', 30, exists (select 1 from public.fichas_runs where user_id = uid and kind = 'reto' and lvl = 'hard' and status = 'won'))
    ) as t(id, amt, ok) loop
    if a.ok then
      insert into public.fichas_ach (user_id, ach) values (uid, a.id) on conflict do nothing;
      if found then
        insert into public.fichas_log (user_id, amount, kind, ref) values (uid, a.amt, 'ach', a.id);
        got := got || jsonb_build_object('type', 'ach', 'id', a.id, 'fichas', a.amt);
      end if;
    end if;
  end loop;
  return got;
end $$;
revoke all on function public.fichas_goals_list(), public.fichas_goal_progress(uuid, text), public.fichas_rewards(uuid), public.cruza_passed(public.fichas_runs) from anon, authenticated, public;

-- ===== Metas semanales de cacao (se pagan solas al cumplirse) =====
create or replace function public.cacao_weekly(uid uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare cc jsonb := coalesce(public.cacao_cfg()->'weekly', '{}'::jsonb); w public.fichas_wallet := public.fichas_wallet_row(uid);
  wk date := date_trunc('week', public.hn_today())::date; since timestamptz := (wk::timestamp at time zone 'America/Tegucigalpa');
  r jsonb := '[]'::jsonb; k text; prog int; need int; done text[]; paid jsonb := '[]'::jsonb;
begin
  done := case when w.week = wk then w.week_done else '{}' end;
  if w.week is distinct from wk then update public.fichas_wallet set week = wk, week_done = '{}' where user_id = uid; end if;
  for k in select * from jsonb_object_keys(cc) loop
    need := case k when 'dias5' then 5 when 'misiones8' then 8 when 'episodios3' then 3 else 999 end;
    prog := case k
      when 'dias5' then (select count(*) from public.fichas_log where user_id = uid and kind = 'daily' and created_at >= since)
      when 'misiones8' then (select count(*) from public.mission_claims where user_id = uid and status in ('done','approved') and coalesce(reviewed_at, created_at) >= since)
      when 'episodios3' then (select count(*) from public.watch where user_id = uid and completed_at >= since)
      else 0 end;
    if prog >= need and not (k = any(done)) and coalesce((cc->>k)::int, 0) > 0 then
      done := array_append(done, k);
      update public.fichas_wallet set week = wk, week_done = done where user_id = uid;
      insert into public.cacao_log (user_id, amount, kind, ref) values (uid, (cc->>k)::int, 'weekly', k || ' ' || wk);
      paid := paid || jsonb_build_object('id', k, 'cacao', (cc->>k)::int);
    end if;
    r := r || jsonb_build_object('id', k, 'n', need, 'prog', least(prog, need), 'cacao', (cc->>k)::int, 'done', k = any(done));
  end loop;
  return jsonb_build_object('list', r, 'paid', paid);
end $$;
revoke all on function public.cacao_weekly(uuid) from anon, authenticated, public;

-- ===== Estado para la pantalla =====
create or replace function public.cruza_levels() returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare c jsonb := public.fichas_cfg(); lv jsonb := '{}'::jsonb; k text; e numeric := coalesce((c->>'edge')::numeric, 0.04);
begin
  for k in select jsonb_object_keys(c->'lv') loop
    lv := lv || jsonb_build_object(k, jsonb_build_object('p', (c->'lv'->k->>'p')::numeric, 'n', (c->'lv'->k->>'n')::int, 'min', coalesce((c->'lv'->k->>'min')::int, 2),
      't', (c->'lv'->k->>'t')::numeric, 'cap', (c->'lv'->k->>'cap')::numeric,
      'mult', (select jsonb_agg(public.cruza_mult((c->'lv'->k->>'p')::numeric, e, i) order by i) from generate_series(1, (c->'lv'->k->>'n')::int) i),
      'reach', (select jsonb_agg(round(power((c->'lv'->k->>'p')::numeric, i) * 100, 1) order by i) from generate_series(1, (c->'lv'->k->>'n')::int) i)));
  end loop;
  return lv;
end $$;

create or replace function public.fichas_state() returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.fichas_cfg(); w public.fichas_wallet; d date := public.hn_today(); o public.fichas_runs; gl jsonb; wk jsonb;
  rw jsonb := (select coalesce(jsonb_agg(to_jsonb(r) - 'cost_lps' order by r.sort), '[]'::jsonb) from public.cacao_rewards r where r.active);
  base jsonb := jsonb_build_object('on', coalesce((c->>'on')::boolean, true), 'lv', public.cruza_levels(), 'edge', c->'edge', 'bet_max', coalesce((c->>'bet_max')::int, 100),
    'reto', public.reto_cfg(), 'cacao_cfg', public.cacao_cfg(), 'rewards', rw, 'giveaway_end', (select value from public.settings where key = 'giveaway_end'),
    'real_on', coalesce((select value from public.settings where key = 'cacao_real_on'), 'true') = 'true');
begin
  if uid is null then return base || jsonb_build_object('guest', true); end if;
  perform public.fichas_close_stale(uid);
  w := public.fichas_wallet_row(uid);
  wk := public.cacao_weekly(uid);
  select * into o from public.fichas_runs where user_id = uid and status = 'open' and kind = 'cruza' order by started_at desc limit 1;
  select coalesce(jsonb_agg(g || jsonb_build_object('done', (g->>'id') = any(case when w.goals_day = d then w.goals_done else '{}' end),
      'prog', least((g->>'n')::int, public.fichas_goal_progress(uid, g->>'id')))), '[]'::jsonb) into gl from jsonb_array_elements(public.fichas_goals_list()) g;
  w := public.fichas_wallet_row(uid);
  return base || jsonb_build_object('fichas', public.fichas_of(uid), 'cacao', public.cacao_of(uid), 'granos', w.granos, 'coins', public.points_of(uid),
    'daily_ready', w.daily_day is distinct from d,
    'daily_amt', least(coalesce((c->>'daily_max')::int, 20), coalesce((c->>'daily')::int, 10) + coalesce((c->>'daily_step')::int, 2) * least(5, case when w.daily_day = d - 1 then w.daily_streak else 0 end)),
    'daily_streak', case when w.daily_day >= d - 1 then w.daily_streak else 0 end, 'first', w.daily_day is null, 'seen_help', w.seen_help,
    'ex_rate', coalesce((c->>'ex_rate')::int, 2), 'ex_max', coalesce((c->>'ex_max')::int, 50), 'ex_used', case when w.ex_day = d then w.ex_coins else 0 end,
    'streak', w.cash_streak, 'best_streak', w.best_streak, 'goals', gl, 'goal_amt', coalesce((c->>'goal')::int, 5), 'weekly', wk->'list', 'weekly_paid', wk->'paid',
    'reto_cacao_today', coalesce((select sum(cacao) from public.fichas_runs where user_id = uid and kind = 'reto' and day = d and status = 'won'), 0),
    'reto_today', (select count(*) from public.fichas_runs where user_id = uid and kind = 'reto' and day = d),
    'cacao_today', coalesce((select sum(amount) from public.cacao_log where user_id = uid and amount > 0 and kind <> 'refund' and created_at >= (d::timestamp at time zone 'America/Tegucigalpa')), 0),
    'ach', coalesce((select jsonb_agg(ach) from public.fichas_ach where user_id = uid), '[]'::jsonb),
    'best', coalesce((select jsonb_object_agg(lvl, m) from (select lvl, max(mult) m from public.fichas_runs where user_id = uid and kind = 'cruza' and status in ('cashed','auto') and step > 0 group by lvl) b), '{}'::jsonb),
    'open', case when o.id is null then null else jsonb_build_object('run', o.id, 'lvl', o.lvl, 'bet', o.bet, 'step', o.step, 'n', o.n) end,
    'inv', coalesce((select jsonb_agg(item_id) from public.fichas_inv where user_id = uid), '[]'::jsonb),
    'title', w.title, 'frame', w.frame, 'nick', public.game_nick_of(uid),
    'has_nick', exists (select 1 from public.game_profile where user_id = uid and nick is not null),
    'tickets', coalesce((select tickets from public.pet_xp where user_id = uid), 0),
    'orders', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'reward', x.reward_id, 'cost', x.cost, 'status', x.status, 'at', x.created_at, 'new', not x.user_seen, 'note', x.note) order by x.created_at desc)
       from public.cacao_orders x where x.user_id = uid), '[]'::jsonb));
end $$;

create or replace function public.fichas_seen(what text) returns boolean language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  if uid is null then return false; end if;
  perform public.fichas_wallet_row(uid);
  if what = 'help' then update public.fichas_wallet set seen_help = true where user_id = uid; end if;
  if what = 'orders' then update public.cacao_orders set user_seen = true where user_id = uid and not user_seen; end if;
  return true;
end $$;

-- ===== Premio del día: fichas gratis (la racha las sube) + cacao de racha (bono en los días 7, 14 y 30) =====
create or replace function public.fichas_daily() returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.fichas_cfg(); cc jsonb := public.cacao_cfg(); w public.fichas_wallet; d date := public.hn_today();
  st int; amt int; wel int := 0; ca int; ms int := 0; k text;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  w := public.fichas_wallet_row(uid);
  if w.daily_day = d then raise exception 'Ya recogiste tu premio de hoy'; end if;
  st := case when w.daily_day = d - 1 then w.daily_streak + 1 else 1 end;
  amt := least(coalesce((c->>'daily_max')::int, 20), coalesce((c->>'daily')::int, 10) + coalesce((c->>'daily_step')::int, 2) * least(5, st - 1));
  if w.daily_day is null then wel := greatest(0, least(200, coalesce((c->>'welcome')::int, 30))); end if;
  ca := least(coalesce((cc->>'daily_cap')::int, 13), coalesce((cc->>'daily')::int, 6) + least(7, st - 1));
  update public.fichas_wallet set daily_day = d, daily_streak = st, streak_paid = case when st = 1 then '{}' else streak_paid end where user_id = uid;
  insert into public.fichas_log (user_id, amount, kind, ref) values (uid, amt, 'daily', 'racha ' || st);
  if wel > 0 then insert into public.fichas_log (user_id, amount, kind, ref) values (uid, wel, 'welcome', null); end if;
  insert into public.cacao_log (user_id, amount, kind, ref) values (uid, ca, 'daily', 'racha ' || st);
  for k in select * from jsonb_object_keys(coalesce(cc->'streak', '{}'::jsonb)) loop
    if st >= k::int and not (k::int = any(coalesce((select streak_paid from public.fichas_wallet where user_id = uid), '{}'))) then
      update public.fichas_wallet set streak_paid = array_append(streak_paid, k::int) where user_id = uid;
      insert into public.cacao_log (user_id, amount, kind, ref) values (uid, (cc->'streak'->>k)::int, 'streak', 'racha ' || k);
      ms := ms + (cc->'streak'->>k)::int;
    end if;
  end loop;
  return jsonb_build_object('fichas_added', amt + wel, 'daily', amt, 'welcome', wel, 'streak', st, 'cacao_added', ca + ms, 'streak_bonus', ms,
    'fichas', public.fichas_of(uid), 'cacao', public.cacao_of(uid));
end $$;

-- ===== Monedas → fichas (una sola dirección, tope diario de monedas) =====
do $$ begin
  alter table public.pet_spend drop constraint if exists pet_spend_kind_check;
  alter table public.pet_spend add constraint pet_spend_kind_check check (kind in ('buy','box','fichas'));
end $$;
create or replace function public.fichas_exchange(coins int) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.fichas_cfg(); w public.fichas_wallet; d date := public.hn_today(); rate int := greatest(1, coalesce((c->>'ex_rate')::int, 2));
  used int; mx int := coalesce((c->>'ex_max')::int, 50); got int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  w := public.fichas_wallet_row(uid);
  used := case when w.ex_day = d then w.ex_coins else 0 end;
  if coins is null or coins < rate or coins % rate <> 0 then raise exception 'Cambia de % en % monedas', rate, rate; end if;
  if used + coins > mx then raise exception 'Hoy solo puedes cambiar % monedas más', greatest(0, mx - used); end if;
  if public.points_of(uid) < coins then raise exception 'No tienes monedas suficientes'; end if;
  got := coins / rate;
  insert into public.pet_spend (user_id, item_id, kind, cost) values (uid, null, 'fichas', coins);
  update public.fichas_wallet set ex_day = d, ex_coins = used + coins where user_id = uid;
  insert into public.fichas_log (user_id, amount, kind, ref) values (uid, got, 'exchange', coins || ' monedas');
  return jsonb_build_object('added', got, 'fichas', public.fichas_of(uid), 'points', public.points_of(uid), 'ex_used', used + coins, 'ex_max', mx);
end $$;

-- ===== ¡Cruzá, Colmillín! =====
-- Empezar: se cobran las fichas metidas y el servidor sortea en secreto cuántas casillas son seguras.
-- P(llegar a la casilla k) = p^k; pagar (1 − ventaja)/p^k en la casilla k da el mismo retorno esperado en fichas (1 − ventaja) en cualquier casilla.
create or replace function public.cruza_start(lvl text, bet int) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.fichas_cfg(); L jsonb; p numeric; n int; e numeric; u float8; cr int; rid uuid; mn int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if coalesce((c->>'on')::boolean, true) = false then raise exception 'El juego está cerrado por ahora'; end if;
  L := c->'lv'->lvl;
  if L is null then raise exception 'Nivel no válido'; end if;
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  perform public.fichas_close_stale(uid);
  if exists (select 1 from public.fichas_runs where user_id = uid and status = 'open') then raise exception 'Ya tienes una partida abierta'; end if;
  perform public.fichas_rate(uid);
  mn := greatest(2, coalesce((L->>'min')::int, 2));
  if bet is null or bet < mn or bet > coalesce((c->>'bet_max')::int, 100) then raise exception 'Elige entre % y % fichas', mn, coalesce((c->>'bet_max')::int, 100); end if;
  if public.fichas_of(uid) < bet then raise exception 'No tienes fichas suficientes'; end if;
  p := (L->>'p')::numeric; n := (L->>'n')::int; e := coalesce((c->>'edge')::numeric, 0.04);
  if p <= 0 or p >= 1 or n < 1 or n > 40 or e < 0 or e > 0.5 then raise exception 'Configuración no válida'; end if;
  u := public.fichas_rand();
  cr := least(n, floor(ln(u) / ln(p::float8))::int);
  insert into public.fichas_runs (user_id, kind, lvl, bet, p, n, edge, crash, cfg)
    values (uid, 'cruza', lvl, bet, p, n, e, cr, jsonb_build_object('t', coalesce((L->>'t')::numeric, 0), 'cap', coalesce((L->>'cap')::numeric, 1))) returning id into rid;
  insert into public.fichas_log (user_id, amount, kind, ref) values (uid, -bet, 'bet', rid::text);
  return jsonb_build_object('run', rid, 'lvl', lvl, 'bet', bet, 'n', n, 'p', p,
    'mult', (select jsonb_agg(public.cruza_mult(p, e, i) order by i) from generate_series(1, n) i),
    'granos', (select jsonb_agg(public.cruza_granos(bet, (L->>'t')::numeric, (L->>'cap')::numeric, i) order by i) from generate_series(1, n) i),
    'fichas', public.fichas_of(uid));
end $$;

-- Saltar a la casilla k (tiene que ser la siguiente). Segura: sigue. Si no: se pierden las fichas metidas y no hay cacao.
create or replace function public.cruza_step(run uuid, k int) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.fichas_runs; got jsonb; res jsonb; ms int := coalesce((public.fichas_cfg()->>'step_ms')::int, 350);
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  select * into r from public.fichas_runs where id = run and user_id = uid and kind = 'cruza' for update;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  if k is distinct from r.step + 1 then raise exception 'Casilla no válida'; end if;
  if now() - coalesce(r.step_at, r.started_at) < make_interval(secs => ms / 1000.0) then raise exception 'Más despacio'; end if;
  if k > r.crash then
    update public.fichas_runs set step = k, status = 'lost', ended_at = now(), step_at = now() where id = r.id;
    update public.fichas_wallet set cash_streak = 0 where user_id = uid;
    got := public.fichas_rewards(uid);
    return jsonb_build_object('safe', false, 'step', k, 'crash', r.crash, 'n', r.n, 'lost', r.bet, 'fichas', public.fichas_of(uid), 'rewards', got);
  end if;
  if k >= r.n then
    res := public.cruza_pay(r.id, k, 'cashed');
    got := public.fichas_rewards(uid);
    return res || jsonb_build_object('safe', true, 'step', k, 'done', true, 'n', r.n, 'fichas', public.fichas_of(uid), 'cacao', public.cacao_of(uid), 'rewards', got);
  end if;
  update public.fichas_runs set step = k, step_at = now() where id = r.id;
  return jsonb_build_object('safe', true, 'step', k, 'mult', public.cruza_mult(r.p, r.edge, k), 'can', floor(r.bet * public.cruza_mult(r.p, r.edge, k))::int,
    'granos', public.cruza_granos(r.bet, (r.cfg->>'t')::numeric, (r.cfg->>'cap')::numeric, k), 'next', public.cruza_mult(r.p, r.edge, k + 1), 'n', r.n);
end $$;

-- Cobrar en la casilla actual
create or replace function public.cruza_cash(run uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.fichas_runs; got jsonb; best numeric; res jsonb;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  select * into r from public.fichas_runs where id = run and user_id = uid and kind = 'cruza' for update;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  if r.step < 1 then raise exception 'Primero cruza una casilla'; end if;
  select max(mult) into best from public.fichas_runs where user_id = uid and kind = 'cruza' and lvl = r.lvl and status in ('cashed','auto') and step > 0;
  res := public.cruza_pay(r.id, r.step, 'cashed');
  got := public.fichas_rewards(uid);
  -- después de cobrar se muestra dónde estaba el peligro (el resultado real que sorteó el servidor al empezar)
  return res || jsonb_build_object('step', r.step, 'crash', r.crash, 'n', r.n, 'record', best is null or (res->>'mult')::numeric > best,
    'fichas', public.fichas_of(uid), 'cacao', public.cacao_of(uid), 'rewards', got);
end $$;

-- ===== Modo Reto (Vuelo, Atrapa, Memoria, Trivia): HABILIDAD. Sin sorteo: el servidor fija dificultad y meta y valida el puntaje. =====
-- Cumplido: fichas × m + bono de cacao = min(cap, fichas × c), sin pasar del tope diario de cacao por retos. No cumplido: se pierden las fichas, 0 cacao.
create or replace function public.reto_start(g text, tier text, bet int) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); rc jsonb := public.reto_cfg(); t jsonb; gc jsonb; gr uuid; rid uuid; cf jsonb; lv int; mn int; ca int; ct int; nd int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if g not in ('vuelo','atrapa','memoria','trivia') then raise exception 'Juego no válido'; end if;
  t := rc->'tiers'->tier; gc := rc->'games'->g->tier;
  if t is null or gc is null then raise exception 'Nivel no válido'; end if;
  if coalesce((public.fichas_cfg()->>'on')::boolean, true) = false then raise exception 'El Modo Reto está cerrado por ahora'; end if;
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  perform public.fichas_close_stale(uid);
  if exists (select 1 from public.fichas_runs where user_id = uid and status = 'open') then raise exception 'Ya tienes una partida abierta'; end if;
  perform public.fichas_rate(uid);
  select count(*) into nd from public.fichas_runs where user_id = uid and kind = 'reto' and day = public.hn_today();
  if nd >= coalesce((rc->>'day_max')::int, 20) then raise exception 'Ya jugaste todos los retos de hoy: vuelve mañana'; end if;
  mn := greatest(2, coalesce((t->>'min')::int, 2));
  if bet is null or bet < mn or bet > coalesce((t->>'max')::int, 20) then raise exception 'Elige entre % y % fichas', mn, coalesce((t->>'max')::int, 20); end if;
  if public.fichas_of(uid) < bet then raise exception 'No tienes fichas suficientes'; end if;
  ct := coalesce((select sum(cacao) from public.fichas_runs where user_id = uid and kind = 'reto' and day = public.hn_today() and status in ('open','won')), 0);
  ca := greatest(0, least(coalesce((t->>'cap')::int, 5), floor(bet * coalesce((t->>'c')::numeric, 0))::int, coalesce((rc->>'cacao_day')::int, 40) - ct));
  lv := coalesce((gc->>'lv')::int, 0);
  cf := gc || jsonb_build_object('g', g, 'tier', tier, 'm', (t->>'m')::numeric, 'bet', bet, 'cacao', ca);
  if g = 'atrapa' then cf := cf || jsonb_build_object('goal', 18 + lv * 7, 'dur', 40); end if;
  if g = 'memoria' then cf := cf || jsonb_build_object('pairs', (array[4,6,8,10,12,12,12,12])[greatest(1, least(8, lv))],
      'secs', (array[45,60,80,100,120,105,95,85])[greatest(1, least(8, lv))], 'moves', (array[12,16,20,24,28,26,25,24])[greatest(1, least(8, lv))]); end if;
  if g = 'trivia' then cf := cf || jsonb_build_object('qn', 5); end if;
  insert into public.game_runs (user_id, game, prize, lvl) values (uid, g, false, lv) returning id into gr;
  insert into public.fichas_runs (user_id, kind, lvl, game, game_run, bet, mult, cfg, cacao) values (uid, 'reto', tier, g, gr, bet, (t->>'m')::numeric, cf, ca) returning id into rid;
  insert into public.fichas_log (user_id, amount, kind, ref) values (uid, -bet, 'reto_bet', rid::text);
  return jsonb_build_object('run', gr, 'reto', rid, 'cfg', cf, 'prize', ceil(bet * (t->>'m')::numeric)::int, 'cacao', ca, 'fichas', public.fichas_of(uid));
end $$;

create or replace function public.reto_trivia_q(run uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.fichas_runs; d int[]; ids int[]; res jsonb; qn int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  select * into r from public.fichas_runs where game_run = run and user_id = uid and kind = 'reto' and game = 'trivia' for update;
  if r.id is null or r.status <> 'open' then raise exception 'Reto no válido'; end if;
  if r.data ? 'qs' then raise exception 'Las preguntas ya se entregaron'; end if;
  qn := coalesce((r.cfg->>'qn')::int, 5);
  d := public.trivia_diff(coalesce((r.cfg->>'lv')::int, 1));
  select array_agg(id) into ids from (select t.id from public.game_trivia t
     order by (t.diff = any(d)) desc, exists (select 1 from public.game_trivia_seen s where s.user_id = uid and s.qid = t.id), random() limit qn) x;
  insert into public.game_trivia_seen (user_id, qid) select uid, unnest(ids) on conflict do nothing;
  update public.fichas_runs set data = data || jsonb_build_object('qs', to_jsonb(ids), 'ans', '{}'::jsonb) where id = r.id;
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'cat', t.cat, 'diff', t.diff, 'q_es', t.q_es, 'q_en', t.q_en,
      'o_es', (select jsonb_agg(t.o_es->x.p order by x.o) from unnest(sh.perm) with ordinality x(p, o)),
      'o_en', (select jsonb_agg(t.o_en->x.p order by x.o) from unnest(sh.perm) with ordinality x(p, o))) order by array_position(ids, t.id)), '[]'::jsonb) into res
    from public.game_trivia t, lateral (select array_agg(i order by random()) perm from generate_series(0, jsonb_array_length(t.o_es) - 1) i) sh
   where t.id = any(ids);
  return jsonb_build_object('qs', res);
end $$;

create or replace function public.reto_answer(run uuid, q int, a text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.fichas_runs; t public.game_trivia; ok boolean; ans jsonb;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  select * into r from public.fichas_runs where game_run = run and user_id = uid and kind = 'reto' and game = 'trivia' for update;
  if r.id is null or r.status <> 'open' then raise exception 'Reto no válido'; end if;
  if not coalesce(r.data->'qs' @> to_jsonb(q), false) then raise exception 'Esa pregunta no es de este reto'; end if;
  ans := coalesce(r.data->'ans', '{}'::jsonb);
  if ans ? q::text then raise exception 'Ya respondiste esa pregunta'; end if;
  if r.step_at is not null and now() - r.step_at < interval '700 milliseconds' then raise exception 'Más despacio'; end if;
  select * into t from public.game_trivia where id = q;
  ok := coalesce(a, '') <> '' and coalesce(a, '') in (t.o_es->>0, t.o_en->>0);
  update public.fichas_runs set data = jsonb_set(data, '{ans}', ans || jsonb_build_object(q::text, ok)), step = step + case when ok then 1 else 0 end, step_at = now() where id = r.id;
  return jsonb_build_object('ok', ok, 'right_es', t.o_es->>0, 'right_en', t.o_en->>0, 'exp_es', t.exp_es, 'exp_en', t.exp_en, 'src', t.src,
    'good', r.step + case when ok then 1 else 0 end, 'answered', (select count(*) from jsonb_object_keys(ans)) + 1);
end $$;

create or replace function public.reto_end(run uuid, score int, lvl int default 0) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.fichas_runs; g public.game_runs; c jsonb; cf jsonb; dur float; maxs float; sc int := coalesce(reto_end.score, -1);
  win boolean := false; bad boolean := false; pay int := 0; ca int := 0; why text := null; got jsonb; good int; na int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  select * into r from public.fichas_runs where game_run = run and user_id = uid and kind = 'reto' for update;
  if r.id is null then raise exception 'Reto no válido'; end if;
  if r.status <> 'open' then raise exception 'Este reto ya terminó'; end if;
  select * into g from public.game_runs where id = run for update;
  cf := r.cfg; c := coalesce(public.game_cfg()->r.game, '{}'::jsonb);
  dur := extract(epoch from now() - g.started_at);
  maxs := coalesce((c->>'pps')::float, 5) * dur + 3;
  if r.game = 'trivia' then
    good := r.step; na := (select count(*) from jsonb_object_keys(coalesce(r.data->'ans', '{}'::jsonb)));
    win := na >= coalesce((cf->>'qn')::int, 5) and good >= (cf->>'need')::int;
    sc := good * 15;
  elsif sc < 0 or sc > maxs or dur > coalesce((c->>'max_s')::float, 600) + 30 then bad := true; why := 'puntaje imposible';
  elsif r.game = 'vuelo' then
    win := sc >= (cf->>'goal')::int;
  elsif r.game = 'atrapa' then
    if sc >= (cf->>'goal')::int and dur < (cf->>'dur')::float - 2 then bad := true; why := 'muy rápido';
    else win := sc >= (cf->>'goal')::int and coalesce(reto_end.lvl, 0) >= (cf->>'lv')::int; end if;  -- el juego manda el nivel solo si terminó con vidas
  elsif r.game = 'memoria' then
    if coalesce(reto_end.lvl, 0) >= (cf->>'lv')::int then
      if sc < (cf->>'pairs')::int * 8 or sc > (cf->>'pairs')::int * 8 + 30 + (cf->>'moves')::int
         or dur < (cf->>'pairs')::int * 1.2 or dur > (cf->>'secs')::float + 6 then bad := true; why := 'memoria no válida';
      else win := true; end if;
    end if;
  end if;
  if win then
    pay := ceil(r.bet * r.mult)::int;
    insert into public.fichas_log (user_id, amount, kind, ref) values (uid, pay, 'reto_win', r.id::text);
    ca := r.cacao;
    if ca > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (uid, ca, 'reto', r.game || ' ' || r.lvl); end if;
  end if;
  update public.fichas_runs set status = case when bad then 'rejected' when win then 'won' else 'lost' end, payout = pay, cacao = ca, ended_at = now(),
    data = data || jsonb_build_object('score', sc, 'dur', round(dur::numeric, 1), 'why', why) where id = r.id;
  update public.game_runs set status = case when bad then 'rejected' else 'ok' end, ended_at = now(), score = greatest(0, least(sc, 100000)), coins = 0 where id = run;
  got := public.fichas_rewards(uid);
  return jsonb_build_object('ok', not bad, 'win', win, 'payout', pay, 'cacao_won', ca, 'bet', r.bet, 'mult', r.mult, 'tier', r.lvl, 'game', r.game, 'score', sc,
    'goal', cf->'goal', 'need', cf->'need', 'error', why, 'fichas', public.fichas_of(uid), 'cacao', public.cacao_of(uid), 'rewards', got);
end $$;

-- ===== Tienda de premios de la app (con fichas) =====
create or replace function public.fichas_buy(item text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); it public.fichas_items;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  select * into it from public.fichas_items where id = item and active;
  if it.id is null then raise exception 'Premio no válido'; end if;
  if exists (select 1 from public.fichas_inv where user_id = uid and item_id = it.id)
     or (it.pet_item is not null and exists (select 1 from public.pet_inv where user_id = uid and item_id = it.pet_item and qty > 0)) then raise exception 'Ya lo tienes'; end if;
  if public.fichas_of(uid) < it.cost then raise exception 'No tienes fichas suficientes'; end if;
  insert into public.fichas_log (user_id, amount, kind, ref) values (uid, -it.cost, 'buy', it.id);
  insert into public.fichas_inv (user_id, item_id) values (uid, it.id);
  if it.kind = 'pet' then
    perform public.pet_row(uid);
    insert into public.pet_inv (user_id, item_id, qty) values (uid, it.pet_item, 1) on conflict (user_id, item_id) do update set qty = greatest(1, public.pet_inv.qty);
  end if;
  return jsonb_build_object('ok', true, 'item', it.id, 'fichas', public.fichas_of(uid), 'inv', (select jsonb_agg(item_id) from public.fichas_inv where user_id = uid));
end $$;

create or replace function public.fichas_equip(kind text, item text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if kind not in ('title','frame') then raise exception 'No válido'; end if;
  if item is not null and not exists (select 1 from public.fichas_inv v join public.fichas_items i on i.id = v.item_id where v.user_id = uid and v.item_id = item and i.kind = fichas_equip.kind) then
    raise exception 'Todavía no lo tienes'; end if;
  perform public.fichas_wallet_row(uid);
  if kind = 'title' then update public.fichas_wallet set title = item where user_id = uid; else update public.fichas_wallet set frame = item where user_id = uid; end if;
  return public.fichas_badge(uid);
end $$;

-- ===== Premios reales: canje de cacao con autorización de un adulto =====
-- El adulto vuelve a escribir la contraseña (inicio de sesión nuevo); aquí se comprueba que fue hace menos de 5 minutos.
create or replace function public.cacao_redeem(rid text, adult text, phone text, addr text, accept boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); rw public.cacao_rewards; n int; tk int; oid bigint; endt timestamptz;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if coalesce((select value from public.settings where key = 'cacao_real_on'), 'true') <> 'true' then raise exception 'Los canjes están cerrados por ahora'; end if;
  if accept is not true then raise exception 'Un adulto debe autorizar el canje'; end if;
  if coalesce((select last_sign_in_at from auth.users where id = uid), '-infinity') < now() - interval '5 minutes' then raise exception 'Un adulto debe volver a escribir la contraseña'; end if;
  if coalesce(trim(adult), '') !~ '\S{2,}' or coalesce(trim(phone), '') !~ '^[+0-9 ()-]{7,20}$' then raise exception 'Escribe el nombre y el teléfono del adulto responsable'; end if;
  perform pg_advisory_xact_lock(hashtext('cacao' || uid::text));
  select * into rw from public.cacao_rewards where id = rid and active for update;
  if rw.id is null then raise exception 'Premio no válido'; end if;
  if rw.stock is not null and rw.stock <= 0 then raise exception 'Premio agotado'; end if;
  select count(*) into n from public.cacao_orders where user_id = uid and reward_id = rid and status <> 'cancelado';
  if n >= rw.per_user then raise exception 'Ya canjeaste este premio el máximo de veces'; end if;
  if rw.kind = 'fisico' and coalesce(trim(addr), '') !~ '\S{5,}' then raise exception 'Escribe la dirección de entrega'; end if;
  if rw.kind = 'boleto' then
    begin endt := (select value from public.settings where key = 'giveaway_end')::timestamptz; exception when others then endt := '2027-01-30T05:59:59Z'; end;
    if now() > endt then raise exception 'El Giveaway ya cerró: no se pueden canjear boletos'; end if;
    select tickets into tk from public.pet_xp where user_id = uid;
    if coalesce(tk, 0) >= 20 then raise exception 'Ya tienes el máximo de 20 boletos'; end if;
  end if;
  if public.cacao_of(uid) < rw.cost then raise exception 'No tienes cacao suficiente'; end if;
  if rw.stock is not null then update public.cacao_rewards set stock = stock - 1 where id = rw.id; end if;
  insert into public.cacao_orders (user_id, reward_id, cost, status, adult_name, adult_phone, address, user_seen)
    values (uid, rw.id, rw.cost, case when rw.kind = 'boleto' then 'entregado' else 'pendiente' end, left(trim(adult), 80), left(trim(phone), 30), left(nullif(trim(addr), ''), 300), true)
    returning id into oid;
  insert into public.cacao_log (user_id, amount, kind, ref) values (uid, -rw.cost, 'redeem', 'pedido ' || oid);
  if rw.kind = 'boleto' then
    insert into public.pet_xp (user_id) values (uid) on conflict do nothing;
    update public.pet_xp set tickets = tickets + 1 where user_id = uid;
    insert into public.ticket_log (user_id, amount, reason) values (uid, 1, 'Canje de cacao');
  end if;
  return jsonb_build_object('ok', true, 'order', oid, 'status', case when rw.kind = 'boleto' then 'entregado' else 'pendiente' end, 'cacao', public.cacao_of(uid));
end $$;

-- ===== Rankings de la semana: mejor multiplicador cobrado (por nivel) y más cacao ganado jugando =====
create or replace function public.fichas_board(what text default 'mult', lvl text default 'medio', n int default 30) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); since timestamptz := public.game_week_from(); lim int := greatest(1, least(coalesce(n, 30), 50)); top jsonb; me jsonb;
begin
  if what = 'mult' then
    with b as (select user_id, max(mult) v, min(ended_at) at from public.fichas_runs where kind = 'cruza' and fichas_runs.lvl = fichas_board.lvl and status in ('cashed','auto') and step > 0 and ended_at >= since group by user_id),
         rk as (select user_id, v, row_number() over (order by v desc, at, user_id) pos from b)
    select coalesce(jsonb_agg(public.fichas_badge(user_id) || jsonb_build_object('pos', pos, 'v', v, 'me', user_id = uid) order by pos) filter (where pos <= lim), '[]'::jsonb),
           (select jsonb_build_object('pos', pos, 'v', v) from rk where user_id = uid) into top, me from rk;
  else
    with b as (select user_id, sum(amount) v from public.cacao_log where kind in ('cruza','reto') and created_at >= since group by user_id),
         rk as (select user_id, v, row_number() over (order by v desc, user_id) pos from b)
    select coalesce(jsonb_agg(public.fichas_badge(user_id) || jsonb_build_object('pos', pos, 'v', v, 'me', user_id = uid) order by pos) filter (where pos <= lim), '[]'::jsonb),
           (select jsonb_build_object('pos', pos, 'v', v) from rk where user_id = uid) into top, me from rk;
  end if;
  return jsonb_build_object('what', what, 'lvl', lvl, 'top', top, 'me', me);
end $$;

-- ===== Fuentes automáticas de fichas y cacao (disparadores con tope diario) =====
-- Seguir cada red una vez con captura (fichas), compartir el récord en historias (fichas). No se premian comentarios ni "me gusta".
alter table public.missions add column if not exists fichas int not null default 0 check (fichas between 0 and 1000);
alter table public.missions add column if not exists cacao int not null default 0 check (cacao between 0 and 1000);
update public.missions set cacao = 0 where id like 'sg\_%' and cacao = 15;
update public.missions set fichas = 15 where id in ('sg_instagram','sg_tiktok','sg_facebook','sg_youtube') and fichas = 0;
insert into public.missions (id, kind, period, title, title_en, descr, descr_en, icon, target, points, always, sort, tickets, net, fichas) values
 ('sg_cruza','social','weekly','Comparte tu récord de ¡Cruzá, Colmillín!','Share your Colmillín Crossing record','Comparte en tus historias una captura de tu mejor cobro y sube la captura.','Share a screenshot of your best cash-out in your stories and upload it.','🦜',1,0,true,29,0,null,10)
on conflict (id) do nothing;
update public.missions set fichas = 10, cacao = 0 where id = 'sg_cruza';

create or replace function public.hs_on_mission() returns trigger language plpgsql security definer set search_path = '' as $$
declare m public.missions; f jsonb := public.fichas_cfg(); c jsonb := public.cacao_cfg();
begin
  if new.status in ('done','approved') and (tg_op = 'INSERT' or old.status not in ('done','approved')) then
    select * into m from public.missions where id = new.mission_id;
    if coalesce(m.fichas, 0) > 0 then perform public.hs_bonus(new.user_id, 'f', 'social', least(m.fichas, 1000), null, 'claim ' || new.id); end if;
    if coalesce(m.cacao, 0) > 0 then perform public.hs_bonus(new.user_id, 'c', 'mission', least(m.cacao, 1000), null, 'claim ' || new.id); end if;
    perform public.hs_bonus(new.user_id, 'f', 'mission', coalesce((f->>'mission')::int, 2), coalesce((f->>'mission_max')::int, 6), new.mission_id);
    perform public.hs_bonus(new.user_id, 'c', 'mission', coalesce((c->>'mission')::int, 2), coalesce((c->>'mission_max')::int, 6), new.mission_id);
  end if;
  return new;
exception when others then raise warning 'hs_on_mission: %', sqlerrm; return new;
end $$;
drop trigger if exists hs_on_mission on public.mission_claims;
create trigger hs_on_mission after insert or update of status on public.mission_claims for each row execute function public.hs_on_mission();

create or replace function public.hs_on_watch() returns trigger language plpgsql security definer set search_path = '' as $$
declare f jsonb := public.fichas_cfg(); c jsonb := public.cacao_cfg();
begin
  if new.completed_at is not null and (tg_op = 'INSERT' or old.completed_at is null) then
    perform public.hs_bonus(new.user_id, 'f', 'episode', coalesce((f->>'episode')::int, 3), coalesce((f->>'episode_max')::int, 3), new.episode_id);
    perform public.hs_bonus(new.user_id, 'c', 'episode', coalesce((c->>'episode')::int, 5), coalesce((c->>'episode_max')::int, 3), new.episode_id);
  end if;
  return new;
exception when others then raise warning 'hs_on_watch: %', sqlerrm; return new;
end $$;
drop trigger if exists hs_on_watch on public.watch;
create trigger hs_on_watch after insert or update of completed_at on public.watch for each row execute function public.hs_on_watch();

create or replace function public.hs_on_care() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  perform public.hs_bonus(new.user_id, 'f', 'care', coalesce((public.fichas_cfg()->>'care')::int, 2), 1, null);
  return new;
exception when others then raise warning 'hs_on_care: %', sqlerrm; return new;
end $$;
drop trigger if exists hs_on_care on public.pet_care;
create trigger hs_on_care after insert on public.pet_care for each row execute function public.hs_on_care();

create or replace function public.hs_on_level() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.level > coalesce(old.level, 1) then
    insert into public.cacao_log (user_id, amount, kind, ref) values (new.user_id, least(5, new.level - coalesce(old.level, 1)) * coalesce((public.cacao_cfg()->>'pet_level')::int, 15), 'pet_level', 'nivel ' || new.level);
  end if;
  return new;
exception when others then raise warning 'hs_on_level: %', sqlerrm; return new;
end $$;
drop trigger if exists hs_on_level on public.pet_xp;
create trigger hs_on_level after update of level on public.pet_xp for each row execute function public.hs_on_level();

-- Logros de habilidad en el modo normal (sin fichas): superar tu récord, subir de nivel/zona, primera medalla de oro
create or replace function public.hs_on_stats() returns trigger language plpgsql security definer set search_path = '' as $$
declare c jsonb := public.cacao_cfg(); i int;
begin
  if new.best > old.best and old.plays > 0 then
    perform public.hs_bonus(new.user_id, 'c', 'record', coalesce((c->>'record')::int, 3), coalesce((c->>'record_max')::int, 4), new.game);
  end if;
  if new.lvl > old.lvl then
    for i in 1..least(3, new.lvl - old.lvl) loop
      perform public.hs_bonus(new.user_id, 'c', 'game_level', coalesce((c->>'game_level')::int, 2), coalesce((c->>'game_level_max')::int, 5), new.game || ' ' || (old.lvl + i));
    end loop;
  end if;
  if new.medal = 3 and old.medal < 3 then
    insert into public.cacao_log (user_id, amount, kind, ref) values (new.user_id, coalesce((c->>'gold')::int, 10), 'medal', new.game);
  end if;
  return new;
exception when others then raise warning 'hs_on_stats: %', sqlerrm; return new;
end $$;
drop trigger if exists hs_on_stats on public.game_stats;
create trigger hs_on_stats after update on public.game_stats for each row execute function public.hs_on_stats();
revoke all on function public.hs_on_mission(), public.hs_on_watch(), public.hs_on_care(), public.hs_on_level(), public.hs_on_stats() from anon, authenticated, public;

-- missions_today: también dice cuántas fichas y cuánto cacao da cada misión
do $$
declare d text;
begin
  select pg_get_functiondef('public.missions_today()'::regprocedure) into d;
  if d !~ '''fichas''' then
    d := regexp_replace(d, '''cacao'', m\.cacao,\s*', '');
    d := replace(d, '''points'', m.points,', '''points'', m.points, ''fichas'', m.fichas, ''cacao'', m.cacao,');
    if d ~ '''fichas''' then execute d; else raise warning 'missions_today: no se pudo agregar fichas'; end if;
  end if;
end $$;

-- ===== Panel =====
create or replace function public.fichas_admin() returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('fichas_cfg', public.fichas_cfg(), 'reto', public.reto_cfg(), 'cacao_cfg', public.cacao_cfg(),
    'real_on', (select value from public.settings where key = 'cacao_real_on'), 'giveaway_end', (select value from public.settings where key = 'giveaway_end'),
    'today', (select jsonb_build_object('plays', count(*), 'players', count(distinct user_id), 'bet', coalesce(sum(bet), 0), 'paid', coalesce(sum(payout), 0), 'cacao', coalesce(sum(cacao), 0))
              from public.fichas_runs where day = public.hn_today() and status <> 'open'),
    'by_kind', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (select kind, lvl, game, count(*) plays, sum(bet) bet, sum(payout) paid,
              round(sum(payout)::numeric / nullif(sum(bet), 0) * 100, 1) rtp, count(*) filter (where status in ('won','cashed','auto')) won, count(*) filter (where status = 'rejected') rejected,
              sum(cacao) cacao
              from public.fichas_runs where status <> 'open' and started_at > now() - interval '30 days' group by kind, lvl, game order by kind, lvl, game) x),
    'weeks', (select coalesce(jsonb_agg(x order by x.week desc), '[]'::jsonb) from (select date_trunc('week', created_at at time zone 'America/Tegucigalpa')::date week,
              coalesce(sum(amount) filter (where amount > 0 and kind not in ('refund','admin')), 0) emitted, coalesce(-sum(amount) filter (where kind = 'redeem'), 0) redeemed,
              coalesce(sum(amount) filter (where kind = 'refund'), 0) refunded, count(distinct user_id) users,
              (select coalesce(jsonb_object_agg(k, s), '{}'::jsonb) from (select l2.kind k, sum(l2.amount) s from public.cacao_log l2
                 where date_trunc('week', l2.created_at at time zone 'America/Tegucigalpa') = date_trunc('week', min(l.created_at) at time zone 'America/Tegucigalpa') and l2.amount > 0 group by l2.kind) z) by_src
              from public.cacao_log l where created_at > now() - interval '12 weeks' group by 1) x),
    'week_cost', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (select date_trunc('week', o.created_at at time zone 'America/Tegucigalpa')::date week, o.reward_id, count(*) n, sum(r.cost_lps) lps
              from public.cacao_orders o join public.cacao_rewards r on r.id = o.reward_id where o.status <> 'cancelado' and o.created_at > now() - interval '12 weeks' group by 1, 2 order by 1 desc, 2) x),
    'top', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (select p.id user_id, p.name, public.game_nick_of(p.id) nick, public.fichas_of(p.id) fichas, public.cacao_of(p.id) cacao
              from public.profiles p where exists (select 1 from public.fichas_wallet w where w.user_id = p.id) order by public.cacao_of(p.id) desc, public.fichas_of(p.id) desc limit 40) x),
    'rewards', (select coalesce(jsonb_agg(to_jsonb(r) order by r.sort), '[]'::jsonb) from public.cacao_rewards r),
    'runs', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (select r.started_at, public.game_nick_of(r.user_id) nick, r.kind, r.lvl, r.game, r.bet, r.step,
              case when r.status = 'open' then null else r.crash end crash, r.mult, r.status, r.payout, r.cacao, r.granos, r.data->>'why' why from public.fichas_runs r order by r.started_at desc limit 80) x));
end $$;

create or replace function public.cacao_admin_orders(st text default 'abiertos') returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return coalesce((select jsonb_agg(x order by x->>'at' desc) from (select jsonb_build_object('id', o.id, 'at', o.created_at, 'status', o.status, 'reward', r.name, 'kind', r.kind, 'cost', o.cost,
      'user', p.name, 'user_id', o.user_id, 'nick', public.game_nick_of(o.user_id), 'adult', o.adult_name, 'phone', o.adult_phone, 'address', o.address, 'note', o.note, 'updated', o.updated_at) x
    from public.cacao_orders o join public.cacao_rewards r on r.id = o.reward_id join public.profiles p on p.id = o.user_id
    where st = 'todos' or (st = 'abiertos' and o.status in ('pendiente','preparando','enviado')) or o.status = st order by o.created_at desc limit 300) q), '[]'::jsonb);
end $$;

create or replace function public.cacao_admin_order_set(oid bigint, st text, why text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare o public.cacao_orders; rw public.cacao_rewards;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if st not in ('pendiente','preparando','enviado','entregado','cancelado') then raise exception 'Estado no válido'; end if;
  select * into o from public.cacao_orders where id = oid for update;
  if o.id is null then raise exception 'Pedido no encontrado'; end if;
  if o.status = 'cancelado' then raise exception 'El pedido ya está cancelado'; end if;
  select * into rw from public.cacao_rewards where id = o.reward_id for update;
  update public.cacao_orders set status = st, note = coalesce(left(nullif(trim(why), ''), 200), note), updated_at = now(), user_seen = false where id = oid;
  if st = 'cancelado' then
    insert into public.cacao_log (user_id, amount, kind, ref) values (o.user_id, o.cost, 'refund', 'pedido ' || o.id);
    if rw.stock is not null then update public.cacao_rewards set stock = stock + 1 where id = rw.id; end if;
    if rw.kind = 'boleto' then
      update public.pet_xp set tickets = greatest(0, tickets - 1) where user_id = o.user_id;
      insert into public.ticket_log (user_id, amount, reason) values (o.user_id, -1, 'Canje de cacao cancelado');
    end if;
  end if;
  return jsonb_build_object('id', oid, 'status', st);
end $$;

create or replace function public.cacao_admin_reward_save(p jsonb) returns text language plpgsql security definer set search_path = '' as $$
declare rid text := lower(nullif(trim(p->>'id'), ''));
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if rid is null or rid !~ '^[a-z0-9_]{2,30}$' then raise exception 'Código no válido'; end if;
  if coalesce(trim(p->>'name'), '') = '' then raise exception 'Falta el nombre'; end if;
  insert into public.cacao_rewards (id, kind, name, name_en, descr, descr_en, img, cost, stock, per_user, cost_lps, active, sort)
  values (rid, coalesce(nullif(p->>'kind', ''), 'fisico'), left(trim(p->>'name'), 60), left(nullif(trim(p->>'name_en'), ''), 60), left(nullif(trim(p->>'descr'), ''), 200),
    left(nullif(trim(p->>'descr_en'), ''), 200), left(nullif(trim(p->>'img'), ''), 120), greatest(1, least(1000000, coalesce(nullif(p->>'cost', '')::int, 1000))),
    case when nullif(p->>'stock', '') is null then null else greatest(0, (p->>'stock')::int) end, greatest(1, least(100, coalesce(nullif(p->>'per_user', '')::int, 1))),
    greatest(0, coalesce(nullif(p->>'cost_lps', '')::numeric, 0)), coalesce((p->>'active')::boolean, true), coalesce(nullif(p->>'sort', '')::int, 100))
  on conflict (id) do update set kind = excluded.kind, name = excluded.name, name_en = excluded.name_en, descr = excluded.descr, descr_en = excluded.descr_en, img = excluded.img,
    cost = excluded.cost, stock = excluded.stock, per_user = excluded.per_user, cost_lps = excluded.cost_lps, active = excluded.active, sort = excluded.sort;
  return rid;
end $$;

create or replace function public.fichas_admin_save(fcfg jsonb, reto jsonb, ccfg jsonb, real_on boolean default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare k text;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if fcfg is not null then
    if coalesce((fcfg->>'edge')::numeric, -1) not between 0 and 0.2 then raise exception 'Ventaja entre 0 y 0.2'; end if;
    for k in select jsonb_object_keys(fcfg->'lv') loop
      if coalesce((fcfg->'lv'->k->>'p')::numeric, 0) not between 0.2 and 0.98 or coalesce((fcfg->'lv'->k->>'n')::int, 0) not between 2 and 30
         or coalesce((fcfg->'lv'->k->>'min')::int, 0) not between 2 and 1000 or coalesce((fcfg->'lv'->k->>'t')::numeric, -1) not between 0 and 5
         or coalesce((fcfg->'lv'->k->>'cap')::numeric, -1) not between 0 and 20 then raise exception 'Nivel % no válido', k; end if;
    end loop;
    if coalesce((fcfg->>'ex_rate')::int, 0) < 1 or coalesce((fcfg->>'ex_max')::int, -1) not between 0 and 1000 then raise exception 'Cambio de monedas no válido'; end if;
    insert into public.settings (key, value) values ('fichas_cfg', fcfg::text) on conflict (key) do update set value = excluded.value;
  end if;
  if reto is not null then
    for k in select jsonb_object_keys(reto->'tiers') loop
      if coalesce((reto->'tiers'->k->>'m')::numeric, 0) not between 1.1 and 20 or coalesce((reto->'tiers'->k->>'min')::int, 0) < 2
         or coalesce((reto->'tiers'->k->>'c')::numeric, -1) not between 0 and 10 or coalesce((reto->'tiers'->k->>'cap')::int, -1) not between 0 and 100 then raise exception 'Reto % no válido', k; end if;
    end loop;
    if coalesce((reto->>'cacao_day')::int, -1) not between 0 and 500 then raise exception 'Tope diario de cacao por retos no válido'; end if;
    insert into public.settings (key, value) values ('reto_cfg', reto::text) on conflict (key) do update set value = excluded.value;
  end if;
  if ccfg is not null then insert into public.settings (key, value) values ('cacao_cfg', ccfg::text) on conflict (key) do update set value = excluded.value; end if;
  if real_on is not null then insert into public.settings (key, value) values ('cacao_real_on', real_on::text) on conflict (key) do update set value = excluded.value; end if;
  return public.fichas_admin();
end $$;

create or replace function public.fichas_admin_give(uid uuid, cur text, amt int, why text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if amt is null or amt = 0 or abs(amt) > 10000 or cur not in ('fichas','cacao') then raise exception 'Cantidad no válida'; end if;
  if cur = 'fichas' then insert into public.fichas_log (user_id, amount, kind, ref) values (uid, amt, 'admin', left(coalesce(why, 'panel'), 80));
  else insert into public.cacao_log (user_id, amount, kind, ref) values (uid, amt, 'admin', left(coalesce(why, 'panel'), 80)); end if;
  return jsonb_build_object('fichas', public.fichas_of(uid), 'cacao', public.cacao_of(uid));
end $$;

-- ===== Permisos =====
revoke all on function public.fichas_state(), public.fichas_seen(text), public.fichas_daily(), public.fichas_exchange(int), public.cruza_start(text, int), public.cruza_step(uuid, int),
  public.cruza_cash(uuid), public.reto_start(text, text, int), public.reto_trivia_q(uuid), public.reto_answer(uuid, int, text), public.reto_end(uuid, int, int),
  public.fichas_buy(text), public.fichas_equip(text, text), public.cacao_redeem(text, text, text, text, boolean), public.fichas_board(text, text, int), public.cruza_levels(),
  public.fichas_admin(), public.cacao_admin_orders(text), public.cacao_admin_order_set(bigint, text, text), public.cacao_admin_reward_save(jsonb),
  public.fichas_admin_save(jsonb, jsonb, jsonb, boolean), public.fichas_admin_give(uuid, text, int, text) from public, anon;
grant execute on function public.fichas_state(), public.fichas_board(text, text, int), public.cruza_levels() to anon, authenticated;
grant execute on function public.fichas_seen(text), public.fichas_daily(), public.fichas_exchange(int), public.cruza_start(text, int), public.cruza_step(uuid, int), public.cruza_cash(uuid),
  public.reto_start(text, text, int), public.reto_trivia_q(uuid), public.reto_answer(uuid, int, text), public.reto_end(uuid, int, int),
  public.fichas_buy(text), public.fichas_equip(text, text), public.cacao_redeem(text, text, text, text, boolean),
  public.fichas_admin(), public.cacao_admin_orders(text), public.cacao_admin_order_set(bigint, text, text), public.cacao_admin_reward_save(jsonb),
  public.fichas_admin_save(jsonb, jsonb, jsonb, boolean), public.fichas_admin_give(uuid, text, int, text) to authenticated;
revoke all on function public.cruza_mult(numeric, numeric, int), public.cruza_granos(int, numeric, numeric, int) from public;
grant execute on function public.cruza_mult(numeric, numeric, int), public.cruza_granos(int, numeric, numeric, int) to authenticated, anon;
