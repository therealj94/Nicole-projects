-- Oak Ridge (1-1): tiempos, medallas y escondites medidos con el juego terminado
update public.ruta_race_spots set gold_at='{5,9,27,38,47,54}', chest_at='{10,31,51,56}' where mission='1-1';
update public.ruta_race_levels set disc_max=10, guazalo_ms=112000, jade_ms=100000, medals='{4000,5500,7200,9200}', style_max=3000 where mission='1-1' and lv='explorador';
update public.ruta_race_levels set disc_max=10, guazalo_ms=94000, jade_ms=84500, medals='{5000,6500,8200,10000}', style_max=4500 where mission='1-1' and lv='aventurero';
update public.ruta_race_levels set disc_max=10, guazalo_ms=80000, jade_ms=74500, medals='{6000,7700,9300,11000}', style_max=6000 where mission='1-1' and lv='leyenda';
