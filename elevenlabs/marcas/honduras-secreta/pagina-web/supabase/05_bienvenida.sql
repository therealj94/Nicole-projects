-- Honduras Secreta · regalo de bienvenida. Se puede correr más de una vez.
-- Cada cuenta recibe un regalo una sola vez al entrar a la app:
--   30 puntos si entra hasta el 1 de enero de 2027 (hora de Honduras), 10 puntos después.
alter table public.points_log drop constraint if exists points_log_kind_check;
alter table public.points_log add constraint points_log_kind_check check (kind in ('min','bonus','guest','extra','stamp','welcome'));

-- El regalo no cuenta para el máximo de 60 puntos diarios por ver videos.
create or replace function public.points_today(uid uuid)
returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::int from public.points_log
  where user_id = uid and kind <> 'welcome'
    and (created_at at time zone 'America/Tegucigalpa')::date = (now() at time zone 'America/Tegucigalpa')::date
$$;
revoke all on function public.points_today(uuid) from anon, authenticated, public;

create or replace function public.claim_welcome()
returns int language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); amt int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  if exists (select 1 from public.points_log where user_id = uid and kind = 'welcome') then return 0; end if;
  amt := case when now() < timestamp '2027-01-02 00:00' at time zone 'America/Tegucigalpa' then 30 else 10 end;
  insert into public.points_log (user_id, amount, kind) values (uid, amt, 'welcome');
  return amt;
end $$;
revoke all on function public.claim_welcome() from anon, public;
grant execute on function public.claim_welcome() to authenticated;
grant execute on function public.claim_welcome() to service_role;
