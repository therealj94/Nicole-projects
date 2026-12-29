-- Deshace 1_oak_ridge_real.sql: valores de 31_oak_ridge_v3.sql y 30_ruta_cacao.sql (el recorrido de ?ruta=2) y vuelven las misiones 1-2 a 1-5.
update public.ruta_race_levels set guazalo_ms=115000, jade_ms=110000, medals='{0,7500,8800,9800}',  min_ms=75000, disc_max=10 where mission='1-1' and lv='explorador';
update public.ruta_race_levels set guazalo_ms=120000, jade_ms=112000, medals='{0,6500,8000,10000}', min_ms=75000, disc_max=10 where mission='1-1' and lv='aventurero';
update public.ruta_race_levels set guazalo_ms=112000, jade_ms=110000, medals='{0,6500,8000,10500}', min_ms=75000, disc_max=10 where mission='1-1' and lv='leyenda';
update public.ruta_race_spots set gold_at='{5,8,27,38,49,57}', chest_at='{9,30,54,58}', cacao_at='{}', segs='{Canales,Manglar,La ola,Bahía}' where mission='1-1';
update public.ruta_missions set active=true where id in ('1-2','1-3','1-4','1-5');
update public.ruta_objectives set n=3, es='Llega sin caerte', en='Finish without falling' where id='o11_sin_caer';
update public.ruta_objectives set active=true  where id in ('o11_casas','o11_rasante','o11_gato');
update public.ruta_objectives set active=false where id in ('o11_aros','o11_rayo','o11_marcas');   -- no se borran: alguien pudo cumplirlos
update public.ruta_cards set active=true  where id='m1_iglesia';
update public.ruta_cards set active=false where id='m1_corredor';
