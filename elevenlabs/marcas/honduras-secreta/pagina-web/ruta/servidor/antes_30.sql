-- Funciones de la carrera ANTES de 30_ruta_cacao.sql (correr este archivo para volver atrás).

CREATE OR REPLACE FUNCTION public.ruta_race_admin(m text DEFAULT '1-1'::text, nivel text DEFAULT 'explorador'::text, per text DEFAULT 'week'::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare p text := case when ruta_race_admin.per = 'all' then 'all' else 'week' end;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('cfg', public.ruta_race_cfg(),
    'levels', (select coalesce(jsonb_agg(to_jsonb(l) order by l.mission, l.guazalo_ms desc), '[]'::jsonb) from public.ruta_race_levels l),
    'spots', (select coalesce(jsonb_agg(to_jsonb(s) order by s.mission), '[]'::jsonb) from public.ruta_race_spots s),
    'goals', (select coalesce(jsonb_agg(to_jsonb(o) || jsonb_build_object('done', (select count(*) from public.ruta_objectives_done q where q.objective = o.id)) order by o.mission, o.n), '[]'::jsonb) from public.ruta_objectives o),
    'items', (select coalesce(jsonb_agg(to_jsonb(i) || jsonb_build_object('got', (select count(*) from public.ruta_items_got q where q.item = i.id)) order by i.id), '[]'::jsonb) from public.ruta_items i),
    'stats', (select jsonb_build_object('runs', count(*) filter (where r.status = 'ok'), 'players', count(distinct r.user_id), 'unranked', count(*) filter (where r.status = 'ok' and not r.ranked), 'rejected', count(*) filter (where r.status = 'rejected'), 'tokens', coalesce(sum(r.tokens), 0)) from public.ruta_race_runs r)
      || jsonb_build_object('chests', (select count(*) from public.ruta_chests), 'gold', (select count(*) from public.golden_rolls x join public.ruta_race_runs y on y.id = x.run where x.claimed_at is not null)),
    'ghosts', (select count(*) from public.ruta_race_ghosts), 'ghosts_kb', (select coalesce(sum(pg_column_size(g.d)) / 1024, 0) from public.ruta_race_ghosts g),
    -- extra_s: segundos que la partida estuvo abierta de más (pausas, o un tiempo inventado)
    'top', (select coalesce(jsonb_agg(jsonb_build_object('user_id', q.user_id, 'pos', q.pos, 'nick', public.game_nick_of(q.user_id), 'score', q.score, 'ms', q.ms,
        'extra_s', (select round((r.real_ms - r.ms) / 1000.0) from public.ruta_race_best b join public.ruta_race_runs r on r.id = b.run_id where b.user_id = q.user_id and b.mission = m and b.lv = nivel),
        'bad', (select count(*) from public.ruta_race_runs r where r.user_id = q.user_id and (r.status = 'rejected' or (r.status = 'ok' and not r.ranked)))) order by q.pos), '[]'::jsonb)
      from public.ruta_race_list(m, nivel, p) q where q.pos <= 30),
    'hidden', (select coalesce(jsonb_agg(jsonb_build_object('user_id', h.user_id, 'nick', public.game_nick_of(h.user_id), 'why', h.why, 'at', h.at) order by h.at desc), '[]'::jsonb) from public.ruta_race_hidden h));
end $function$;

CREATE OR REPLACE FUNCTION public.ruta_race_admin_save(cfg jsonb DEFAULT NULL::jsonb, lv jsonb DEFAULT NULL::jsonb, spots jsonb DEFAULT NULL::jsonb, items jsonb DEFAULT NULL::jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare c jsonb; k text; e jsonb; o public.ruta_race_levels; s public.ruta_race_spots; i int;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if ruta_race_admin_save.cfg is not null then
    select public.ruta_race_cfg() || coalesce(jsonb_object_agg(x.key, x.value), '{}'::jsonb) into c from jsonb_each(ruta_race_admin_save.cfg) x
      where x.key in ('time_pts','time_cap','disc_pts','vmax','ghost_max','tokens','chest') and x.value <> 'null'::jsonb;
    if (c->>'time_pts')::int not between 1 and 100000 or (c->>'time_cap')::int not between 1 and 200000 or (c->>'disc_pts')::int not between 0 and 10000
       or (c->>'vmax')::numeric not between 5 and 1000 or (c->>'ghost_max')::int not between 1 and 1000 then raise exception 'Valores de la carrera no válidos'; end if;
    foreach k in array array['explorador','aventurero','leyenda'] loop
      for i in 0..3 loop if coalesce((c->'tokens'->k->>i)::int, -1) not between 0 and 50 then raise exception 'Tokens por medalla de %: cuatro números de 0 a 50', k; end if; end loop;
    end loop;
    if jsonb_typeof(c->'chest'->'on') is distinct from 'boolean' or coalesce((c->'chest'->'tokens'->>0)::int, 0) < 1 or coalesce((c->'chest'->'tokens'->>1)::int, 99) > 50
       or coalesce((c->'chest'->'cacao'->>0)::int, 0) < 1 or coalesce((c->'chest'->'cacao'->>1)::int, 99) > 20 or exists (select 1 from unnest(array['tokens','cacao','pieza']) q where coalesce((c->'chest'->'odds'->>q)::numeric, -1) not between 0 and 1000)
      then raise exception 'Cofre no válido: tokens de 1 a 50, cacao de 1 a 20 y probabilidades desde 0'; end if;
    insert into public.settings (key, value) values ('ruta_carrera', c::text) on conflict (key) do update set value = excluded.value;
  end if;
  if ruta_race_admin_save.lv is not null then
    for e in select * from jsonb_array_elements(ruta_race_admin_save.lv) loop
      select * into o from public.ruta_race_levels x where x.mission = e->>'mission' and x.lv = e->>'lv';
      if o.mission is null then raise exception 'Misión o nivel no válido'; end if;
      o := jsonb_populate_record(o, e - 'mission' - 'lv');
      begin
        update public.ruta_race_levels x set guazalo_ms = o.guazalo_ms, min_ms = o.min_ms, max_ms = o.max_ms, style_max = o.style_max, disc_max = o.disc_max, medals = o.medals, jade_ms = o.jade_ms
          where x.mission = o.mission and x.lv = o.lv;
      exception when check_violation or not_null_violation then raise exception 'Revisa % %: mínimo < Don Guazalo ≤ máximo, y medallas de menor a mayor', o.mission, o.lv; end;
    end loop;
  end if;
  if ruta_race_admin_save.spots is not null then
    for e in select * from jsonb_array_elements(ruta_race_admin_save.spots) loop
      select * into s from public.ruta_race_spots x where x.mission = e->>'mission';
      if s.mission is null then raise exception 'Misión no válida'; end if;
      s := jsonb_populate_record(s, e - 'mission');
      if s.gold_at is null or s.chest_at is null or cardinality(s.gold_at) > 50 or cardinality(s.chest_at) > 50 or exists (select 1 from unnest(s.gold_at || s.chest_at) q where q is null or q not between 5 and 600) then raise exception 'Escondites: segundos de 5 a 600'; end if;
      update public.ruta_race_spots x set gold_at = s.gold_at, chest_at = s.chest_at where x.mission = s.mission;
    end loop;
  end if;
  if ruta_race_admin_save.items is not null then
    for e in select * from jsonb_array_elements(ruta_race_admin_save.items) loop
      update public.ruta_items x set active = (e->>'active')::boolean where x.id = e->>'id' and e->>'active' is not null;
    end loop;
  end if;
  return public.ruta_race_admin();
end $function$;

CREATE OR REPLACE FUNCTION public.ruta_race_board(m text, nivel text, per text DEFAULT 'week'::text, n integer DEFAULT 50)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(ruta_race_board.n, 50), 50)); p text := case when ruta_race_board.per = 'all' then 'all' else 'week' end; top jsonb; me jsonb; tot bigint; pos jsonb;
begin
  if coalesce(m, '') !~ '^([1-9][0-9]?-[1-9][0-9]?|c[1-9][0-9]?)$' then raise exception 'Misión no válida'; end if;
  if nivel is null or not (nivel in ('explorador','aventurero','leyenda') or (nivel = 'todos' and m like 'c%')) then raise exception 'Nivel no válido'; end if;
  select coalesce(jsonb_agg(jsonb_build_object('pos', q.pos, 'nick', public.game_nick_of(q.user_id), 'av', public.game_av_of(q.user_id), 'score', q.score, 'ms', q.ms, 'me', q.user_id is not distinct from uid) order by q.pos)
      filter (where q.pos <= lim), '[]'::jsonb), count(*) into top, tot from public.ruta_race_list(m, nivel, p) q;
  if uid is not null then
    select jsonb_build_object('pos', q.pos, 'score', q.score, 'ms', q.ms) into me from public.ruta_race_list(m, nivel, p) q where q.user_id = uid;
    if me is not null then pos := public.ruta_race_pos(uid, m, nivel, p); end if;
  end if;
  return jsonb_build_object('m', m, 'nivel', nivel, 'per', p, 'total', tot, 'top', top, 'me', me, 'above', nullif(pos->'above', 'null'::jsonb));
end $function$;

CREATE OR REPLACE FUNCTION public.ruta_race_cfg()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  select '{"time_pts":5000,"time_cap":8000,"disc_pts":200,"vmax":80,"ghost_max":150,"tokens":{},"chest":{"on":true,"tokens":[3,8],"cacao":[1,3],"odds":{"tokens":75,"cacao":15,"pieza":10}}}'::jsonb || coalesce(public.setting_json('ruta_carrera', null), '{}'::jsonb) $function$;

CREATE OR REPLACE FUNCTION public.ruta_race_end(run uuid, ms integer, style integer, disc integer, track jsonb DEFAULT NULL::jsonb, extra jsonb DEFAULT '{}'::jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); v_ms int := ruta_race_end.ms; v_sty int := coalesce(ruta_race_end.style, 0); v_dis int := coalesce(ruta_race_end.disc, 0); v_tr jsonb := ruta_race_end.track;
  c jsonb := public.ruta_race_cfg(); rc jsonb := public.ruta_cfg(); r public.ruta_race_runs; l public.ruta_race_levels; mi public.ruta_missions; b public.ruta_race_best;
  el bigint; err text; bad text; tp int; dp int; sc int; md int := 0; i int; pay int; tk int := 0; ca int := 0; news int[] := '{}'; isfirst boolean; rec boolean := false; st int; passed jsonb := null;
  gl text[] := '{}'; cr text[] := '{}'; o record; g_new jsonb := '[]'; c_new jsonb := '[]'; i_new jsonb := '[]';
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ruta' || uid::text));
  select * into r from public.ruta_race_runs x where x.id = ruta_race_end.run and x.user_id = uid for update;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  select * into l from public.ruta_race_levels x where x.mission = r.mission and x.lv = r.lv;
  select * into mi from public.ruta_missions x where x.id = r.mission;
  el := least(floor(extract(epoch from now() - r.started_at) * 1000), 2000000000);
  err := case when v_ms is null or v_ms < l.min_ms then 'Tiempo imposible para esta misión' when v_ms > l.max_ms then 'La carrera duró demasiado'
    when v_ms > el + 3000 then 'El tiempo no coincide con el del servidor'
    when el > 3600000 then 'La partida estuvo abierta demasiado tiempo'
    when v_sty < 0 or v_sty > l.style_max then 'Puntos de estilo imposibles' when v_dis < 0 or v_dis > l.disc_max then 'Descubrimientos imposibles' end;
  if err is not null then
    update public.ruta_race_runs x set status = 'rejected', ended_at = now(), why = err, real_ms = el where x.id = r.id;
    return jsonb_build_object('ok', false, 'ranked', false, 'error', err, 'score', 0, 'medal', 0, 'tokens', 0, 'cacao', 0, 'state', public.ruta_state());
  end if;
  tp := least((c->>'time_cap')::numeric, floor((c->>'time_pts')::numeric * l.guazalo_ms / v_ms))::int; dp := v_dis * (c->>'disc_pts')::int; sc := tp + v_sty + dp;
  for i in 1..4 loop if sc >= l.medals[i] and (i < 4 or v_ms <= l.jade_ms) then md := i; end if; end loop;
  bad := public.ruta_race_track_bad(v_tr, v_ms, l.min_ms, (c->>'vmax')::numeric);
  select * into b from public.ruta_race_best x where x.user_id = uid and x.mission = r.mission and x.lv = r.lv for update;

  -- la historia avanza con cualquier nivel; el primer pago de la misión es el mismo de ruta_end y se hace una sola vez
  st := case when bad is not null or md < 2 then 1 when md = 2 then 2 else 3 end;
  isfirst := not exists (select 1 from public.ruta_progress p where p.user_id = uid and p.mission = r.mission);
  insert into public.ruta_progress as x (user_id, mission, stars) values (uid, r.mission, st)
    on conflict on constraint ruta_progress_pkey do update set stars = greatest(x.stars, excluded.stars), updated_at = now();
  if isfirst then tk := greatest(0, least(coalesce(mi.tokens, (rc->>'mission')::int, 0), 100)); end if;
  if not exists (select 1 from public.ruta_missions x where x.chapter = mi.chapter and x.active
                  and not exists (select 1 from public.ruta_progress q where q.user_id = uid and q.mission = x.id)) then
    ca := greatest(0, least(coalesce((rc->>'cacao')::int, 0), 200));
    insert into public.ruta_chapters (user_id, chapter, cacao) values (uid, mi.chapter, ca) on conflict do nothing;
    if not found then ca := 0;
    elsif ca > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (uid, ca, 'ruta', 'Ruta capítulo ' || mi.chapter); end if;
  end if;

  -- postales (no pagan) y objetivos (pago único, solo con carrera que cuadra)
  if jsonb_typeof(ruta_race_end.extra->'goals') = 'array' then select coalesce(array_agg(e.v), '{}') into gl from (select v from jsonb_array_elements_text(ruta_race_end.extra->'goals') v limit 30) e; end if;
  if jsonb_typeof(ruta_race_end.extra->'cards') = 'array' then select coalesce(array_agg(e.v), '{}') into cr from (select v from jsonb_array_elements_text(ruta_race_end.extra->'cards') v limit 30) e; end if;
  for o in select x.id from public.ruta_cards x where x.mission = r.mission and x.active and x.id = any(cr) order by x.n, x.id loop
    insert into public.ruta_cards_got (user_id, card) values (uid, o.id) on conflict do nothing;
    if found then c_new := c_new || to_jsonb(o.id); end if;
  end loop;
  if c_new <> '[]'::jsonb and not exists (select 1 from public.ruta_cards x where x.mission = r.mission and x.active and not exists (select 1 from public.ruta_cards_got q where q.user_id = uid and q.card = x.id)) then
    for o in select x.id, x.kind, x.es, x.en, x.active from public.ruta_items x where x.album = r.mission loop
      insert into public.ruta_items_got (user_id, item) values (uid, o.id) on conflict do nothing;
      if found and o.active then i_new := i_new || jsonb_build_object('id', o.id, 'kind', o.kind, 'es', o.es, 'en', o.en); end if;
    end loop;
  end if;
  if bad is null then
    for o in select x.id, x.es, x.en, x.secret, x.tokens from public.ruta_objectives x where x.mission = r.mission and x.active and x.id = any(gl) order by x.n, x.id loop
      insert into public.ruta_objectives_done (user_id, objective, tokens) values (uid, o.id, o.tokens) on conflict do nothing;
      if found then tk := tk + o.tokens; g_new := g_new || jsonb_build_object('id', o.id, 'es', o.es, 'en', o.en, 'secret', o.secret, 'tokens', o.tokens); end if;
    end loop;
    for i in 1..md loop       -- ganar oro cuenta también plata y bronce
      pay := greatest(0, least(coalesce((c->'tokens'->r.lv->>(i - 1))::int, 0), 50));
      insert into public.ruta_race_medals (user_id, mission, lv, medal, tokens) values (uid, r.mission, r.lv, i, pay) on conflict do nothing;
      if found then news := news || i; tk := tk + pay; end if;
    end loop;
    if b.user_id is null or (sc, -v_ms) > (b.score, -b.ms) then
      rec := b.user_id is not null;
      if not exists (select 1 from public.ruta_race_hidden h where h.user_id = uid) then
        select jsonb_build_object('n', count(*), 'nicks', coalesce((jsonb_agg(public.game_nick_of(z.user_id) order by z.pos) filter (where z.k <= 3)), '[]'::jsonb)) into passed
          from (select q.*, row_number() over (order by q.pos) k from public.ruta_race_list(r.mission, r.lv, 'all') q
            where q.user_id <> uid and (q.score, -q.ms) < (sc, -v_ms) and (q.score, -q.ms) > (coalesce(b.score, 0), -coalesce(b.ms, 2000000000))) z;
      end if;
      insert into public.ruta_race_best as x (user_id, mission, lv, score, ms, medal, run_id) values (uid, r.mission, r.lv, sc, v_ms, md, r.id)
        on conflict on constraint ruta_race_best_pkey do update set score = excluded.score, ms = excluded.ms, medal = greatest(x.medal, excluded.medal), run_id = excluded.run_id, at = now();
      insert into public.ruta_race_ghosts as x (user_id, mission, lv, dt, d)
        select uid, r.mission, r.lv, (v_tr->>'dt')::int, array_agg(e.v::int order by e.k) from jsonb_array_elements_text(v_tr->'d') with ordinality e(v, k)
        on conflict on constraint ruta_race_ghosts_pkey do update set dt = excluded.dt, d = excluded.d, at = now();
      -- tope de repeticiones por misión y nivel: se borran las más viejas (la marca se conserva)
      delete from public.ruta_race_ghosts g where g.mission = r.mission and g.lv = r.lv and g.user_id in (select w.user_id from public.ruta_race_ghosts w
        where w.mission = r.mission and w.lv = r.lv and w.user_id <> uid order by w.at desc offset greatest(1, least((c->>'ghost_max')::int, 1000)) - 1);
    elsif md > b.medal then
      update public.ruta_race_best x set medal = md where x.user_id = uid and x.mission = r.mission and x.lv = r.lv;
    end if;
  end if;
  if tk > 0 then insert into public.fichas_log (user_id, amount, kind, ref) values (uid, tk, 'ruta', 'Carrera ' || r.mission || ' ' || r.lv); end if;
  update public.ruta_race_runs x set status = 'ok', ended_at = now(), ranked = (bad is null), why = bad, real_ms = el, ms = v_ms, style = v_sty, disc = v_dis, score = sc, medal = md, tokens = tk where x.id = r.id;
  select * into b from public.ruta_race_best x where x.user_id = uid and x.mission = r.mission and x.lv = r.lv;
  return jsonb_build_object('ok', true, 'ranked', bad is null, 'why', bad, 'score', sc, 'parts', jsonb_build_object('time', tp, 'style', v_sty, 'disc', dp), 'ms', v_ms, 'medal', md,
    'medal_best', coalesce(b.medal, 0), 'medals_new', to_jsonb(news), 'beat_guazalo', v_ms < l.guazalo_ms, 'new_record', rec, 'best', b.score,
    'tokens', tk, 'cacao', ca, 'first', isfirst, 'goals_new', g_new, 'cards_new', c_new, 'items_new', i_new, 'passed', coalesce(passed, '{"n":0,"nicks":[]}'::jsonb),
    'rank', jsonb_build_object('week', public.ruta_race_pos(uid, r.mission, r.lv, 'week'), 'all', public.ruta_race_pos(uid, r.mission, r.lv, 'all')), 'state', public.ruta_state());
end $function$;

CREATE OR REPLACE FUNCTION public.ruta_race_start(m text, nivel text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); c jsonb := public.ruta_cfg(); mi public.ruta_missions; prev text; n1 int; rid uuid; cs int; ca int; g jsonb;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ruta' || uid::text));
  select (select count(*) from public.ruta_race_runs r where r.user_id = uid and r.started_at > now() - interval '1 minute')
       + (select count(*) from public.ruta_runs r where r.user_id = uid and r.started_at > now() - interval '1 minute') into n1;
  if n1 >= least(20, greatest(1, coalesce((c->>'rate_min')::int, 20))) then raise exception 'Muchas partidas seguidas: espera un minuto'; end if;
  select * into mi from public.ruta_missions x where x.id = ruta_race_start.m and x.active;
  if mi.id is null then raise exception 'Misión no válida'; end if;
  if mi.chapter > coalesce((c->>'chapters')::int, 1) then raise exception 'Ese capítulo todavía no está abierto'; end if;
  if not exists (select 1 from public.ruta_race_levels l where l.mission = mi.id and l.lv = ruta_race_start.nivel) then raise exception 'Nivel no válido'; end if;
  select x.id into prev from public.ruta_missions x where x.active and (x.chapter, x.n) < (mi.chapter, mi.n) order by x.chapter desc, x.n desc limit 1;
  if prev is not null and not exists (select 1 from public.ruta_progress p where p.user_id = uid and p.mission in (prev, mi.id)) then
    raise exception 'Primero termina la misión %', prev; end if;
  update public.ruta_race_runs r set status = 'left', ended_at = now() where r.user_id = uid and r.status = 'open';
  -- cofre del día: escondite al azar, solo si hoy no lo ha abierto en esta misión
  if coalesce((public.ruta_race_cfg()->'chest'->>'on')::boolean, true) and not exists (select 1 from public.ruta_chests k where k.user_id = uid and k.mission = mi.id and k.day = public.hn_today()) then
    select (a.k - 1)::int, a.v into cs, ca from public.ruta_race_spots s cross join lateral unnest(s.chest_at) with ordinality a(v, k) where s.mission = mi.id order by random() limit 1;
  end if;
  insert into public.ruta_race_runs (user_id, mission, lv, chest_spot) values (uid, mi.id, ruta_race_start.nivel, cs) returning id into rid;
  insert into public.game_profile (user_id) values (uid) on conflict do nothing;
  -- la única tirada de esta carrera; si falla, la carrera empieza igual, sin boleto dorado
  begin g := public.golden_roll(rid, 'ruta'); exception when others then raise warning 'ruta_race_start dorado: %', sqlerrm; g := '{"hit":false}'; end;
  return jsonb_build_object('run', rid, 'm', mi.id, 'nivel', ruta_race_start.nivel,
    'chest', case when cs is not null then jsonb_build_object('spot', cs, 'at', ca) end,
    'gold', case when (g->>'hit')::boolean then jsonb_build_object('spot', g->'cell', 'at', g->'at') end);
end $function$;

CREATE OR REPLACE FUNCTION public.ruta_race_state()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); c jsonb := public.ruta_race_cfg(); r jsonb := public.ruta_cfg(); ch int := coalesce((r->>'chapters')::int, 1); base jsonb;
begin
  base := jsonb_build_object('on', coalesce((r->>'on')::boolean, false), 'tokens', c->'tokens',
    'score', jsonb_build_object('time_pts', c->'time_pts', 'time_cap', c->'time_cap', 'disc_pts', c->'disc_pts'),
    'levels', (select coalesce(jsonb_object_agg(z.mission, z.j), '{}'::jsonb) from (select l.mission, jsonb_object_agg(l.lv, to_jsonb(l) - 'mission' - 'lv') j
        from public.ruta_race_levels l join public.ruta_missions m on m.id = l.mission where m.active and m.chapter <= ch group by l.mission) z),
    -- el objetivo secreto viaja sin texto hasta que se cumple
    'goals', (select coalesce(jsonb_object_agg(z.mission, z.j), '{}'::jsonb) from (select o.mission, jsonb_agg(jsonb_build_object('id', o.id, 'secret', o.secret, 'tokens', o.tokens, 'done', q.user_id is not null)
          || case when o.secret and q.user_id is null then '{}'::jsonb else jsonb_build_object('es', o.es, 'en', o.en) end order by o.n, o.id) j
        from public.ruta_objectives o join public.ruta_missions m on m.id = o.mission left join public.ruta_objectives_done q on q.objective = o.id and q.user_id = uid
        where o.active and m.active and m.chapter <= ch group by o.mission) z),
    'cards', (select coalesce(jsonb_object_agg(z.mission, z.j), '{}'::jsonb) from (select o.mission, jsonb_agg(jsonb_build_object('id', o.id, 'es', o.es, 'en', o.en, 'got', q.user_id is not null) order by o.n, o.id) j
        from public.ruta_cards o join public.ruta_missions m on m.id = o.mission left join public.ruta_cards_got q on q.card = o.id and q.user_id = uid
        where o.active and m.active and m.chapter <= ch group by o.mission) z),
    'items', (select coalesce(jsonb_agg(jsonb_build_object('id', i.id, 'kind', i.kind, 'es', i.es, 'en', i.en, 'album', i.album, 'got', q.user_id is not null) order by i.kind, i.id), '[]'::jsonb)
        from public.ruta_items i left join public.ruta_items_got q on q.item = i.id and q.user_id = uid where i.active));
  if uid is null then return base || jsonb_build_object('guest', true, 'me', '{}'::jsonb, 'chests', '[]'::jsonb, 'gold', null); end if;
  return base || jsonb_build_object('gold', public.gold_info(uid) || jsonb_build_object('open', public.gold_ok(uid)),
    'chests', (select coalesce(jsonb_agg(s.mission order by s.mission), '[]'::jsonb) from public.ruta_race_spots s join public.ruta_missions m on m.id = s.mission
      where m.active and m.chapter <= ch and s.chest_at <> '{}' and coalesce((c->'chest'->>'on')::boolean, true)
        and not exists (select 1 from public.ruta_chests k where k.user_id = uid and k.mission = s.mission and k.day = public.hn_today())),
    'me', (select coalesce(jsonb_object_agg(z.mission, z.j), '{}'::jsonb) from (select b.mission, jsonb_object_agg(b.lv,
      jsonb_build_object('score', b.score, 'ms', b.ms, 'medal', b.medal)) j from public.ruta_race_best b where b.user_id = uid group by b.mission) z));
end $function$;

CREATE OR REPLACE FUNCTION public.ruta_race_track_bad(p_t jsonb, p_ms integer, p_min integer, p_vmax numeric)
 RETURNS text
 LANGUAGE plpgsql
 IMMUTABLE
 SET search_path TO ''
AS $function$
declare d int[]; dt int; n int; i int; o int; jumps int := 0; dist float; c int;
begin
  if p_t is null or jsonb_typeof(p_t) <> 'object' then return 'sin trayectoria'; end if;
  if p_t - 'v' - 'dt' - 'd' <> '{}'::jsonb or p_t->'v' is distinct from '1'::jsonb or jsonb_typeof(p_t->'dt') is distinct from 'number' or jsonb_typeof(p_t->'d') is distinct from 'array' then return 'formato de trayectoria'; end if;
  c := jsonb_array_length(p_t->'d');
  if c > 2700 or c < 60 or c % 6 <> 0 then return 'tamaño de trayectoria'; end if;
  begin
    if exists (select 1 from jsonb_array_elements(p_t->'d') e where jsonb_typeof(e) <> 'number') then return 'formato de trayectoria'; end if;
    dt := (p_t->>'dt')::int; select array_agg(e.v::int order by e.k) into d from jsonb_array_elements_text(p_t->'d') with ordinality e(v, k);
  exception when others then return 'formato de trayectoria'; end;
  if dt not between 100 and 2000 then return 'formato de trayectoria'; end if;
  n := c / 6;
  if abs((n - 1)::bigint * dt - p_ms) > dt + 250 then return 'la duración no coincide'; end if;
  if d[1] > 500 or d[(n - 1) * 6 + 1] < 9800 then return 'el recorrido no está completo'; end if;
  for i in 0 .. n - 1 loop
    o := i * 6;
    if d[o+1] not between 0 and 10000 or abs(d[o+2]::bigint) > 200000 or abs(d[o+3]::bigint) > 200000 or abs(d[o+4]::bigint) > 200000
       or d[o+5] not between -180 and 180 or d[o+6] not between 0 and 9 then return 'valores de trayectoria'; end if;
    if i > 0 then
      dist := sqrt((d[o+2] - d[o-4])::float ^ 2 + (d[o+3] - d[o-3])::float ^ 2 + (d[o+4] - d[o-2])::float ^ 2) / 100;
      if dist > p_vmax * dt / 1000 or d[o+1] - d[o-5] > 40000.0 * dt / p_min + 100 then jumps := jumps + 1; end if;
    end if;
  end loop;
  if jumps > 12 then return 'saltos imposibles'; end if;
  return null;
end $function$;

