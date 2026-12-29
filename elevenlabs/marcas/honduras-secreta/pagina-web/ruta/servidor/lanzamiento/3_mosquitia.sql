-- LANZAMIENTO 3 · La Mosquitia (?ruta=5) como misión propia: 3-1, capítulo 3.
-- NO ESTÁ APLICADA. Va después de 2_copan.sql, con permiso de la dueña (LANZAMIENTO.md). Solo datos; se puede repetir. Se deshace con volver_3.sql.
-- Queda cerrada hasta poner "Capítulos abiertos" en 3 en el panel. Mismas reglas de boleto, cacao, cofre y tokens que los otros lugares.
-- SEGURO: tiempos, medallas y segundos de los escondites son ESTIMADOS (el recorrido todavía no se puede jugar). Quitar este bloque solo cuando estén medidos.
do $$ begin raise exception 'La Mosquitia todavía no está medida: no se aplica'; end $$;
-- FIN DEL SEGURO
insert into public.ruta_missions (id, chapter, n, es, en, min_s) values ('3-1', 3, 1, 'El que repite', 'The One Who Repeats', 60)
  on conflict (id) do update set es=excluded.es, en=excluded.en, min_s=excluded.min_s, active=true;
-- guazalo_ms es aquí el tiempo de referencia del puntaje: en este lugar no hay a quién alcanzar.
insert into public.ruta_race_levels (mission, lv, guazalo_ms, jade_ms, medals, style_max, disc_max, min_ms, max_ms) values
  ('3-1','explorador',140000,116000,'{0,8400,9700,10050}',  3000,5,72000,600000),
  ('3-1','aventurero',127000,106000,'{0,9700,11200,11500}', 4500,5,72000,600000),
  ('3-1','leyenda',   114000, 97000,'{0,11100,12550,12900}',6000,5,72000,600000)
  on conflict (mission, lv) do update set guazalo_ms=excluded.guazalo_ms, jade_ms=excluded.jade_ms, medals=excluded.medals, style_max=excluded.style_max,
    disc_max=excluded.disc_max, min_ms=excluded.min_ms, max_ms=excluded.max_ms;
-- Escondites, en el mismo orden que las listas del juego. Ninguno en los petroglifos, la laguna ni la casa.
-- Boleto: rio, garganta, rapidos, copas, sabana, barra · Cofre: garganta, rapidos, copas, sabana. Segundos bajos a propósito mientras no se mida.
insert into public.ruta_race_spots (mission, gold_at, chest_at, cacao_at, name_es, name_en, segs) values
  ('3-1','{3,9,17,33,52,60}','{11,19,35,54}','{}','La Mosquitia','La Mosquitia',
   '{El río,La garganta,Los rápidos,Las piedras grabadas,Las copas,La noche,La sabana,La barra,La laguna,La casa de Nely}')
  on conflict (mission) do update set gold_at=excluded.gold_at, chest_at=excluded.chest_at, cacao_at=excluded.cacao_at,
    name_es=excluded.name_es, name_en=excluded.name_en, segs=excluded.segs;
-- Objetivos: los mismos tokens que los otros lugares (3, 3, 4 y 5). Las metas de silbidos se confirman cuando se pueda jugar. Postales: no pagan.
insert into public.ruta_objectives (id, mission, n, es, en, secret, tokens) values
  ('o31_sin_caer','3-1',1,'Llegá sin caerte','Finish without falling',false,4),
  ('o31_ecos','3-1',2,'Repetí 15 silbidos','Repeat 15 whistles',false,3),
  ('o31_seguidos','3-1',3,'Repetí 6 silbidos seguidos','Repeat 6 whistles in a row',false,3),
  ('o31_melodia','3-1',4,'Hacé la melodía de la laguna a la primera','Play the lagoon melody on the first try',true,5)
  on conflict (id) do update set n=excluded.n, es=excluded.es, en=excluded.en, secret=excluded.secret, tokens=excluded.tokens, active=true;
insert into public.ruta_cards (id, mission, n, es, en) values
  ('m31_rio','3-1',1,'El río Plátano mide unos 115 kilómetros. ¡Y nosotros en pipante!','The Plátano River is about 115 kilometers long. And we’re in a pipante!'),
  ('m31_garganta','3-1',2,'Hay un punto donde este río se pierde debajo de piedras gigantes.','There’s a spot where this river disappears under giant rocks.'),
  ('m31_reserva','3-1',3,'¡Todo esto es una reserva! Es Patrimonio de la Humanidad desde 1982.','All of this is a reserve! It’s been a World Heritage Site since 1982.'),
  ('m31_pinos','3-1',4,'Aquí las guacamayas rojas hacen su nido en los pinos. Y hay gente que las cuida.','Scarlet macaws nest in the pines here. And there are people who look after them.'),
  ('m31_pipante','3-1',5,'El pipante es de fondo plano: es de río. Para el mar se usa otra canoa.','A pipante has a flat bottom: it’s for rivers. For the sea, they use another canoe.')
  on conflict (id) do update set n=excluded.n, es=excluded.es, en=excluded.en, active=true;
