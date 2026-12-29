-- Deshace 3_mosquitia.sql sin borrar a nadie: la misión 3-1 se apaga y queda con sus carreras guardadas. ANTES: "Capítulos abiertos" en 2 (o menos) en el panel.
do $$ begin if coalesce((public.ruta_cfg()->>'chapters')::int, 1) > 2 then raise exception 'Primero pon "Capítulos abiertos" en 2 en el panel'; end if; end $$;
update public.ruta_missions set active=false where id='3-1';
