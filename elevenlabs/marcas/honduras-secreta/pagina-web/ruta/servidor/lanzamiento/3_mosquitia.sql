-- LANZAMIENTO 3 · La Mosquitia (?ruta=5) como misión propia: 3-1, capítulo 3.
-- NO ESTÁ APLICADA. Va después de 2_copan.sql, con permiso de la dueña (LANZAMIENTO.md). Solo datos; se puede repetir. Se deshace con volver_3.sql.
-- Queda cerrada hasta poner "Capítulos abiertos" en 3 en el panel. Mismas reglas de boleto, cacao, cofre y tokens que los otros lugares.
-- SEGURO: los números ya están medidos. Quitar este bloque solo cuando la dueña haya probado el lugar y esté resuelta la frase en miskito (LANZAMIENTO.md).
do $$ begin raise exception 'La Mosquitia espera la prueba de la dueña: no se aplica'; end $$;
-- FIN DEL SEGURO
insert into public.ruta_missions (id, chapter, n, es, en, min_s) values ('3-1', 3, 1, 'El que repite', 'The One Who Repeats', 60)
  on conflict (id) do update set es=excluded.es, en=excluded.en, min_s=excluded.min_s, active=true;
-- Medido con 72 carreras simuladas: 137–146 s, 122–150 s y 110–130 s. El estilo se ajustó por cálculo al valor final de los silbidos.
-- guazalo_ms es aquí el tiempo de referencia del puntaje: en este lugar no hay a quién alcanzar.
insert into public.ruta_race_levels (mission, lv, guazalo_ms, jade_ms, medals, style_max, disc_max, min_ms, max_ms) values
  ('3-1','explorador',170000,142000,'{0,9800,11500,12500}', 5500,5,82000,600000),
  ('3-1','aventurero',158000,126000,'{0,10800,12400,13500}',6500,5,82000,600000),
  ('3-1','leyenda',   142000,113000,'{0,11500,13500,15000}',8000,5,82000,600000)
  on conflict (mission, lv) do update set guazalo_ms=excluded.guazalo_ms, jade_ms=excluded.jade_ms, medals=excluded.medals, style_max=excluded.style_max,
    disc_max=excluded.disc_max, min_ms=excluded.min_ms, max_ms=excluded.max_ms;
-- Escondites, en el mismo orden que las listas del juego. Ninguno en los petroglifos, la laguna ni la casa.
-- Boleto: rio, garganta, rapidos, copas, sabana, barra · Cofre: garganta, rapidos, copas, sabana. Mínimo = 85 % de la llegada más rápida medida.
insert into public.ruta_race_spots (mission, gold_at, chest_at, cacao_at, name_es, name_en, segs) values
  ('3-1','{3,13,17,41,57,66}','{7,19,36,62}','{}','La Mosquitia','La Mosquitia',
   '{El río,La garganta,Los rápidos,La olla,Las piedras grabadas,Las copas,La noche,La sabana,La barra,La laguna,La casa de Nely}')
  on conflict (mission) do update set gold_at=excluded.gold_at, chest_at=excluded.chest_at, cacao_at=excluded.cacao_at,
    name_es=excluded.name_es, name_en=excluded.name_en, segs=excluded.segs;
-- Objetivos: los mismos tokens que los otros lugares (3, 3, 4 y 5). Postales: no pagan.
insert into public.ruta_objectives (id, mission, n, es, en, secret, tokens) values
  ('o31_sin_caer','3-1',1,'Llegá sin que Apawsa se apague','Arrive without Apawsa going gray',false,4),
  ('o31_ecos','3-1',2,'Repetí 25 silbidos','Repeat 25 whistles',false,3),
  ('o31_seguidos','3-1',3,'Repetí 12 silbidos seguidos','Repeat 12 whistles in a row',false,3),
  ('o31_melodia','3-1',4,'Hacé la melodía de la laguna a la primera','Get the lagoon melody right the first time',true,5)
  on conflict (id) do update set n=excluded.n, es=excluded.es, en=excluded.en, secret=excluded.secret, tokens=excluded.tokens, active=true;
insert into public.ruta_cards (id, mission, n, es, en) values
  ('m31_rio','3-1',1,'El río Plátano mide unos 115 kilómetros. ¡Y nosotros en pipante!','The Plátano River is about 115 kilometers long. And we’re in a pipante!'),
  ('m31_garganta','3-1',2,'Hay un punto donde este río se pierde debajo de piedras gigantes.','There’s a spot where this river disappears under giant rocks.'),
  ('m31_reserva','3-1',3,'¡Todo esto es una reserva! Es Patrimonio de la Humanidad desde 1982.','All of this is a reserve! It’s been a World Heritage Site since 1982.'),
  ('m31_pinos','3-1',4,'Aquí las guacamayas rojas hacen su nido en los pinos. Y hay gente que las cuida.','Scarlet macaws nest in the pines here. And there are people who look after them.'),
  ('m31_pipante','3-1',5,'El pipante es de fondo plano: es de río. Para el mar se usa otra canoa.','A pipante has a flat bottom: it’s for rivers. For the sea, they use another canoe.')
  on conflict (id) do update set n=excluded.n, es=excluded.es, en=excluded.en, active=true;
