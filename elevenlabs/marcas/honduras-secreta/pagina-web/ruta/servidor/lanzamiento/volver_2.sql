-- Deshace 2_copan.sql sin borrar a nadie: la misión 2-1 se apaga y queda con sus carreras guardadas. ANTES: "Capítulos abiertos" en 1 en el panel.
do $$ begin if coalesce((public.ruta_cfg()->>'chapters')::int, 1) > 1 then raise exception 'Primero pon "Capítulos abiertos" en 1 en el panel'; end if; end $$;
update public.ruta_missions set active=false where id='2-1';
