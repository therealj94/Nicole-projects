-- Deshace 33_vuelo_invitado.sql. Los récords de Vuelo ya copiados a game_stats se quedan.
CREATE OR REPLACE FUNCTION public.rank_game(p_g text, p_per text)
 RETURNS TABLE(user_id uuid, best integer, pos bigint)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  with s as (select public.rank_since(p_per) d),
  r as (select distinct on (x.user_id) x.user_id, x.score, x.ended_at from public.game_runs x, s
        where x.game = p_g and x.status = 'ok' and x.score > 0 and (s.d is null or x.ended_at >= s.d) order by x.user_id, x.score desc, x.ended_at),
  b as (select user_id, max(score) best, min(at) at from (
          select r.user_id, r.score, r.ended_at at from r
          union all select g.user_id, g.best, null from public.game_stats g, s where s.d is null and g.game = p_g and g.best > 0) z group by user_id)
  select b.user_id, b.best, row_number() over (order by b.best desc, b.at nulls last, b.user_id) from b $function$;

drop function if exists public.guest_start(text);
drop function if exists public.guest_end(uuid,int,int);
drop function if exists public.guest_claim(uuid);
drop function if exists public.guest_pos(int,text);
drop table if exists public.guest_runs;
