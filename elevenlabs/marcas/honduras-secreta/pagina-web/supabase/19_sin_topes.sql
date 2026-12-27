-- 19 · Sin topes diarios de tokens ganados jugando.
-- Se quitan: tope diario de tokens de juegos (games_daily_coins), partidas con tokens por día (games_daily_plays),
-- retos por día (reto_cfg.day_max), partidas de ¡Cruzá!/Reto por día (fichas_cfg.rate_day) y tope diario de tokens por misiones
-- (fichas_cfg.mission_max). En todos: 0 = sin límite (admin puede volver a poner un número).
-- Se MANTIENEN: validación de puntajes (pps, max_s, min_s), tokens máximos por partida (max), una partida abierta a la vez,
-- partidas por minuto (rate_min) y espaciado mínimo, topes de CACAO (cacao_day de retos, record_max, game_level_max, misiones),
-- tope semanal tokens → cacao y precios de premios.

update public.settings set value = '0' where key in ('games_daily_coins', 'games_daily_plays');
update public.settings set value = jsonb_set(jsonb_set(value::jsonb, '{rate_day}', '0'), '{mission_max}', '0')::text where key = 'fichas_cfg';
update public.settings set value = jsonb_set(value::jsonb, '{day_max}', '0')::text where key = 'reto_cfg';

CREATE OR REPLACE FUNCTION public.game_state()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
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
    'stats', coalesce((select jsonb_object_agg(game, jsonb_build_object('best', best, 'plays', plays, 'medal', medal, 'lvl', lvl)) from public.game_stats where user_id = uid), '{}'::jsonb),
    'plays_left', case when public.setting_int('games_daily_plays', 0) > 0 then greatest(0, public.setting_int('games_daily_plays', 0) - np) end, 'plays_max', public.setting_int('games_daily_plays', 0),
    'coins_today', public.game_coins_today(uid), 'coins_cap', public.setting_int('games_daily_coins', 0),
    'tickets_week', public.game_tickets_week(uid), 'tickets_cap', public.setting_int('games_tickets_week', 2),
    'challenge', ch || jsonb_build_object('done', gp.challenge_day is not distinct from d),
    'spin_ready', gp.spin_day is distinct from d, 'spin', public.setting_json('games_spin', '{}'),
    'cfg', public.game_cfg(), 'points', public.points_of(uid));
end $function$;

CREATE OR REPLACE FUNCTION public.game_start(g text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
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
  pz := public.setting_int('games_daily_plays', 0) <= 0 or plays < public.setting_int('games_daily_plays', 0);
  insert into public.game_runs (user_id, game, prize, day) values (uid, g, pz, d) returning id into rid;
  insert into public.game_profile (user_id) values (uid) on conflict do nothing;
  return jsonb_build_object('run', rid, 'started_at', now(), 'prize', pz,
    'plays_left', case when public.setting_int('games_daily_plays', 0) > 0 then greatest(0, public.setting_int('games_daily_plays', 0) - plays) end);
end $function$;

CREATE OR REPLACE FUNCTION public.game_end(run uuid, score integer, lvl integer DEFAULT 0)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); r public.game_runs; cfg jsonb; c jsonb; dur float; maxs float; cn int := 0; left_c int; st public.game_stats;
  med int := 0; newrec boolean := false; tk boolean := false; bonus int := 0; ch jsonb := public.game_challenge(); m jsonb; i int; d date := public.hn_today();
  sc int := game_end.score; lv int := greatest(0, least(coalesce(game_end.lvl, 0), 30)); cap int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  select * into r from public.game_runs where id = run and user_id = uid for update;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  cfg := public.game_cfg(); c := coalesce(cfg->r.game, '{}'::jsonb);
  dur := extract(epoch from now() - r.started_at);
  maxs := coalesce((c->>'pps')::float, 5) * dur + 3;
  insert into public.game_stats (user_id, game) values (uid, r.game) on conflict do nothing;
  select * into st from public.game_stats where user_id = uid and game = r.game for update;
  cap := case r.game when 'memoria' then st.lvl + 1 when 'atrapa' then st.lvl + 1
    when 'trivia' then st.lvl + greatest(1, floor(dur / 15)::int) else least(11, 1 + greatest(0, coalesce(sc, 0)) / 5) end;
  lv := least(lv, cap);
  if r.game = 'memoria' and lv > 0 then maxs := least(maxs, (2 + 2 * least(lv, 5)) * 10 + 30); end if;
  if sc is null or sc < 0 or dur > coalesce((c->>'max_s')::float, 600) + 30 or sc > maxs then
    update public.game_runs set status = 'rejected', ended_at = now(), score = greatest(0, least(coalesce(sc, 0), 100000)), lvl = lv where id = r.id;
    return jsonb_build_object('ok', false, 'error', 'Partida no válida', 'dur', round(dur::numeric, 1));
  end if;
  if r.prize and dur >= coalesce((c->>'min_s')::float, 5) then
    left_c := case when public.setting_int('games_daily_coins', 0) <= 0 then 1000000
      else greatest(0, public.setting_int('games_daily_coins', 0) - public.game_coins_today(uid)) end;
    cn := least(left_c, coalesce((c->>'max')::int, 5), sc / greatest(1, coalesce((c->>'div')::int, 10)));
  end if;
  update public.game_runs set status = 'ok', ended_at = now(), score = sc, coins = cn, lvl = lv where id = r.id;
  if cn > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, cn, 'game', r.game); end if;
  newrec := sc > st.best and st.plays > 0;
  m := coalesce(c->'medals', '[10,20,30]'::jsonb);
  for i in 0..2 loop if sc >= coalesce((m->>i)::int, 999999) then med := i + 1; end if; end loop;
  update public.game_stats set best = greatest(best, sc), plays = plays + 1, medal = greatest(medal, med), lvl = greatest(game_stats.lvl, lv) where user_id = uid and game = r.game;
  if med = 3 and st.medal < 3 and public.game_tickets_week(uid) < public.setting_int('games_tickets_week', 2) then
    insert into public.game_awards (user_id, kind, game) values (uid, 'gold', r.game) on conflict do nothing;
    if found then tk := public.game_give_ticket(uid, 'Juego oro ' || r.game); end if;
  end if;
  if r.game = ch->>'game' and sc >= (ch->>'target')::int then
    update public.game_profile set challenge_day = d where user_id = uid and challenge_day is distinct from d;
    if found then
      bonus := least(50, greatest(0, (ch->>'bonus')::int));
      if bonus > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, bonus, 'game', 'desafio'); end if;
    end if;
  end if;
  return jsonb_build_object('ok', true, 'score', sc, 'coins', cn, 'bonus', bonus, 'prize', r.prize, 'best', greatest(st.best, sc),
    'new_record', newrec, 'medal', greatest(st.medal, med), 'medal_now', med, 'ticket', tk, 'dur', round(dur::numeric, 1),
    'lvl', greatest(st.lvl, lv), 'lvl_now', lv, 'lvl_up', lv > st.lvl,
    'coins_today', public.game_coins_today(uid), 'coins_cap', public.setting_int('games_daily_coins', 0), 'points', public.points_of(uid),
    'rank', (select count(*) + 1 from (select gr.user_id from public.game_runs gr where gr.game = r.game and gr.status = 'ok' and gr.ended_at >= public.game_week_from() and gr.user_id <> uid group by gr.user_id having max(gr.score) > sc) z));
end $function$;

CREATE OR REPLACE FUNCTION public.fichas_rate(uid uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare c jsonb := public.fichas_cfg(); n1 int; nd int; last timestamptz;
begin
  select max(started_at), count(*) filter (where started_at > now() - interval '1 minute'), count(*) filter (where day = public.hn_today())
    into last, n1, nd from public.fichas_runs where user_id = uid and started_at > now() - interval '2 days';
  if last is not null and now() - last < interval '700 milliseconds' then raise exception 'Más despacio'; end if;
  if n1 >= coalesce((c->>'rate_min')::int, 20) then raise exception 'Muchas partidas seguidas: espera un minuto'; end if;
  if coalesce((c->>'rate_day')::int, 0) > 0 and nd >= (c->>'rate_day')::int then raise exception 'Llegaste al máximo de partidas de hoy'; end if;
end $function$;

CREATE OR REPLACE FUNCTION public.reto_start(g text, tier text, bet integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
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
  if coalesce((rc->>'day_max')::int, 0) > 0 and nd >= (rc->>'day_max')::int then raise exception 'Ya jugaste todos los retos de hoy: vuelve mañana'; end if;
  mn := greatest(2, coalesce((t->>'min')::int, 2));
  if bet is null or bet < mn or bet > coalesce((t->>'max')::int, 20) then raise exception 'Elige entre % y % tokens', mn, coalesce((t->>'max')::int, 20); end if;
  if public.fichas_of(uid) < bet then raise exception 'No tienes tokens suficientes'; end if;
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
end $function$;

CREATE OR REPLACE FUNCTION public.cruza_start(lvl text, bet integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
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
  if bet is null or bet < mn or bet > coalesce((c->>'bet_max')::int, 100) then raise exception 'Elige entre % y % tokens', mn, coalesce((c->>'bet_max')::int, 100); end if;
  if public.fichas_of(uid) < bet then raise exception 'No tienes tokens suficientes'; end if;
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
end $function$;

CREATE OR REPLACE FUNCTION public.hs_on_mission()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare m public.missions; f jsonb := public.fichas_cfg(); c jsonb := public.cacao_cfg();
begin
  if new.status in ('done','approved') and (tg_op = 'INSERT' or old.status not in ('done','approved')) then
    select * into m from public.missions where id = new.mission_id;
    if coalesce(m.fichas, 0) > 0 then perform public.hs_bonus(new.user_id, 'f', 'social', least(m.fichas, 1000), null, 'claim ' || new.id); end if;
    if coalesce(m.cacao, 0) > 0 then perform public.hs_bonus(new.user_id, 'c', 'mission', least(m.cacao, 1000), null, 'claim ' || new.id); end if;
    perform public.hs_bonus(new.user_id, 'f', 'mission', coalesce((f->>'mission')::int, 2), nullif(coalesce((f->>'mission_max')::int, 0), 0), new.mission_id);
    perform public.hs_bonus(new.user_id, 'c', 'mission', coalesce((c->>'mission')::int, 2), coalesce((c->>'mission_max')::int, 6), new.mission_id);
  end if;
  return new;
exception when others then raise warning 'hs_on_mission: %', sqlerrm; return new;
end $function$;
