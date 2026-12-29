-- LANZAMIENTO 2 · Copán Ruinas (el juego de ?ruta=4) como misión propia: 2-1, capítulo 2.
-- APLICADA el 29 de diciembre de 2026. Va después de 1_oak_ridge_real.sql, con permiso de la dueña (LANZAMIENTO.md). Solo datos; se puede repetir. Se deshace con volver_2.sql.
-- Queda cerrada hasta poner "Capítulos abiertos" en 2 en el panel. Mismas reglas de boleto, cacao, cofre y tokens por medalla que Oak Ridge.
insert into public.ruta_missions (id, chapter, n, es, en, min_s) values ('2-1', 2, 1, 'La frase', 'The Phrase', 60)
  on conflict (id) do update set es=excluded.es, en=excluded.en, min_s=excluded.min_s, active=true;
-- Medición final con la dificultad fija, 75 carreras simuladas: 108–120 s, 97–139 s y 90–116 s (los más lentos perdieron de 1 a 4 veces). No hizo falta cambiar nada.
-- Antes: medido con 120 carreras simuladas sin postales y 96 con postales: 105–122 s, 96–120 s y 88–105 s (y una de 194 s con 7 derrotas). Las cinco postales suman 1000 puntos.
insert into public.ruta_race_levels (mission, lv, guazalo_ms, jade_ms, medals, style_max, disc_max, min_ms, max_ms) values
  ('2-1','explorador',133000,111000,'{0,8400,9700,10050}',  3000,5,68000,600000),
  ('2-1','aventurero',119500, 99500,'{0,9700,11200,11500}', 4500,5,68000,600000),
  ('2-1','leyenda',   109000, 92500,'{0,11100,12550,12900}',6000,5,68000,600000)
  on conflict (mission, lv) do update set guazalo_ms=excluded.guazalo_ms, jade_ms=excluded.jade_ms, medals=excluded.medals, style_max=excluded.style_max,
    disc_max=excluded.disc_max, min_ms=excluded.min_ms, max_ms=excluded.max_ms;
-- Escondites, en el mismo orden que las listas del juego. Mínimo = 85 % de la llegada más rápida medida. Ninguno en el túnel, la plaza ni la Escalinata.
-- Boleto: parque 4,6 s, girasoles 7,3, cafetal 11,25, vado 5,6, vuelo 5,6, regreso 4,1 · Cofre: parque 10,6, girasoles 5,3, cafetal 8,16, regreso 6,2.
insert into public.ruta_race_spots (mission, gold_at, chest_at, cacao_at, name_es, name_en, segs) values
  ('2-1','{8,18,30,47,54,72}','{11,17,28,74}','{}','Copán Ruinas','Copán Ruinas',
   '{Las calles,El parque,Los girasoles,El cafetal,Las aguas termales,El vado,El vuelo,El túnel,La plaza,La Escalinata,El regreso}')
  on conflict (mission) do update set gold_at=excluded.gold_at, chest_at=excluded.chest_at, cacao_at=excluded.cacao_at,
    name_es=excluded.name_es, name_en=excluded.name_en, segs=excluded.segs;
-- Objetivos: los mismos tokens que Oak Ridge (3, 3, 4 y 5). Postales: no pagan.
insert into public.ruta_objectives (id, mission, n, es, en, secret, tokens) values
  ('o21_sin_caer','2-1',1,'Llegá sin volcar','Finish without crashing',false,4),
  ('o21_aros','2-1',2,'Pasá por 6 aros de viento','Fly through 6 wind rings',false,3),
  ('o21_rampas','2-1',3,'Despegá en 2 rampas','Take off from 2 ramps',false,3),
  ('o21_flores','2-1',4,'Cruzá los girasoles sin rozar una flor','Cross the sunflowers without brushing a flower',true,5)
  on conflict (id) do update set n=excluded.n, es=excluded.es, en=excluded.en, secret=excluded.secret, tokens=excluded.tokens, active=true;
insert into public.ruta_cards (id, mission, n, es, en) values
  ('m21_girasoles','2-1',1,'Este campo nació en la pandemia: sembraron girasoles para darles de comer a las vacas.','This field was born in the pandemic: they planted sunflowers to feed the cows.'),
  ('m21_cafe','2-1',2,'Aquí el café crece a la sombra de otros árboles, y dicen que sabe a chocolate.','Coffee grows here in the shade of other trees, and they say it tastes like chocolate.'),
  ('m21_rio','2-1',3,'Hace siglos, este río se llevó un pedazo de la Acrópolis.','Centuries ago, this river carried away a piece of the Acropolis.'),
  ('m21_guaras','2-1',4,'Desde 2011 sueltan guaras en Copán, y ya nacen libres.','Macaws have been released in Copán since 2011, and now they’re being born free.'),
  ('m21_escalinata','2-1',5,'Solo los primeros quince escalones de la Escalinata estaban en su lugar.','Only the first fifteen steps of the Stairway were still in place.')
  on conflict (id) do update set n=excluded.n, es=excluded.es, en=excluded.en, active=true;
