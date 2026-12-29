-- Deshace 3_corte_ranking.sql: vuelven las marcas del recorrido anterior y las del juego nuevo quedan guardadas aparte (tanda 'despues').
do $$ begin
  if not exists (select 1 from public.ruta_viejo_runs where tanda = 'antes') then raise exception 'No hay corte que deshacer'; end if;
  delete from public.ruta_viejo_best where tanda = 'despues'; delete from public.ruta_viejo_ghosts where tanda = 'despues'; delete from public.ruta_viejo_runs where tanda = 'despues';
  insert into public.ruta_viejo_best   select 'despues', b.* from public.ruta_race_best b   where b.mission = '1-1';
  insert into public.ruta_viejo_ghosts select 'despues', g.* from public.ruta_race_ghosts g where g.mission = '1-1';
  insert into public.ruta_viejo_runs   select 'despues', r.id from public.ruta_race_runs r where r.mission = '1-1' and r.ranked;
  delete from public.ruta_race_ghosts where mission = '1-1'; delete from public.ruta_race_best where mission = '1-1';
  update public.ruta_race_runs set ranked = false, why = 'recorrido nuevo' where mission = '1-1' and ranked;
  update public.ruta_race_runs set status = 'left', ended_at = now() where mission = '1-1' and status = 'open';
  insert into public.ruta_race_best (user_id, mission, lv, score, ms, medal, run_id, at) select user_id, mission, lv, score, ms, medal, run_id, at from public.ruta_viejo_best where tanda = 'antes';
  insert into public.ruta_race_ghosts (user_id, mission, lv, dt, d, at) select user_id, mission, lv, dt, d, at from public.ruta_viejo_ghosts where tanda = 'antes';
  update public.ruta_race_runs r set ranked = true, why = null from public.ruta_viejo_runs v where v.tanda = 'antes' and v.id = r.id;
  delete from public.ruta_viejo_best where tanda = 'antes'; delete from public.ruta_viejo_ghosts where tanda = 'antes'; delete from public.ruta_viejo_runs where tanda = 'antes';
end $$;
