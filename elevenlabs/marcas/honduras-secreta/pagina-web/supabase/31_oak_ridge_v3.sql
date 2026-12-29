-- 31 · Oak Ridge V3 (1-1): medallas, tiempos y escondites del recorrido nuevo, y nombre de la tabla del álbum. Solo datos; se puede repetir.
-- Medido con 168 carreras simuladas del juego publicado (2719b2f). Ganar sin perder: 99–108 s en Explorador, 101–115 s en Aventurero;
-- en Leyenda casi siempre hay derrotas (117 s la mejor). Valores anteriores: 29_oak_ridge_numeros.sql y 27_ruta_carrera.sql (min_ms, nombre).
-- Bronce en 0 = ganar siempre da al menos bronce. Jade pide puntaje y además llegar antes de jade_ms.
update public.ruta_race_levels set guazalo_ms=115000, jade_ms=110000, medals='{0,7500,8800,9800}',  min_ms=75000 where mission='1-1' and lv='explorador';
update public.ruta_race_levels set guazalo_ms=120000, jade_ms=112000, medals='{0,6500,8000,10000}', min_ms=75000 where mission='1-1' and lv='aventurero';
update public.ruta_race_levels set guazalo_ms=112000, jade_ms=110000, medals='{0,6500,8000,10500}', min_ms=75000 where mission='1-1' and lv='leyenda';
-- Segundo mínimo de cada escondite: 85 % de la llegada más rápida medida (boleto 6,1 10,1 31,6 45,4 58,0 67,2 · cofre 11,0 35,4 63,7 68,5).
-- Mismo orden y cantidad que boletos y cofres en borrador/js/ruta2-oakridge.js. cacao_at sigue vacío: usa los del cofre.
update public.ruta_race_spots set gold_at='{5,8,27,38,49,57}', chest_at='{9,30,54,58}' where mission='1-1';
update public.ruta_items set es='Tabla cayuco', en='Cayuco board' where id='ptabla_oak_ridge';
