-- Definiciones anteriores a 32_rankings.sql. Correr este archivo deja todo como estaba.
CREATE OR REPLACE FUNCTION public.fichas_badge(uid uuid)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  select jsonb_build_object('nick', public.game_nick_of(uid), 'av', public.game_av_of(uid),
    'title', (select case when exists (select 1 from public.fichas_inv v where v.user_id = uid and v.item_id = w.title) then w.title end from public.fichas_wallet w where w.user_id = uid),
    'frame', (select case when exists (select 1 from public.fichas_inv v where v.user_id = uid and v.item_id = w.frame) then w.frame end from public.fichas_wallet w where w.user_id = uid),
    'trophy', exists (select 1 from public.fichas_inv v where v.user_id = uid and v.item_id = 'trofeo')) $function$;

CREATE OR REPLACE FUNCTION public.game_board(g text, per text DEFAULT 'all'::text, n integer DEFAULT 50)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(n, 50), 50)); top jsonb; me jsonb; mybest int; pos int; nextb int; total int;
  since timestamptz := case when per = 'day' then (public.hn_today()::timestamp at time zone 'America/Tegucigalpa') when per = 'week' then public.game_week_from() else null end;
begin
  if g not in ('vuelo','atrapa','memoria','trivia','ruta') then raise exception 'Juego no válido'; end if;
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

CREATE OR REPLACE FUNCTION public.game_rank(g text, n integer DEFAULT 10)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  select coalesce(jsonb_agg(x order by x.best desc, x.at), '[]'::jsonb) from (
    select public.game_nick_of(user_id) as nick, max(score) as best, min(ended_at) as at, (user_id = auth.uid()) as me
    from public.game_runs where game = g and status = 'ok' and ended_at >= public.game_week_from()
    group by user_id order by max(score) desc, min(ended_at) limit greatest(1, least(coalesce(n, 10), 50))) x
$function$;

CREATE OR REPLACE FUNCTION public.game_record(g text DEFAULT 'vuelo'::text)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  select coalesce((select jsonb_build_object('nick', public.game_nick_of(s.user_id), 'av', public.game_av_of(s.user_id), 'best', s.best)
    from public.game_stats s where s.game = g and s.best > 0 order by s.best desc, s.plays limit 1), jsonb_build_object('best', 0)) $function$;

CREATE OR REPLACE FUNCTION public.ruta_ghost(m text, nivel text)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); l public.ruta_race_levels; b public.ruta_race_best; riv jsonb; mine jsonb;
begin
  select * into l from public.ruta_race_levels x where x.mission = ruta_ghost.m and x.lv = ruta_ghost.nivel;
  if l.mission is null then raise exception 'Misión o nivel no válido'; end if;
  if uid is not null then select * into b from public.ruta_race_best x where x.user_id = uid and x.mission = l.mission and x.lv = l.lv; end if;
  if b.user_id is not null then
    select jsonb_build_object('kind', 'player', 'nick', public.game_nick_of(o.user_id), 'av', public.game_av_of(o.user_id), 'score', o.score, 'ms', o.ms, 'track', jsonb_build_object('v', 1, 'dt', g.dt, 'd', to_jsonb(g.d))) into riv
      from public.ruta_race_best o join public.ruta_race_ghosts g on g.user_id = o.user_id and g.mission = o.mission and g.lv = o.lv
      where o.mission = l.mission and o.lv = l.lv and o.user_id <> uid and (o.score, -o.ms) > (b.score, -b.ms)
        and not exists (select 1 from public.ruta_race_hidden h where h.user_id = o.user_id)
      order by o.score, o.ms desc limit 1;
    select jsonb_build_object('score', b.score, 'ms', b.ms, 'track', (select jsonb_build_object('v', 1, 'dt', g.dt, 'd', to_jsonb(g.d)) from public.ruta_race_ghosts g
      where g.user_id = uid and g.mission = l.mission and g.lv = l.lv)) into mine;
  end if;
  return jsonb_build_object('rival', coalesce(riv, jsonb_build_object('kind', 'guazalo', 'ms', l.guazalo_ms)), 'mine', mine, 'guazalo_ms', l.guazalo_ms);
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
  return jsonb_build_object('name', case when m like 'c%' then jsonb_build_object('es', 'Capítulo ' || substr(m, 2), 'en', 'Chapter ' || substr(m, 2))
      else (select jsonb_build_object('es', coalesce(s.name_es, x.es), 'en', coalesce(s.name_en, x.en)) from public.ruta_missions x left join public.ruta_race_spots s on s.mission = x.id where x.id = m) end, 'm', m, 'nivel', nivel, 'per', p, 'total', tot, 'top', top, 'me', me, 'above', nullif(pos->'above', 'null'::jsonb));
end $function$;

CREATE OR REPLACE FUNCTION public.ruta_race_pos(p_uid uuid, p_m text, p_lv text, p_per text)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  with l as materialized (select * from public.ruta_race_list(p_m, p_lv, p_per)), me as (select * from l where l.user_id = p_uid)
  select jsonb_build_object('pos', (select me.pos from me), 'total', (select count(*) from l),
    'above', (select jsonb_build_object('pos', a.pos, 'nick', public.game_nick_of(a.user_id), 'av', public.game_av_of(a.user_id), 'score', a.score, 'ms', a.ms, 'gap', a.score - me.score + 1)
      from l a, me where a.pos = me.pos - 1)) $function$;

drop function if exists public.ruta_total_board(text,int);
drop function if exists public.cruza_board(text,text,int);
drop function if exists public.rank_ruta(text,text,text);
drop function if exists public.rank_game(text,text);
drop function if exists public.rank_cruza(text,text);
drop function if exists public.rank_since(text);
drop function if exists public.rank_nick(uuid);
