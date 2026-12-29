-- Definiciones vivas ANTES de 24_ruta.sql (para volver atrás: correr este archivo; las listas ampliadas de los check pueden quedarse).

CREATE OR REPLACE FUNCTION public.game_admin()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object(
    'settings', (select jsonb_object_agg(key, value) from public.settings where key like 'games%'),
    'week_from', public.game_week_from(),
    'today', (select jsonb_build_object('plays', count(*), 'players', count(distinct user_id), 'coins', coalesce(sum(coins), 0), 'rejected', count(*) filter (where status = 'rejected'))
              from public.game_runs where day = public.hn_today()),
    'rank', jsonb_build_object('vuelo', public.game_rank('vuelo', 10), 'atrapa', public.game_rank('atrapa', 10), 'memoria', public.game_rank('memoria', 10), 'trivia', public.game_rank('trivia', 10)),
    'awards', (select count(*) from public.game_awards where (created_at at time zone 'America/Tegucigalpa')::date >= public.game_week()));
end $function$;

CREATE OR REPLACE FUNCTION public.game_admin_reset_week()
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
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
end $function$;

CREATE OR REPLACE FUNCTION public.game_board(g text, per text DEFAULT 'all'::text, n integer DEFAULT 50)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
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
end $function$;

CREATE OR REPLACE FUNCTION public.game_cfg()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  select jsonb_build_object('vuelo', public.setting_json('games_vuelo', '{}'), 'atrapa', public.setting_json('games_atrapa', '{}'),
    'memoria', public.setting_json('games_memoria', '{}'), 'trivia', public.setting_json('games_trivia', '{}')) $function$;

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

CREATE OR REPLACE FUNCTION public.golden_roll(run uuid, g text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); gr public.game_runs; fr public.fichas_runs; r public.golden_rolls; hit boolean; at numeric; cl int; qid int; q public.trivia_q;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if g not in ('vuelo','atrapa','memoria','trivia','cruza') then raise exception 'Juego no válido'; end if;
  perform pg_advisory_xact_lock(hashtext('gold:' || uid::text));
  select * into r from public.golden_rolls where golden_rolls.run = golden_roll.run;
  if r.id is not null then
    if r.user_id <> uid or r.kind <> g then raise exception 'Partida no válida'; end if;
  else
    if g = 'cruza' then
      select * into fr from public.fichas_runs f where f.id = golden_roll.run and f.user_id = uid and f.kind = 'cruza';
      if fr.id is null or fr.status <> 'open' or fr.step <> 0 or fr.started_at < now() - interval '5 minutes' then raise exception 'Partida no válida'; end if;
    else
      select * into gr from public.game_runs x where x.id = golden_roll.run and x.user_id = uid and x.game = g;
      if gr.id is null or gr.status <> 'open' or gr.started_at < now() - interval '3 minutes' then raise exception 'Partida no válida'; end if;
    end if;
    hit := public.gold_ok(uid) and public.bol_rand() < 1.0 / greatest(1, coalesce((public.gold_cfg()->>'game_n')::int, 120));
    if hit then
      if g in ('vuelo','atrapa') then at := 4 + floor(public.bol_rand() * 12); end if;           -- aparece entre los 4 y 15 s
      if g = 'cruza' then cl := 1 + floor(public.bol_rand() * least(5, greatest(1, fr.n)))::int; end if;  -- casilla 1..5, al azar e independiente del peligro
      if g = 'trivia' then select x.id into qid from public.trivia_q x where x.active order by public.bol_rand() limit 1; end if;
    end if;
    insert into public.golden_rolls (user_id, kind, run, hit, at_s, cell, q_id) values (uid, g, golden_roll.run, hit, at, cl, qid) returning * into r;
    if public.bol_rand() < 0.02 then delete from public.golden_rolls where not hit and created_at < now() - interval '2 days'; end if;
  end if;
  if not r.hit or r.claimed_at is not null then return jsonb_build_object('hit', false); end if;
  if r.q_id is not null then select * into q from public.trivia_q where id = r.q_id; end if;
  return jsonb_build_object('hit', true, 'at', r.at_s, 'cell', r.cell,
    'q', case when q.id is not null then jsonb_build_object('q', q.q, 'q_en', q.q_en, 'opts', to_jsonb(q.opts), 'opts_en', to_jsonb(q.opts_en)) end);
end $function$;

CREATE OR REPLACE FUNCTION public.reto_end(run uuid, score integer, lvl integer DEFAULT 0)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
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

