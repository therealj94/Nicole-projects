-- LANZAMIENTO 4 · Ranking de Oak Ridge en cero: las marcas y repeticiones del recorrido anterior (?ruta=2) se guardan aparte, no se borran.
-- APLICADA el 29 de diciembre de 2026 a las 22:28 UTC. Se corre UNA sola vez, con permiso de la dueña (LANZAMIENTO.md). Se deshace con volver_4.sql.
-- Nadie pierde tokens, cacao, medallas pagadas, objetivos ni postales.
create table if not exists public.ruta_viejo_best   (tanda text not null, like public.ruta_race_best,   primary key (tanda, user_id, mission, lv), foreign key (user_id) references public.profiles(id) on delete cascade);
create table if not exists public.ruta_viejo_ghosts (tanda text not null, like public.ruta_race_ghosts, primary key (tanda, user_id, mission, lv), foreign key (user_id) references public.profiles(id) on delete cascade);
create table if not exists public.ruta_viejo_runs   (tanda text not null, id uuid not null references public.ruta_race_runs(id) on delete cascade, primary key (tanda, id));
alter table public.ruta_viejo_best enable row level security; alter table public.ruta_viejo_ghosts enable row level security; alter table public.ruta_viejo_runs enable row level security;
revoke all on public.ruta_viejo_best, public.ruta_viejo_ghosts, public.ruta_viejo_runs from public, anon, authenticated;   -- solo se miran desde el servidor
-- Solo toca lo anterior al lanzamiento (29 dic 2026): las marcas hechas con el juego nuevo se quedan.
do $$ declare c timestamptz := '2026-12-29 20:00+00'; begin
  if exists (select 1 from public.ruta_viejo_runs where tanda = 'antes') then raise exception 'El corte ya se hizo: no se repite, porque quitaría marcas del juego nuevo'; end if;
  insert into public.ruta_viejo_best   select 'antes', b.* from public.ruta_race_best b   where b.mission = '1-1' and b.at < c;
  insert into public.ruta_viejo_ghosts select 'antes', g.* from public.ruta_race_ghosts g where g.mission = '1-1' and g.at < c;
  insert into public.ruta_viejo_runs   select 'antes', r.id from public.ruta_race_runs r where r.mission = '1-1' and r.ranked and r.started_at < c;
  delete from public.ruta_race_ghosts where mission = '1-1' and at < c;
  delete from public.ruta_race_best   where mission = '1-1' and at < c;
  update public.ruta_race_runs set ranked = false, why = 'recorrido anterior' where mission = '1-1' and ranked and started_at < c;
  update public.ruta_race_runs set status = 'left', ended_at = now() where mission = '1-1' and status = 'open' and started_at < c;   -- a medias con el recorrido viejo
end $$;
