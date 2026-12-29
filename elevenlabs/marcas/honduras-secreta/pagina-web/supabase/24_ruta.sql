-- 24 · Ruta Catracha: progreso de la historia, recompensas y modo infinito. Se puede correr más de una vez
--      (después de 23_fotos_boletos_dorados.sql). Definiciones anteriores: ../ruta/servidor/antes_24.sql
--
-- HISTORIA (ruta_state, ruta_start, ruta_end, ruta_seen): el servidor guarda estrellas, valida cada partida y paga UNA sola vez por
--   misión y por estrella nueva. Los tokens van a fichas_log (no a points_log) para que la historia NO dé experiencia ni, por los
--   niveles, boletos del sorteo. La historia nunca da boletos ni boleto dorado.
-- INFINITO: es el juego 'ruta' de siempre (game_runs, game_stats): ranking, récord, tokens, Modo Reto y boleto dorado con las mismas reglas.
--   No entra en el desafío del día. La medalla de oro y el primer lugar semanal de 'ruta' NO dan boleto mientras ruta_cfg.boletos_juego = false.
-- INTERRUPTOR: settings 'ruta_cfg' → {"on":false,…}. Con on:false todo responde igual (para ?ruta=1), pero el estado dice on:false.
-- CAPÍTULOS NUEVOS: solo insertar filas en ruta_missions y subir "chapters" en ruta_cfg.

-- ===== Ajustes =====
insert into public.settings (key, value) values
  ('ruta_cfg', '{"on":false,"chapters":1,"mission":8,"star":4,"cacao":20,"rate_min":20,"boletos_juego":false,"reto":{"facil":{"goal":200},"medio":{"goal":450},"hard":{"goal":800}}}'),
  ('games_ruta', '{"min_s":10,"max_s":1500,"pps":14,"div":30,"max":6,"medals":[150,400,900],"ch":300}')
on conflict (key) do nothing;

-- ===== Tablas =====
create table if not exists public.ruta_missions (
  id text primary key check (id ~ '^[1-9][0-9]?-[1-9][0-9]?$'),
  chapter int not null check (chapter between 1 and 99), n int not null check (n between 1 and 99),
  es text not null, en text not null,
  min_s int not null default 30 check (min_s >= 5),      -- menos de esto no se puede haber terminado
  max_s int not null default 2700 check (max_s > min_s), -- partida abierta como máximo (con pausas)
  pps numeric not null default 25 check (pps > 0),       -- puntaje máximo por segundo
  tokens int check (tokens between 0 and 100), star_tokens int check (star_tokens between 0 and 100), -- vacío = lo que diga ruta_cfg
  active boolean not null default true,
  unique (chapter, n), check (id = chapter || '-' || n)
);
insert into public.ruta_missions (id, chapter, n, es, en, min_s) values
  ('1-1', 1, 1, 'Noche de feria', 'Fair Night', 30),
  ('1-2', 1, 2, '¡Tiburón!', 'Shark!', 30),
  ('1-3', 1, 3, 'El cielo roto', 'The Broken Sky', 30),
  ('1-4', 1, 4, 'Pasitos al mar', 'Little Steps to the Sea', 30),
  ('1-5', 1, 5, 'La Chatarra', 'The Junk Machine', 60)
on conflict (id) do nothing;

create table if not exists public.ruta_runs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  mission text not null references public.ruta_missions(id),
  started_at timestamptz not null default now(), ended_at timestamptz,
  status text not null default 'open' check (status in ('open','won','lost','rejected','left')),
  stars int not null default 0 check (stars between 0 and 3), score int not null default 0,
  tokens int not null default 0, stats jsonb not null default '{}', why text
);
create index if not exists ruta_runs_user_idx on public.ruta_runs (user_id, started_at desc);
create index if not exists ruta_runs_mission_idx on public.ruta_runs (mission);
create table if not exists public.ruta_progress (
  user_id uuid not null references public.profiles(id) on delete cascade,
  mission text not null references public.ruta_missions(id),
  stars int not null check (stars between 1 and 3), best int not null default 0,
  first_at timestamptz not null default now(), updated_at timestamptz not null default now(),
  primary key (user_id, mission)
);
create index if not exists ruta_progress_mission_idx on public.ruta_progress (mission);
create table if not exists public.ruta_chapters (     -- capítulos completados = pedazos del Corazón; una fila = un solo pago de cacao
  user_id uuid not null references public.profiles(id) on delete cascade,
  chapter int not null, cacao int not null default 0, done_at timestamptz not null default now(),
  primary key (user_id, chapter)
);
create table if not exists public.ruta_cines (
  user_id uuid not null references public.profiles(id) on delete cascade,
  cine text not null check (cine ~ '^c[1-9][0-9]?_[a-z0-9_]{1,30}$'), seen_at timestamptz not null default now(),
  primary key (user_id, cine)
);

do $$ declare t text; begin
  foreach t in array array['ruta_missions','ruta_runs','ruta_progress','ruta_chapters','ruta_cines'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on public.%I from anon, authenticated, public', t);
    execute format('grant select on public.%I to authenticated', t);
    execute format('drop policy if exists "ruta leer" on public.%I', t);
    execute format('create policy "ruta leer" on public.%I for select to authenticated using (%s)', t,
      case when t = 'ruta_missions' then 'true' else 'user_id = (select auth.uid()) or (select public.is_admin())' end);
  end loop;
end $$;

-- ===== Listas permitidas: se agrega un valor sin quitar ninguno =====
do $$ declare x record; d text; begin
  for x in select * from (values
      ('game_runs','game_runs_game_check','trivia','ruta'), ('fichas_runs','fichas_runs_game_check','trivia','ruta'),
      ('golden_rolls','golden_rolls_kind_check','caja','ruta'), ('fichas_log','fichas_log_kind_check','cambio','ruta'),
      ('cacao_log','cacao_log_kind_check','cambio','ruta')) v(t, c, old, new) loop
    select pg_get_constraintdef(oid) into d from pg_constraint where conname = x.c and conrelid = ('public.' || x.t)::regclass;
    if d is null then raise exception 'Falta %', x.c; end if;
    continue when position(quote_literal(x.new) in d) > 0;
    if position(quote_literal(x.old) || '::text' in d) = 0 then raise exception 'No se reconoce %', x.c; end if;
    d := replace(d, quote_literal(x.old) || '::text', quote_literal(x.old) || '::text, ' || quote_literal(x.new) || '::text');
    execute format('alter table public.%I drop constraint %I, add constraint %I %s', x.t, x.c, x.c, d);
  end loop;
end $$;

-- ===== Funciones de juegos que ya existían: se agrega 'ruta' con cambios puntuales sobre la versión viva =====
do $$ declare x record; d text; begin
  for x in select * from (values
    ('game_cfg()', 1, $a$'trivia', public.setting_json('games_trivia', '{}'))$a$, $b$'trivia', public.setting_json('games_trivia', '{}'), 'ruta', public.setting_json('games_ruta', '{}'))$b$),
    ('game_start(text)', 1, $a$'memoria','trivia')$a$, $b$'memoria','trivia','ruta')$b$),
    ('game_board(text,text,integer)', 1, $a$'memoria','trivia')$a$, $b$'memoria','trivia','ruta')$b$),
    ('game_end(uuid,integer,integer)', 1, $a$when 'trivia' then st.lvl + greatest(1, floor(dur / 15)::int) else$a$, $b$when 'trivia' then st.lvl + greatest(1, floor(dur / 15)::int) when 'ruta' then least(11, 1 + floor(dur / 25)::int) else$b$),
    ('game_end(uuid,integer,integer)', 2, $a$if med = 3 and st.medal < 3 and public$a$, $b$if med = 3 and st.medal < 3 and (r.game <> 'ruta' or public.ruta_tickets()) and public$b$),
    ('golden_roll(uuid,text)', 1, $a$'trivia','cruza')$a$, $b$'trivia','cruza','ruta')$b$),
    ('golden_roll(uuid,text)', 2, $a$g in ('vuelo','atrapa') then at$a$, $b$g in ('vuelo','atrapa','ruta') then at$b$),
    ('reto_start(text,text,integer)', 1, $a$'memoria','trivia')$a$, $b$'memoria','trivia','ruta')$b$),
    ('reto_start(text,text,integer)', 2, $a$gc := rc->'games'->g->tier;$a$, $b$gc := case when g = 'ruta' then public.ruta_cfg()->'reto'->tier else rc->'games'->g->tier end;$b$),
    ('reto_end(uuid,integer,integer)', 1, $a$elsif r.game = 'vuelo' then$a$, $b$elsif r.game in ('vuelo','ruta') then$b$),
    ('game_admin()', 1, $a$'trivia', public.game_rank('trivia', 10))$a$, $b$'trivia', public.game_rank('trivia', 10), 'ruta', public.game_rank('ruta', 10))$b$),
    ('game_admin_reset_week()', 1, $a$array['vuelo','atrapa','memoria','trivia'] loop$a$, $b$array['vuelo','atrapa','memoria','trivia'] || case when public.ruta_tickets() then array['ruta'] else '{}'::text[] end loop$b$)
  ) v(f, i, a, b) order by f, i loop
    d := pg_get_functiondef(('public.' || x.f)::regprocedure);
    continue when position(x.b in d) > 0;
    if (length(d) - length(replace(d, x.a, ''))) / length(x.a) <> 1 then raise exception 'No se reconoce % (%)', x.f, x.i; end if;
    execute replace(d, x.a, x.b);
  end loop;
end $$;

-- ===== Ayudantes =====
create or replace function public.ruta_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select '{"on":false,"chapters":1,"mission":8,"star":4,"cacao":20,"rate_min":20,"boletos_juego":false}'::jsonb || coalesce(public.setting_json('ruta_cfg', null), '{}'::jsonb) $$;
create or replace function public.ruta_tickets() returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((public.ruta_cfg()->>'boletos_juego')::boolean, false) $$;

-- Estado de la historia. Sin cuenta: {guest:true,…}
create or replace function public.ruta_state() returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.ruta_cfg(); ch int := greatest(1, coalesce((c->>'chapters')::int, 1)); op int; base jsonb;
begin
  base := jsonb_build_object('on', coalesce((c->>'on')::boolean, false), 'chapters', ch, 'reto', c->'reto',
    'pay', jsonb_build_object('mission', c->'mission', 'star', c->'star', 'cacao', c->'cacao'),
    'missions', (select coalesce(jsonb_agg(jsonb_build_object('id', m.id, 'es', m.es, 'en', m.en, 'min_s', m.min_s) order by m.chapter, m.n), '[]'::jsonb)
      from public.ruta_missions m where m.active and m.chapter <= ch));
  if uid is null then
    return base || jsonb_build_object('guest', true, 'chapter_open', 1, 'stars', '{}'::jsonb, 'pieces', '[]'::jsonb, 'best_inf', 0, 'seen', '[]'::jsonb);
  end if;
  -- se abre el capítulo siguiente al último completado sin saltos, hasta donde esté publicado
  select least(ch, coalesce(min(g), ch)) into op from generate_series(1, ch) g
    where not exists (select 1 from public.ruta_chapters k where k.user_id = uid and k.chapter = g);
  return base || jsonb_build_object('chapter_open', op,
    'stars', coalesce((select jsonb_object_agg(p.mission, p.stars) from public.ruta_progress p where p.user_id = uid), '{}'::jsonb),
    'pieces', coalesce((select jsonb_agg(k.chapter order by k.chapter) from public.ruta_chapters k where k.user_id = uid), '[]'::jsonb),
    'best_inf', coalesce((select s.best from public.game_stats s where s.user_id = uid and s.game = 'ruta'), 0),
    'seen', coalesce((select jsonb_agg(v.cine order by v.seen_at, v.cine) from public.ruta_cines v where v.user_id = uid), '[]'::jsonb),
    'tokens', public.tokens_of(uid), 'cacao', public.cacao_of(uid));
end $$;

create or replace function public.ruta_start(m text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.ruta_cfg(); mi public.ruta_missions; prev text; n1 int; rid uuid; lim int := greatest(1, coalesce((c->>'rate_min')::int, 20));
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ruta' || uid::text));
  select (select count(*) from public.ruta_runs r where r.user_id = uid and r.started_at > now() - interval '1 minute')
       + (select count(*) from public.game_runs g where g.user_id = uid and g.game = 'ruta' and g.started_at > now() - interval '1 minute') into n1;
  if n1 >= lim then raise exception 'Muchas partidas seguidas: espera un minuto'; end if;
  if m = 'inf' then return public.game_start('ruta'); end if;
  select * into mi from public.ruta_missions x where x.id = m and x.active;
  if mi.id is null then raise exception 'Misión no válida'; end if;
  if mi.chapter > coalesce((c->>'chapters')::int, 1) then raise exception 'Ese capítulo todavía no está abierto'; end if;
  -- orden: la misión anterior (del mismo capítulo o la última del capítulo anterior) tiene que estar terminada
  select x.id into prev from public.ruta_missions x where x.active and (x.chapter, x.n) < (mi.chapter, mi.n) order by x.chapter desc, x.n desc limit 1;
  if prev is not null and not exists (select 1 from public.ruta_progress p where p.user_id = uid and p.mission = prev)
     and not exists (select 1 from public.ruta_progress p where p.user_id = uid and p.mission = mi.id) then
    raise exception 'Primero termina la misión %', prev;
  end if;
  update public.ruta_runs r set status = 'left', ended_at = now() where r.user_id = uid and r.status = 'open';
  insert into public.ruta_runs (user_id, mission) values (uid, mi.id) returning id into rid;
  return jsonb_build_object('run', rid, 'm', mi.id, 'min_s', mi.min_s);
end $$;

create or replace function public.ruta_end(run uuid, ok boolean, stars integer, score integer, stats jsonb default '{}') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); v_win boolean := coalesce(ruta_end.ok, false); v_st int := ruta_end.stars; v_sc int := ruta_end.score;
  v_js jsonb := case when jsonb_typeof(ruta_end.stats) = 'object' and octet_length(ruta_end.stats::text) <= 4000 then ruta_end.stats else '{}'::jsonb end;
  c jsonb := public.ruta_cfg(); r public.ruta_runs; mi public.ruta_missions; p public.ruta_progress; dur numeric; why text; tk int := 0; ca int := 0; g jsonb; isfirst boolean := false; rec boolean := false; lv int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ruta' || uid::text));
  select * into r from public.ruta_runs x where x.id = ruta_end.run and x.user_id = uid for update;
  if r.id is null then
    -- modo infinito: la partida vive en game_runs; game_end valida dueño, puntaje y entrega única
    if not exists (select 1 from public.game_runs x where x.id = ruta_end.run and x.user_id = uid and x.game = 'ruta') then raise exception 'Partida no válida'; end if;
    if exists (select 1 from public.fichas_runs x where x.game_run = ruta_end.run) then raise exception 'Esta partida es un reto: termina con reto_end'; end if;
    lv := case when jsonb_typeof(v_js->'lvl') = 'number' then greatest(0, least(11, (v_js->>'lvl')::numeric))::int else 0 end;
    g := public.game_end(ruta_end.run, v_sc, lv);
    return g || jsonb_build_object('stars', 0, 'first', false, 'tokens', coalesce((g->>'coins')::int, 0) + coalesce((g->>'bonus')::int, 0), 'new_record', coalesce((g->>'new_record')::boolean, false),
      'rank', g->'rank', 'state', public.ruta_state());
  end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  select * into mi from public.ruta_missions x where x.id = r.mission;
  select * into p from public.ruta_progress x where x.user_id = uid and x.mission = r.mission for update;
  dur := extract(epoch from now() - r.started_at);
  why := case when v_sc is null or v_sc < 0 or v_sc > mi.pps * dur + 50 then 'Puntaje imposible para el tiempo jugado'
    when dur > mi.max_s then 'La partida estuvo abierta demasiado tiempo'
    when v_win and dur < mi.min_s then 'La misión terminó demasiado rápido'
    when v_win and (v_st is null or v_st not between 1 and 3) then 'Estrellas no válidas' end;
  if why is not null then
    update public.ruta_runs x set status = 'rejected', ended_at = now(), score = greatest(0, least(coalesce(v_sc, 0), 1000000)), stats = v_js, why = w.t
      from (select why as t) w where x.id = r.id;
    return jsonb_build_object('ok', false, 'error', why, 'stars', 0, 'first', false, 'tokens', 0, 'cacao', 0, 'new_record', false, 'rank', null, 'state', public.ruta_state());
  end if;
  if v_win then
    isfirst := p.mission is null;
    rec := not isfirst and v_sc > p.best;
    -- una sola vez por misión y una sola vez por cada estrella nueva (la primera estrella es terminarla)
    tk := case when isfirst then coalesce(mi.tokens, (c->>'mission')::int, 0) else 0 end
        + greatest(0, v_st - greatest(1, coalesce(p.stars, 1))) * coalesce(mi.star_tokens, (c->>'star')::int, 0);
    tk := greatest(0, least(tk, 300));
    insert into public.ruta_progress as x (user_id, mission, stars, best) values (uid, r.mission, v_st, v_sc)
      on conflict on constraint ruta_progress_pkey do update set stars = greatest(x.stars, excluded.stars), best = greatest(x.best, excluded.best), updated_at = now();
    if tk > 0 then insert into public.fichas_log (user_id, amount, kind, ref) values (uid, tk, 'ruta', 'Ruta ' || r.mission); end if;
    -- capítulo completo por primera vez
    if not exists (select 1 from public.ruta_missions x where x.chapter = mi.chapter and x.active
                    and not exists (select 1 from public.ruta_progress q where q.user_id = uid and q.mission = x.id)) then
      ca := greatest(0, least(coalesce((c->>'cacao')::int, 0), 200));
      insert into public.ruta_chapters (user_id, chapter, cacao) values (uid, mi.chapter, ca) on conflict do nothing;
      if not found then ca := 0;
      elsif ca > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (uid, ca, 'ruta', 'Ruta capítulo ' || mi.chapter); end if;
    end if;
  end if;
  update public.ruta_runs x set status = case when v_win then 'won' else 'lost' end, ended_at = now(), stars = case when v_win then v_st else 0 end,
    score = v_sc, tokens = tk, stats = v_js where x.id = r.id;
  return jsonb_build_object('ok', true, 'win', v_win, 'stars', greatest(coalesce(p.stars, 0), case when v_win then v_st else 0 end), 'stars_now', case when v_win then v_st else 0 end,
    'first', isfirst, 'tokens', tk, 'cacao', ca, 'new_record', rec, 'rank', null, 'state', public.ruta_state());
end $$;

create or replace function public.ruta_seen(id text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if ruta_seen.id is null or ruta_seen.id !~ '^c[1-9][0-9]?_[a-z0-9_]{1,30}$' then raise exception 'Escena no válida'; end if;
  if (select count(*) from public.ruta_cines v where v.user_id = uid) < 200 then
    insert into public.ruta_cines (user_id, cine) values (uid, ruta_seen.id) on conflict do nothing;
  end if;
  return jsonb_build_object('ok', true, 'seen', (select coalesce(jsonb_agg(v.cine order by v.seen_at, v.cine), '[]'::jsonb) from public.ruta_cines v where v.user_id = uid));
end $$;

-- ===== Panel =====
create or replace function public.ruta_admin() returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('cfg', public.ruta_cfg(), 'max_chapter', (select max(m.chapter) from public.ruta_missions m where m.active),
    'players', (select count(distinct r.user_id) from public.ruta_runs r), 'done', (select coalesce(jsonb_object_agg(k.chapter, k.c), '{}'::jsonb) from (select chapter, count(*) c from public.ruta_chapters group by chapter) k),
    'tokens', (select coalesce(sum(r.tokens), 0) from public.ruta_runs r), 'cacao', (select coalesce(sum(k.cacao), 0) from public.ruta_chapters k),
    'inf', (select jsonb_build_object('plays', count(*), 'players', count(distinct g.user_id), 'best', coalesce(max(g.score), 0)) from public.game_runs g where g.game = 'ruta' and g.status = 'ok'),
    'missions', (select coalesce(jsonb_agg(jsonb_build_object('id', m.id, 'es', m.es, 'min_s', m.min_s,
        'tried', (select count(distinct r.user_id) from public.ruta_runs r where r.mission = m.id), 'runs', (select count(*) from public.ruta_runs r where r.mission = m.id),
        'rejected', (select count(*) from public.ruta_runs r where r.mission = m.id and r.status = 'rejected'),
        'done', (select count(*) from public.ruta_progress p where p.mission = m.id), 'stars3', (select count(*) from public.ruta_progress p where p.mission = m.id and p.stars = 3)) order by m.chapter, m.n), '[]'::jsonb)
      from public.ruta_missions m where m.active));
end $$;

create or replace function public.ruta_admin_save(cfg jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare k text; mx int; c jsonb;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if jsonb_typeof(cfg) is distinct from 'object' then raise exception 'Ajustes no válidos'; end if;
  -- solo claves conocidas; lo que no venga se queda como está
  select public.ruta_cfg() || coalesce(jsonb_object_agg(e.key, e.value), '{}'::jsonb) into c from jsonb_each(cfg) e
    where e.key in ('on','chapters','mission','star','cacao','rate_min','boletos_juego','reto') and e.value <> 'null'::jsonb;
  select max(m.chapter) into mx from public.ruta_missions m where m.active;
  if jsonb_typeof(c->'on') <> 'boolean' or jsonb_typeof(c->'boletos_juego') <> 'boolean' then raise exception 'Interruptor no válido'; end if;
  if (c->>'chapters')::int not between 1 and mx then raise exception 'Capítulos abiertos: entre 1 y % (los que ya tienen misiones)', mx; end if;
  if (c->>'mission')::int not between 0 and 100 or (c->>'star')::int not between 0 and 100 then raise exception 'Tokens entre 0 y 100'; end if;
  if (c->>'cacao')::int not between 0 and 200 then raise exception 'Cacao por capítulo entre 0 y 200'; end if;
  if (c->>'rate_min')::int not between 1 and 60 then raise exception 'Partidas por minuto entre 1 y 60'; end if;
  foreach k in array array['facil','medio','hard'] loop
    if coalesce((c->'reto'->k->>'goal')::int, 0) not between 1 and 100000 then raise exception 'Meta del reto % no válida', k; end if;
  end loop;
  insert into public.settings (key, value) values ('ruta_cfg', c::text) on conflict (key) do update set value = excluded.value;
  return public.ruta_admin();
end $$;

-- ===== Permisos =====
revoke all on function public.ruta_cfg(), public.ruta_tickets(), public.ruta_state(), public.ruta_start(text), public.ruta_end(uuid, boolean, integer, integer, jsonb),
  public.ruta_seen(text), public.ruta_admin(), public.ruta_admin_save(jsonb) from public, anon, authenticated;
grant execute on function public.ruta_state() to anon, authenticated;
grant execute on function public.ruta_start(text), public.ruta_end(uuid, boolean, integer, integer, jsonb), public.ruta_seen(text), public.ruta_admin(), public.ruta_admin_save(jsonb) to authenticated;
