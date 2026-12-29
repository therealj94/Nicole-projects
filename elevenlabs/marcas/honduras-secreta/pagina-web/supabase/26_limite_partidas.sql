-- Máximo 20 partidas por minuto y persona (protege los boletos dorados)
CREATE OR REPLACE FUNCTION public.game_start(g text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); d date := public.hn_today(); plays int; last timestamptz; rid uuid; pz boolean;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if g not in ('vuelo','atrapa','memoria','trivia','ruta') then raise exception 'Juego no válido'; end if;
  if coalesce((select value from public.settings where key = 'games_on'), 'true') = 'false' then raise exception 'La sala de juegos está cerrada'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  select max(started_at) into last from public.game_runs where user_id = uid;
  if last is not null and now() - last < interval '800 milliseconds' then raise exception 'Más despacio'; end if;
  if (select count(*) from public.game_runs where user_id = uid and started_at > now() - interval '1 minute') >= 20 then raise exception 'Más despacio: espera un momento'; end if;
  -- fichas viejas sin terminar ya no sirven
  update public.game_runs set status = 'rejected', ended_at = now() where user_id = uid and status = 'open' and started_at < now() - interval '15 minutes';
  select count(*) into plays from public.game_runs where user_id = uid and day = d and status = 'ok' and coins > 0;
  pz := public.setting_int('games_daily_plays', 0) <= 0 or plays < public.setting_int('games_daily_plays', 0);
  insert into public.game_runs (user_id, game, prize, day) values (uid, g, pz, d) returning id into rid;
  insert into public.game_profile (user_id) values (uid) on conflict do nothing;
  return jsonb_build_object('run', rid, 'started_at', now(), 'prize', pz,
    'plays_left', case when public.setting_int('games_daily_plays', 0) > 0 then greatest(0, public.setting_int('games_daily_plays', 0) - plays) end);
end $function$;
