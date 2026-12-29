-- LANZAMIENTO 1 · Oak Ridge con fondo real (el juego de ?ruta=3) ocupa la misión 1-1.
-- APLICADA el 29 de diciembre de 2026. Se corre el día del lanzamiento, con permiso de la dueña (LANZAMIENTO.md). Solo datos; se puede repetir. Se deshace con volver_1.sql.
-- No toca probabilidades, premios, topes, dorado_cfg, ruta_cfg ni ruta_carrera.
-- Medido con 216 carreras simuladas: 132–150 s, 124–161 s y 116–158 s. Las cinco postales suman 1000 puntos (disc_max 5). Medición final con 72 más: 131–143 s, 121–153 s y 116–162 s; nada que cambiar.
update public.ruta_race_levels set guazalo_ms=150000, jade_ms=140000, medals='{0,8400,8900,9500}',    min_ms=90000, disc_max=5 where mission='1-1' and lv='explorador';
update public.ruta_race_levels set guazalo_ms=140000, jade_ms=128000, medals='{0,9700,10300,11050}',  min_ms=90000, disc_max=5 where mission='1-1' and lv='aventurero';
update public.ruta_race_levels set guazalo_ms=130000, jade_ms=120000, medals='{0,10900,11700,12450}', min_ms=90000, disc_max=5 where mission='1-1' and lv='leyenda';
-- Escondites, en el mismo orden que las listas del juego. Mínimo = 85 % de la llegada más rápida medida.
-- Boleto: canales 6 s, canales 21, boca 8, manglar 11, arrecife 14, vuelo 13 · Cofre: canales 13, manglar 17, arrecife 17, vuelo 20.
update public.ruta_race_spots set gold_at='{9,19,28,42,58,70}', chest_at='{14,46,60,76}', cacao_at='{}',
  segs='{La llegada,Los canales,Las casas,El muelle,La boca,El manglar,El laberinto,El barco hundido,El arrecife,La ola,El vuelo,La vuelta,La bahía}' where mission='1-1';
-- El capítulo 1 pasa a ser un solo lugar. Las misiones 1-2 a 1-5 eran de la primera versión y ya no se pueden jugar:
-- si quedaran abiertas, el capítulo nunca se completaría y Copán pediría terminar la 1-5.
update public.ruta_missions set active=false where id in ('1-2','1-3','1-4','1-5');
-- Objetivos y postales que este recorrido sí tiene. Los tokens son los mismos de antes (3, 3, 4 y 5). Lo ya cumplido por alguien se conserva.
insert into public.ruta_objectives (id, mission, n, es, en, secret, tokens) values
  ('o11_sin_caer','1-1',1,'Llegá sin caerte','Finish without falling',false,4),
  ('o11_aros','1-1',2,'Pasá por 6 aros de viento','Fly through 6 wind rings',false,3),
  ('o11_rayo','1-1',3,'Usá el rayo 3 veces','Use the bolt 3 times',false,3),
  ('o11_marcas','1-1',4,'Encontrá las tres marcas del náufrago','Find all three castaway marks',true,5)
  on conflict (id) do update set n=excluded.n, es=excluded.es, en=excluded.en, secret=excluded.secret, tokens=excluded.tokens, active=true;
update public.ruta_objectives set active=false where id in ('o11_casas','o11_rasante','o11_gato');
insert into public.ruta_cards (id, mission, n, es, en) values
  ('m1_corredor','1-1',3,'Corredor: aquí se platica, se descansa y se mira pasar la lancha.','Porch: the place to chat, rest and watch the boats go by.')
  on conflict (id) do update set n=excluded.n, es=excluded.es, en=excluded.en, active=true;
update public.ruta_cards set active=false where id='m1_iglesia';
