-- Aviso único de Año Nuevo: 1 ene 2027 00:00 de Honduras (06:00 UTC). Pedido por la usuaria el 31 dic 2026.
-- Usa la cola que ya existe (push_queue + push_flush). Se borra sola al correr; no toca premios ni tokens.
create or replace function public.push_anio_2027() returns int language plpgsql security definer set search_path to '' as $f$
declare n int := 0;
begin
  if now() >= '2027-01-01 05:55+00' and now() < '2027-01-01 08:00+00'
     and coalesce((select value from public.settings where key='push_on'),'true')='true'
     and not exists (select 1 from public.push_queue where kind='anio2027') then
    insert into public.push_queue (user_id,kind,t_es,b_es,t_en,b_en,url)
      select distinct s.user_id,'anio2027',
        '¡Feliz 2027! 🎆','Colmillín te tiene una sorpresa. ¡Entrá a ver los fuegos artificiales!',
        'Happy 2027! 🎆','Colmillín has a surprise for you. Come see the fireworks!','./'
      from public.push_subs s where s.enabled;
    get diagnostics n = row_count;
    perform public.push_flush();
  end if;
  if now() >= '2027-01-01 05:55+00' then perform cron.unschedule('anio-nuevo-2027'); end if;
  return n;
end $f$;
revoke all on function public.push_anio_2027() from public, anon, authenticated;
select cron.schedule('anio-nuevo-2027','0 6 1 1 *','select public.push_anio_2027()');
