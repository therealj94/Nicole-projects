-- Honduras Secreta · "Mi Colmillín": sala de minijuegos (Vuelo, Atrapa la baleada, Memoria catracha, Trivia y Ruleta diaria).
-- Se puede correr más de una vez. Monedas, XP y boletos los decide el servidor (game_*), nunca el teléfono.
-- Anti-trampa: cada partida empieza con una ficha del servidor (hora de inicio); al terminar se valida duración mínima,
-- duración máxima y puntaje máximo posible por segundo. Las monedas tienen tope diario y los boletos tope semanal.

-- ===== Ajustes editables desde el panel =====
insert into public.settings (key, value) values
  ('games_on', 'true'),              -- sala de juegos encendida
  ('games_daily_coins', '20'),       -- tope diario de monedas ganadas jugando (sin contar ruleta ni desafío)
  ('games_daily_plays', '5'),        -- partidas con monedas al día (después se sigue jugando sin premio, sin límite)
  ('games_challenge_bonus', '5'),    -- bono por cumplir el desafío del día (una vez al día)
  ('games_tickets_week', '2'),       -- boletos de sorteo por semana como máximo desde los juegos
  ('games_week_reset', ''),          -- fecha y hora del último reinicio manual del ranking
  ('games_spin', '{"1":38,"2":28,"3":18,"5":10,"10":5,"ticket":1}'), -- ruleta diaria: premio → probabilidad (%)
  ('games_vuelo', '{"min_s":4,"max_s":600,"pps":3,"div":4,"max":6,"medals":[10,25,50],"ch":15}'),   -- pps: puntaje máximo por segundo
  ('games_atrapa', '{"min_s":5,"max_s":120,"pps":7,"div":12,"max":6,"medals":[30,70,120],"ch":50}'), -- div: puntaje por moneda
  ('games_memoria', '{"min_s":8,"max_s":300,"pps":16,"div":25,"max":5,"medals":[90,105,115],"ch":95}'), -- max: monedas por partida
  ('games_trivia', '{"min_s":8,"max_s":300,"pps":12,"div":20,"max":6,"medals":[50,80,105],"ch":70}')   -- ch: meta del desafío
on conflict (key) do nothing;

-- XP: las monedas de juegos también dan experiencia (2 XP por moneda; editable en xp_rates)
update public.settings set value = (coalesce(nullif(value,'')::jsonb, '{}'::jsonb) || '{"game":2}'::jsonb)::text
 where key = 'xp_rates' and not (coalesce(nullif(value,'')::jsonb, '{}'::jsonb) ? 'game');

-- Libro de puntos: nuevo tipo 'game' (se agrega a los tipos que ya existan, sin quitar ninguno)
do $$
declare d text; kinds text[];
begin
  select pg_get_constraintdef(oid) into d from pg_constraint where conname = 'points_log_kind_check' and conrelid = 'public.points_log'::regclass;
  if d is not null and d !~ '\mgame\M' then
    select array_agg(m[1]) into kinds from regexp_matches(d, '([a-z_]+)', 'g') as m where m[1] not in ('check','kind','any','array','text');
    kinds := array_append(kinds, 'game'::text);
    execute 'alter table public.points_log drop constraint points_log_kind_check';
    execute format('alter table public.points_log add constraint points_log_kind_check check (kind = any (%L::text[]))', kinds);
  end if;
  -- el tope de 60 diarios es solo para videos: las monedas de juegos no lo gastan
  select pg_get_functiondef('public.points_today(uuid)'::regprocedure) into d;
  if d not like '%''game''%' then
    d := regexp_replace(d, 'kind not in \(', 'kind not in (''game'',');
    execute d;
  end if;
end $$;

-- ===== Tablas =====
create table if not exists public.game_runs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  game text not null check (game in ('vuelo','atrapa','memoria','trivia')),
  started_at timestamptz not null default now(),
  ended_at timestamptz,
  score int check (score between 0 and 100000),
  coins int not null default 0,
  prize boolean not null default true,        -- al empezar quedaban partidas con premio (cuentan las que dieron monedas)
  status text not null default 'open' check (status in ('open','ok','rejected')),
  day date not null default public.hn_today()
);
create index if not exists game_runs_user_idx on public.game_runs (user_id, started_at desc);
create index if not exists game_runs_rank_idx on public.game_runs (game, ended_at desc) where status = 'ok';
create table if not exists public.game_stats (
  user_id uuid not null references public.profiles(id) on delete cascade,
  game text not null,
  best int not null default 0, plays int not null default 0,
  medal int not null default 0,                -- 0 nada, 1 bronce, 2 plata, 3 oro
  primary key (user_id, game)
);
create table if not exists public.game_profile (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  nick text check (nick ~ '^[A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9 _.-]{3,16}$'),
  spin_day date, challenge_day date,
  created_at timestamptz not null default now()
);
create table if not exists public.game_awards (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  kind text not null check (kind in ('gold','week','spin')),
  game text, week date,
  created_at timestamptz not null default now()
);
create unique index if not exists game_awards_week_uq on public.game_awards (game, week) where kind = 'week';
create unique index if not exists game_awards_gold_uq on public.game_awards (user_id, game) where kind = 'gold';

alter table public.game_runs enable row level security;
alter table public.game_stats enable row level security;
alter table public.game_profile enable row level security;
alter table public.game_awards enable row level security;
drop policy if exists "mis partidas" on public.game_runs;
create policy "mis partidas" on public.game_runs for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mis records" on public.game_stats;
create policy "mis records" on public.game_stats for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mi apodo" on public.game_profile;
create policy "mi apodo" on public.game_profile for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
drop policy if exists "mis medallas" on public.game_awards;
create policy "mis medallas" on public.game_awards for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));
revoke insert, update, delete on public.game_runs, public.game_stats, public.game_profile, public.game_awards from anon, authenticated;
revoke all on public.game_runs, public.game_stats, public.game_profile, public.game_awards from anon;
grant select on public.game_runs, public.game_stats, public.game_profile, public.game_awards to authenticated;

-- ===== Ayudantes =====
-- configuración de los cuatro juegos (cada uno en su propio ajuste)
create or replace function public.game_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('vuelo', public.setting_json('games_vuelo', '{}'), 'atrapa', public.setting_json('games_atrapa', '{}'),
    'memoria', public.setting_json('games_memoria', '{}'), 'trivia', public.setting_json('games_trivia', '{}')) $$;

create or replace function public.game_week() returns date language sql stable set search_path = '' as $$
  select date_trunc('week', now() at time zone 'America/Tegucigalpa')::date $$;
-- inicio del ranking actual: el lunes de esta semana, o el último reinicio manual si fue después
create or replace function public.game_week_from() returns timestamptz language plpgsql stable security definer set search_path = '' as $$
declare r timestamptz; w timestamptz := (public.game_week()::timestamp at time zone 'America/Tegucigalpa');
begin
  begin r := nullif((select value from public.settings where key = 'games_week_reset'), '')::timestamptz; exception when others then r := null; end;
  return greatest(w, coalesce(r, w));
end $$;
create or replace function public.game_nick_of(uid uuid) returns text language sql stable security definer set search_path = '' as $$
  select coalesce((select nick from public.game_profile where user_id = uid), 'Guara ' || (abs(hashtext(uid::text)) % 9000 + 1000)::text) $$;
create or replace function public.game_challenge() returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare g text[] := array['vuelo','atrapa','memoria','trivia']; d date := public.hn_today(); k text; cfg jsonb := public.game_cfg();
begin
  k := g[(extract(doy from d)::int % 4) + 1];
  return jsonb_build_object('game', k, 'target', coalesce((cfg->k->>'ch')::int, 10), 'bonus', public.setting_int('games_challenge_bonus', 5));
end $$;
create or replace function public.game_tickets_week(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.game_awards where user_id = uid and kind in ('gold','week','spin')
    and (created_at at time zone 'America/Tegucigalpa')::date >= public.game_week() $$;
create or replace function public.game_give_ticket(uid uuid, why text) returns boolean language plpgsql security definer set search_path = '' as $$
begin
  insert into public.pet_xp (user_id) values (uid) on conflict do nothing;
  update public.pet_xp set tickets = tickets + 1 where user_id = uid;
  insert into public.ticket_log (user_id, amount, reason) values (uid, 1, left(why, 80));
  return true;
end $$;
revoke all on function public.game_nick_of(uuid), public.game_tickets_week(uuid), public.game_give_ticket(uuid, text) from anon, authenticated, public;

create or replace function public.game_coins_today(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(coins), 0)::int from public.game_runs where user_id = uid and day = public.hn_today() and status = 'ok' $$;
revoke all on function public.game_coins_today(uuid) from anon, authenticated, public;

-- Ranking de la semana (apodos, nunca correos)
create or replace function public.game_rank(g text, n int default 10)
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(x order by x.best desc, x.at), '[]'::jsonb) from (
    select public.game_nick_of(user_id) as nick, max(score) as best, min(ended_at) as at, (user_id = auth.uid()) as me
    from public.game_runs where game = g and status = 'ok' and ended_at >= public.game_week_from()
    group by user_id order by max(score) desc, min(ended_at) limit greatest(1, least(coalesce(n, 10), 50))) x
$$;

-- Estado de la sala para la persona
create or replace function public.game_state()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); d date := public.hn_today(); gp public.game_profile; np int; ch jsonb := public.game_challenge();
begin
  if uid is null then
    return jsonb_build_object('guest', true, 'challenge', ch, 'cfg', public.game_cfg(), 'spin', public.setting_json('games_spin', '{}'),
      'on', coalesce((select value from public.settings where key = 'games_on'), 'true') <> 'false');
  end if;
  select * into gp from public.game_profile where user_id = uid;
  select count(*) into np from public.game_runs where user_id = uid and day = d and status = 'ok' and coins > 0;
  return jsonb_build_object(
    'on', coalesce((select value from public.settings where key = 'games_on'), 'true') <> 'false',
    'nick', public.game_nick_of(uid), 'has_nick', gp.nick is not null,
    'stats', coalesce((select jsonb_object_agg(game, jsonb_build_object('best', best, 'plays', plays, 'medal', medal)) from public.game_stats where user_id = uid), '{}'::jsonb),
    'plays_left', greatest(0, public.setting_int('games_daily_plays', 5) - np), 'plays_max', public.setting_int('games_daily_plays', 5),
    'coins_today', public.game_coins_today(uid), 'coins_cap', public.setting_int('games_daily_coins', 20),
    'tickets_week', public.game_tickets_week(uid), 'tickets_cap', public.setting_int('games_tickets_week', 2),
    'challenge', ch || jsonb_build_object('done', gp.challenge_day is not distinct from d),
    'spin_ready', gp.spin_day is distinct from d, 'spin', public.setting_json('games_spin', '{}'),
    'cfg', public.game_cfg(), 'points', public.points_of(uid));
end $$;

-- Empezar partida: el servidor entrega la ficha con la hora de inicio
create or replace function public.game_start(g text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); d date := public.hn_today(); plays int; last timestamptz; rid uuid; pz boolean;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if g not in ('vuelo','atrapa','memoria','trivia') then raise exception 'Juego no válido'; end if;
  if coalesce((select value from public.settings where key = 'games_on'), 'true') = 'false' then raise exception 'La sala de juegos está cerrada'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  select max(started_at) into last from public.game_runs where user_id = uid;
  if last is not null and now() - last < interval '800 milliseconds' then raise exception 'Más despacio'; end if;
  -- fichas viejas sin terminar ya no sirven
  update public.game_runs set status = 'rejected', ended_at = now() where user_id = uid and status = 'open' and started_at < now() - interval '15 minutes';
  select count(*) into plays from public.game_runs where user_id = uid and day = d and status = 'ok' and coins > 0;
  pz := plays < public.setting_int('games_daily_plays', 5);
  insert into public.game_runs (user_id, game, prize, day) values (uid, g, pz, d) returning id into rid;
  insert into public.game_profile (user_id) values (uid) on conflict do nothing;
  return jsonb_build_object('run', rid, 'started_at', now(), 'prize', pz,
    'plays_left', greatest(0, public.setting_int('games_daily_plays', 5) - plays));
end $$;

-- Terminar partida: valida, guarda el récord y entrega monedas, medallas y boletos
create or replace function public.game_end(run uuid, score int)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.game_runs; cfg jsonb; c jsonb; dur float; maxs float; cn int := 0; left_c int; st public.game_stats;
  med int := 0; newrec boolean := false; tk boolean := false; bonus int := 0; ch jsonb := public.game_challenge(); m jsonb; i int; d date := public.hn_today(); sc int := game_end.score;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  select * into r from public.game_runs where id = run and user_id = uid for update;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  cfg := public.game_cfg(); c := coalesce(cfg->r.game, '{}'::jsonb);
  dur := extract(epoch from now() - r.started_at);
  maxs := coalesce((c->>'pps')::float, 5) * dur + 3;
  if sc is null or sc < 0 or dur > coalesce((c->>'max_s')::float, 600) + 30 or sc > maxs then
    update public.game_runs set status = 'rejected', ended_at = now(), score = greatest(0, least(coalesce(sc, 0), 100000)) where id = r.id;
    -- se guarda el rechazo (no se lanza error para que quede registrado)
    return jsonb_build_object('ok', false, 'error', 'Partida no válida', 'dur', round(dur::numeric, 1));
  end if;
  -- partidas más cortas que la duración mínima cuentan para el récord pero no dan monedas
  if r.prize and dur >= coalesce((c->>'min_s')::float, 5) then
    left_c := greatest(0, public.setting_int('games_daily_coins', 20) - public.game_coins_today(uid));
    cn := least(left_c, coalesce((c->>'max')::int, 5), sc / greatest(1, coalesce((c->>'div')::int, 10)));
  end if;
  update public.game_runs set status = 'ok', ended_at = now(), score = sc, coins = cn where id = r.id;
  if cn > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, cn, 'game', r.game); end if;
  -- récord y medallas
  insert into public.game_stats (user_id, game) values (uid, r.game) on conflict do nothing;
  select * into st from public.game_stats where user_id = uid and game = r.game for update;
  newrec := sc > st.best and st.plays > 0;
  m := coalesce(c->'medals', '[10,20,30]'::jsonb);
  for i in 0..2 loop if sc >= coalesce((m->>i)::int, 999999) then med := i + 1; end if; end loop;
  update public.game_stats set best = greatest(best, sc), plays = plays + 1, medal = greatest(medal, med) where user_id = uid and game = r.game;
  -- boleto: la primera vez que se gana la medalla de oro en un juego (con tope semanal)
  if med = 3 and st.medal < 3 and public.game_tickets_week(uid) < public.setting_int('games_tickets_week', 2) then
    insert into public.game_awards (user_id, kind, game) values (uid, 'gold', r.game) on conflict do nothing;
    if found then tk := public.game_give_ticket(uid, 'Juego oro ' || r.game); end if;
  end if;
  -- desafío del día
  if r.game = ch->>'game' and sc >= (ch->>'target')::int then
    update public.game_profile set challenge_day = d where user_id = uid and challenge_day is distinct from d;
    if found then
      bonus := least(50, greatest(0, (ch->>'bonus')::int));
      if bonus > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, bonus, 'game', 'desafio'); end if;
    end if;
  end if;
  return jsonb_build_object('ok', true, 'score', sc, 'coins', cn, 'bonus', bonus, 'prize', r.prize, 'best', greatest(st.best, sc),
    'new_record', newrec, 'medal', greatest(st.medal, med), 'medal_now', med, 'ticket', tk, 'dur', round(dur::numeric, 1),
    'coins_today', public.game_coins_today(uid), 'coins_cap', public.setting_int('games_daily_coins', 20), 'points', public.points_of(uid),
    'rank', (select count(*) + 1 from (select gr.user_id from public.game_runs gr where gr.game = r.game and gr.status = 'ok' and gr.ended_at >= public.game_week_from() and gr.user_id <> uid group by gr.user_id having max(gr.score) > sc) z));
end $$;

-- Ruleta diaria gratis (una vez al día). Probabilidades visibles en games_spin.
create or replace function public.game_spin()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); d date := public.hn_today(); odds jsonb := public.setting_json('games_spin', '{"1":40,"2":30,"3":20,"5":10}');
  tot float; r float; acc float := 0; k text; pick text; coins int := 0; tk boolean := false; keys text[];
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  insert into public.game_profile (user_id) values (uid) on conflict do nothing;
  update public.game_profile set spin_day = d where user_id = uid and spin_day is distinct from d;
  if not found then raise exception 'Ya giraste la ruleta hoy'; end if;
  select array_agg(key order by key) into keys from jsonb_each(odds);
  select sum(greatest(0, value::text::float)) into tot from jsonb_each(odds);
  r := random() * coalesce(nullif(tot, 0), 1);
  foreach k in array keys loop
    acc := acc + greatest(0, (odds->>k)::float);
    if pick is null and r < acc then pick := k; end if;
  end loop;
  pick := coalesce(pick, keys[1]);
  if pick = 'ticket' then
    if public.game_tickets_week(uid) < public.setting_int('games_tickets_week', 2) then
      insert into public.game_awards (user_id, kind) values (uid, 'spin');
      tk := public.game_give_ticket(uid, 'Ruleta de juegos');
    else pick := '5'; end if;
  end if;
  if pick <> 'ticket' then
    coins := least(50, greatest(0, coalesce(nullif(regexp_replace(pick, '[^0-9]', '', 'g'), '')::int, 1)));
    if coins > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, coins, 'game', 'ruleta'); end if;
  end if;
  return jsonb_build_object('pick', pick, 'coins', coins, 'ticket', tk, 'points', public.points_of(uid));
end $$;

-- Apodo para el ranking (nunca el correo)
create or replace function public.game_set_nick(n text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); v text := btrim(regexp_replace(coalesce(n, ''), '\s+', ' ', 'g'));
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if not public.game_nick_ok(v) then raise exception 'Apodo no válido: usa de 3 a 16 letras, sin groserías ni datos personales'; end if;
  insert into public.game_profile (user_id, nick) values (uid, v) on conflict (user_id) do update set nick = excluded.nick;
  return jsonb_build_object('nick', v);
end $$;

-- ===== Panel =====
create or replace function public.game_admin()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object(
    'settings', (select jsonb_object_agg(key, value) from public.settings where key like 'games%'),
    'week_from', public.game_week_from(),
    'today', (select jsonb_build_object('plays', count(*), 'players', count(distinct user_id), 'coins', coalesce(sum(coins), 0), 'rejected', count(*) filter (where status = 'rejected'))
              from public.game_runs where day = public.hn_today()),
    'rank', jsonb_build_object('vuelo', public.game_rank('vuelo', 10), 'atrapa', public.game_rank('atrapa', 10), 'memoria', public.game_rank('memoria', 10), 'trivia', public.game_rank('trivia', 10)),
    'awards', (select count(*) from public.game_awards where (created_at at time zone 'America/Tegucigalpa')::date >= public.game_week()));
end $$;

-- Cerrar la semana: el primer lugar de cada juego gana 1 boleto (respetando el tope) y el ranking vuelve a cero
create or replace function public.game_admin_reset_week()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare g text; w record; wk date := public.game_week(); n int := 0;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  foreach g in array array['vuelo','atrapa','memoria','trivia'] loop
    select user_id, max(score) s into w from public.game_runs where game = g and status = 'ok' and ended_at >= public.game_week_from()
      group by user_id order by max(score) desc, min(ended_at) limit 1;
    if w.user_id is not null and public.game_tickets_week(w.user_id) < public.setting_int('games_tickets_week', 2) then
      insert into public.game_awards (user_id, kind, game, week) values (w.user_id, 'week', g, wk) on conflict do nothing;
      if found then perform public.game_give_ticket(w.user_id, 'Ranking semanal ' || g); n := n + 1; end if;
    end if;
    w := null;
  end loop;
  insert into public.settings (key, value) values ('games_week_reset', now()::text) on conflict (key) do update set value = excluded.value;
  return jsonb_build_object('winners', n, 'week_from', now());
end $$;

revoke all on function public.game_week_from(), public.game_challenge() from anon, public;
grant execute on function public.game_state(), public.game_start(text), public.game_end(uuid, int), public.game_spin(), public.game_set_nick(text), public.game_rank(text, int) to authenticated;
grant execute on function public.game_state(), public.game_rank(text, int) to anon;
grant execute on function public.game_admin(), public.game_admin_reset_week() to authenticated;
revoke execute on function public.game_start(text), public.game_end(uuid, int), public.game_spin(), public.game_set_nick(text), public.game_admin(), public.game_admin_reset_week() from anon, public;

-- ===== Vuelo de Colmillín: récord mundial, rankings (histórico, semana, día) y aviso al bajar del top 10 =====
create index if not exists game_stats_best_idx on public.game_stats (game, best desc);

-- Apodos para niños: sin groserías, sin correos y sin números de teléfono
create or replace function public.game_nick_ok(v text) returns boolean language plpgsql immutable set search_path = '' as $$
declare t text := lower(translate(coalesce(v, ''), 'ÁÉÍÓÚáéíóúÜü0134578@$', 'aeiouaeiouuuoieastbaas'));
begin
  if v !~ '^[A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9 _.-]{3,16}$' then return false; end if;
  if v ~ '[0-9]{5,}' then return false; end if;
  t := regexp_replace(t, '[^a-zñ]', '', 'g');
  if t ~ '(puta|puto|mierd|verga|culer|culo|cerot|maric|hijuep|jodid|joder|pendej|cabron|coño|chinga|polla|follar|sexo|porn|nazi|fuck|shit|bitch|dick|cock|pussy|nigg|cunt|whore|ass(hole)?$|mamad|perra|zorra|tetas|pene|vagin|bolo|droga|marihu|matar|muerte|kill)' then return false; end if;
  return true;
end $$;

-- personaje del perfil (imagen de img/) para mostrarlo junto al apodo
create or replace function public.game_av_of(uid uuid) returns text language sql stable security definer set search_path = '' as $$
  select coalesce((select case when avatar ~ '^[a-z0-9_]{2,30}$' then avatar end from public.profiles where id = uid), 'hero') $$;
revoke all on function public.game_av_of(uuid) from anon, authenticated, public;

-- Ranking: per = 'all' (histórico), 'week' o 'day'. Devuelve el top y la posición de la persona aunque no esté en el top.
create or replace function public.game_board(g text, per text default 'all', n int default 50)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(n, 50), 50)); top jsonb; me jsonb; mybest int; pos int; nextb int; total int;
  since timestamptz := case when per = 'day' then (public.hn_today()::timestamp at time zone 'America/Tegucigalpa') when per = 'week' then public.game_week_from() else null end;
begin
  if g not in ('vuelo','atrapa','memoria','trivia') then raise exception 'Juego no válido'; end if;
  create temp table if not exists _gb (user_id uuid, best int, at timestamptz) on commit drop;
  truncate _gb;
  if since is null then
    insert into _gb select s.user_id, s.best, null from public.game_stats s where s.game = g and s.best > 0;
  else
    insert into _gb select r.user_id, max(r.score), min(r.ended_at) from public.game_runs r where r.game = g and r.status = 'ok' and r.ended_at >= since and r.score > 0 group by r.user_id;
  end if;
  select count(*) into total from _gb;
  select coalesce(jsonb_agg(jsonb_build_object('pos', p, 'nick', public.game_nick_of(user_id), 'av', public.game_av_of(user_id), 'best', best, 'me', user_id = uid) order by p), '[]'::jsonb) into top
    from (select user_id, best, row_number() over (order by best desc, at nulls last, user_id) p from _gb order by best desc limit lim) x;
  if uid is not null then
    select best into mybest from _gb where user_id = uid;
    if mybest is not null then
      select count(*) + 1 into pos from _gb where best > mybest;
      select min(best) into nextb from _gb where best > mybest;
      me := jsonb_build_object('pos', pos, 'best', mybest, 'gap', case when nextb is null then 0 else nextb - mybest + 1 end, 'nick', public.game_nick_of(uid));
    end if;
  end if;
  return jsonb_build_object('per', per, 'top', top, 'me', me, 'total', total);
end $$;

-- Récord mundial (n.º 1 de siempre) para la pantalla principal y el cuarto; visible sin cuenta
create or replace function public.game_record(g text default 'vuelo')
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce((select jsonb_build_object('nick', public.game_nick_of(s.user_id), 'av', public.game_av_of(s.user_id), 'best', s.best)
    from public.game_stats s where s.game = g and s.best > 0 order by s.best desc, s.plays limit 1), jsonb_build_object('best', 0)) $$;

-- Aviso "¡Alguien superó tu récord!": cola que lee push_candidates; se marca enviado al registrarse en push_log
create table if not exists public.game_push (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  game text not null default 'vuelo', at timestamptz not null default now(), sent boolean not null default false
);
alter table public.game_push enable row level security;
revoke all on public.game_push from anon, authenticated;

create or replace function public.game_top10_push() returns trigger language plpgsql security definer set search_path = '' as $$
declare cut int;
begin
  begin
    if new.game <> 'vuelo' or new.best <= coalesce(old.best, 0) then return new; end if;
    -- quien acaba de quedar en el lugar 11 bajó del top 10 por esta jugada
    select best into cut from public.game_stats where game = 'vuelo' and best > 0 order by best desc offset 10 limit 1;
    if cut is null then return new; end if;
    insert into public.game_push (user_id, game)
      select s.user_id, 'vuelo' from public.game_stats s
       where s.game = 'vuelo' and s.user_id <> new.user_id and s.best = cut and coalesce(old.best, 0) < s.best and s.best < new.best
    on conflict (user_id) do update set at = now(), sent = false;
  exception when others then raise warning 'game_top10_push: %', sqlerrm; end;
  return new;
end $$;
revoke all on function public.game_top10_push() from anon, authenticated, public;
drop trigger if exists game_top10 on public.game_stats;
create trigger game_top10 after update of best on public.game_stats for each row execute function public.game_top10_push();

create or replace function public.game_push_sent() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.kind = 'record' and new.user_id is not null then update public.game_push set sent = true where user_id = new.user_id; end if;
  return new;
end $$;
revoke all on function public.game_push_sent() from anon, authenticated, public;
drop trigger if exists game_push_sent on public.push_log;
create trigger game_push_sent after insert on public.push_log for each row execute function public.game_push_sent();

-- push_candidates: se le agrega el motivo 'record' (primero en la lista), respetando el tope diario de avisos que ya tiene.
-- Se activa con el ajuste games_push_record = true, después de desplegar push-send con el mensaje 'record'.
insert into public.settings (key, value) values ('games_push_record', 'false') on conflict (key) do nothing;
do $$
declare d text; ln text := '      when coalesce((select value from public.settings where key = ''games_push_record''), ''false'') = ''true'' and exists (select 1 from public.game_push gp where gp.user_id = st.user_id and not gp.sent and gp.at > now() - interval ''2 days'') then ''record''';
begin
  select pg_get_functiondef('public.push_candidates()'::regprocedure) into d;
  if d is null or d ~ 'games_push_record' then return; end if;
  d := regexp_replace(d, '\n[^\n]*game_push gp[^\n]*', '');
  d := replace(d, 'select st.user_id, case' || chr(10), 'select st.user_id, case' || chr(10) || ln || chr(10));
  if d ~ 'games_push_record' then execute d; else raise warning 'push_candidates: no se pudo agregar el motivo record'; end if;
end $$;

grant execute on function public.game_board(text, text, int), public.game_record(text) to anon, authenticated;
revoke all on function public.game_nick_ok(text) from public;
