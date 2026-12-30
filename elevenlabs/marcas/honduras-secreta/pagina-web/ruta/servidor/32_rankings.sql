-- 32: rankings completos en todos los juegos. Solo lectura: no toca marcas, premios ni ajustes.
-- Volver atrás: antes_32.sql

-- Nombre que se muestra en un ranking: el apodo o, si no hay, uno genérico. Nunca nombre real ni correo.
create or replace function public.rank_nick(uid uuid) returns text language sql stable security definer set search_path to '' as $$
  select coalesce((select nullif(btrim(nick), '') from public.game_profile where user_id = uid),
    'Jugador ' || (100 + (('x' || substr(md5(uid::text), 1, 6))::bit(24)::int % 900))) $$;

-- Desde cuándo cuenta cada período (null = histórico)
create or replace function public.rank_since(per text) returns timestamptz language sql stable security definer set search_path to '' as $$
  select case per when 'day' then (public.hn_today()::timestamp at time zone 'America/Tegucigalpa') when 'week' then public.game_week_from() end $$;

-- Vuelo, atrapa, memoria y trivia: mejor marca por persona. El histórico incluye las partidas en Modo Reto, como ya hacían semana y hoy.
create or replace function public.rank_game(p_g text, p_per text) returns table(user_id uuid, best int, pos bigint) language sql stable security definer set search_path to '' as $$
  with s as (select public.rank_since(p_per) d),
  r as (select distinct on (x.user_id) x.user_id, x.score, x.ended_at from public.game_runs x, s
        where x.game = p_g and x.status = 'ok' and x.score > 0 and (s.d is null or x.ended_at >= s.d) order by x.user_id, x.score desc, x.ended_at),
  b as (select user_id, max(score) best, min(at) at from (
          select r.user_id, r.score, r.ended_at at from r
          union all select g.user_id, g.best, null from public.game_stats g, s where s.d is null and g.game = p_g and g.best > 0) z group by user_id)
  select b.user_id, b.best, row_number() over (order by b.best desc, b.at nulls last, b.user_id) from b $$;

-- Ruta: mejor marca por persona. p_m = lugar ('1-1') o 'total' (suma de la mejor marca de cada lugar abierto); p_lv = nivel o 'todos'
create or replace function public.rank_ruta(p_m text, p_lv text, p_per text)
returns table(user_id uuid, score bigint, ms bigint, lv text, lugares int, marcas jsonb, pos bigint) language sql stable security definer set search_path to '' as $$
  with s as (select public.rank_since(p_per) d),
  a as (select b.user_id, b.mission, b.lv, b.score, b.ms, b.at from public.ruta_race_best b, s where s.d is null
        union all select r.user_id, r.mission, r.lv, r.score, r.ms, r.ended_at from public.ruta_race_runs r, s where s.d is not null and r.ranked and r.ended_at >= s.d),
  b as (select distinct on (a.user_id, a.mission) a.* from a
        where (p_lv = 'todos' or a.lv = p_lv)
          and (a.mission = p_m or (p_m = 'total' and exists (select 1 from public.ruta_missions q where q.id = a.mission and q.active)))
          and not exists (select 1 from public.ruta_race_hidden h where h.user_id = a.user_id)
        order by a.user_id, a.mission, a.score desc, a.ms, a.at)
  select b.user_id, sum(b.score), sum(b.ms), case when p_m <> 'total' then min(b.lv) end, count(*)::int,
      jsonb_agg(jsonb_build_object('m', b.mission, 'lv', b.lv, 'best', b.score, 'ms', b.ms) order by b.mission),
      row_number() over (order by sum(b.score) desc, sum(b.ms), max(b.at), b.user_id)
    from b group by b.user_id $$;

-- ¡Cruzá!: mejor multiplicador guardado por persona, con el nivel en que lo hizo
create or replace function public.rank_cruza(p_lv text, p_per text) returns table(user_id uuid, best numeric, lv text, pos bigint) language sql stable security definer set search_path to '' as $$
  with s as (select public.rank_since(p_per) d),
  b as (select distinct on (f.user_id) f.user_id, f.mult::numeric best, f.lvl, f.ended_at from public.fichas_runs f, s
        where f.kind = 'cruza' and f.status in ('cashed','auto') and f.step > 0 and f.mult is not null
          and (p_lv = 'todos' or f.lvl = p_lv) and (s.d is null or f.ended_at >= s.d)
        order by f.user_id, f.mult desc, f.ended_at)
  select b.user_id, b.best, b.lvl, row_number() over (order by b.best desc, b.ended_at, b.user_id) from b $$;

-- ===== Lo que llama la app =====
create or replace function public.game_board(g text, per text default 'all', n int default 50) returns jsonb language plpgsql stable security definer set search_path to '' as $$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(n, 50), 50)); top jsonb; me jsonb; total int;
begin
  if g is null or g not in ('vuelo','atrapa','memoria','trivia','ruta') then raise exception 'Juego no válido'; end if;
  with l as materialized (select q.user_id, q.best, q.pos, lag(q.best) over (order by q.pos) prev from public.rank_game(g, per) q)
  select count(*), coalesce(jsonb_agg(jsonb_build_object('pos', l.pos, 'nick', public.rank_nick(l.user_id), 'av', public.game_av_of(l.user_id), 'best', l.best, 'me', l.user_id is not distinct from uid) order by l.pos) filter (where l.pos <= lim), '[]'::jsonb),
    (select jsonb_build_object('pos', x.pos, 'best', x.best, 'gap', coalesce(x.prev - x.best + 1, 0), 'nick', public.rank_nick(uid), 'av', public.game_av_of(uid)) from l x where x.user_id = uid)
    into total, top, me from l;
  return jsonb_build_object('per', per, 'top', top, 'me', me, 'total', total);
end $$;

create or replace function public.game_record(g text default 'vuelo') returns jsonb language sql stable security definer set search_path to '' as $$
  select coalesce((select jsonb_build_object('nick', public.rank_nick(q.user_id), 'av', public.game_av_of(q.user_id), 'best', q.best) from public.rank_game(g, 'all') q where q.pos = 1), jsonb_build_object('best', 0)) $$;

create or replace function public.ruta_total_board(per text default 'all', n int default 50) returns jsonb language plpgsql stable security definer set search_path to '' as $$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(n, 50), 50)); p text := case when per in ('week','day') then per else 'all' end; top jsonb; me jsonb; total int; de int;
begin
  select count(*) into de from public.ruta_missions q where q.active;
  with l as materialized (select q.*, lag(q.score) over (order by q.pos) prev from public.rank_ruta('total', 'todos', p) q)
  select count(*), coalesce(jsonb_agg(jsonb_build_object('pos', l.pos, 'nick', public.rank_nick(l.user_id), 'av', public.game_av_of(l.user_id), 'best', l.score, 'ms', l.ms, 'lugares', l.lugares, 'marcas', l.marcas, 'me', l.user_id is not distinct from uid) order by l.pos) filter (where l.pos <= lim), '[]'::jsonb),
    (select jsonb_build_object('pos', x.pos, 'best', x.score, 'ms', x.ms, 'lugares', x.lugares, 'marcas', x.marcas, 'gap', coalesce(x.prev - x.score + 1, 0), 'nick', public.rank_nick(uid), 'av', public.game_av_of(uid)) from l x where x.user_id = uid)
    into total, top, me from l;
  return jsonb_build_object('per', p, 'de', de, 'top', top, 'me', me, 'total', total);
end $$;

create or replace function public.cruza_board(nivel text default 'todos', per text default 'all', n int default 50) returns jsonb language plpgsql stable security definer set search_path to '' as $$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(n, 50), 50)); p text := case when per in ('week','day') then per else 'all' end; top jsonb; me jsonb; total int;
begin
  if nivel is null or nivel not in ('todos','facil','medio','hard') then raise exception 'Nivel no válido'; end if;
  with l as materialized (select q.*, lag(q.best) over (order by q.pos) prev from public.rank_cruza(nivel, p) q)
  select count(*), coalesce(jsonb_agg(public.fichas_badge(l.user_id) || jsonb_build_object('pos', l.pos, 'best', l.best, 'lv', l.lv, 'me', l.user_id is not distinct from uid) order by l.pos) filter (where l.pos <= lim), '[]'::jsonb),
    (select public.fichas_badge(uid) || jsonb_build_object('pos', x.pos, 'best', x.best, 'lv', x.lv, 'gap', case when x.prev is null then 0 else x.prev - x.best + 0.01 end) from l x where x.user_id = uid)
    into total, top, me from l;
  return jsonb_build_object('nivel', nivel, 'per', p, 'top', top, 'me', me, 'total', total);
end $$;

-- ruta_race_board: ahora acepta nivel 'todos' en un lugar y per 'day'; cada fila suma 'best' y 'lv'. Los capítulos (cN) siguen por el camino de antes.
create or replace function public.ruta_race_board(m text, nivel text, per text default 'week', n int default 50) returns jsonb language plpgsql stable security definer set search_path to '' as $$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(ruta_race_board.n, 50), 50)); p text := case when ruta_race_board.per in ('all','day') then ruta_race_board.per else 'week' end; top jsonb; me jsonb; tot bigint; ab jsonb;
begin
  if coalesce(m, '') !~ '^([1-9][0-9]?-[1-9][0-9]?|c[1-9][0-9]?)$' then raise exception 'Misión no válida'; end if;
  if nivel is null or nivel not in ('explorador','aventurero','leyenda','todos') then raise exception 'Nivel no válido'; end if;
  if m like 'c%' then
    p := case when p = 'all' then 'all' else 'week' end;
    select coalesce(jsonb_agg(jsonb_build_object('pos', q.pos, 'nick', public.rank_nick(q.user_id), 'av', public.game_av_of(q.user_id), 'score', q.score, 'best', q.score, 'ms', q.ms, 'me', q.user_id is not distinct from uid) order by q.pos)
        filter (where q.pos <= lim), '[]'::jsonb), count(*) into top, tot from public.ruta_race_list(m, nivel, p) q;
    if uid is not null then
      select jsonb_build_object('pos', q.pos, 'score', q.score, 'best', q.score, 'ms', q.ms) into me from public.ruta_race_list(m, nivel, p) q where q.user_id = uid;
      if me is not null then ab := nullif(public.ruta_race_pos(uid, m, nivel, p)->'above', 'null'::jsonb); end if;
    end if;
  else
    with l as materialized (select * from public.rank_ruta(m, nivel, p)), y as (select * from l where l.user_id = uid)
    select count(*), coalesce(jsonb_agg(jsonb_build_object('pos', l.pos, 'nick', public.rank_nick(l.user_id), 'av', public.game_av_of(l.user_id), 'score', l.score, 'best', l.score, 'ms', l.ms, 'lv', l.lv, 'me', l.user_id is not distinct from uid) order by l.pos) filter (where l.pos <= lim), '[]'::jsonb),
      (select jsonb_build_object('pos', y.pos, 'score', y.score, 'best', y.score, 'ms', y.ms, 'lv', y.lv, 'gap', coalesce((select a.score - y.score + 1 from l a where a.pos = y.pos - 1), 0), 'nick', public.rank_nick(uid), 'av', public.game_av_of(uid)) from y),
      (select jsonb_build_object('pos', a.pos, 'nick', public.rank_nick(a.user_id), 'av', public.game_av_of(a.user_id), 'score', a.score, 'ms', a.ms, 'gap', a.score - y.score + 1) from l a, y where a.pos = y.pos - 1)
      into tot, top, me, ab from l;
  end if;
  return jsonb_build_object('name', case when m like 'c%' then jsonb_build_object('es', 'Capítulo ' || substr(m, 2), 'en', 'Chapter ' || substr(m, 2))
      else (select jsonb_build_object('es', coalesce(s.name_es, x.es), 'en', coalesce(s.name_en, x.en)) from public.ruta_missions x left join public.ruta_race_spots s on s.mission = x.id where x.id = m) end, 'm', m, 'nivel', nivel, 'per', p, 'total', tot, 'top', top, 'me', me, 'above', ab);
end $$;

-- Las demás funciones de lectura que muestran el nombre de otra persona usan el mismo nombre seguro
do $$ declare f regprocedure; begin
  foreach f in array array['public.game_rank(text,integer)','public.fichas_badge(uuid)','public.ruta_race_pos(uuid,text,text,text)','public.ruta_ghost(text,text)']::regprocedure[] loop
    execute replace(pg_get_functiondef(f), 'public.game_nick_of(', 'public.rank_nick(');
  end loop; end $$;

-- Permisos: las internas, de nadie; las de la app, igual que las actuales (también sin cuenta)
revoke all on function public.rank_nick(uuid), public.rank_since(text), public.rank_game(text,text), public.rank_ruta(text,text,text), public.rank_cruza(text,text) from public, anon, authenticated;
revoke all on function public.ruta_total_board(text,int), public.cruza_board(text,text,int) from public;
grant execute on function public.ruta_total_board(text,int), public.cruza_board(text,text,int) to anon, authenticated;
