-- Honduras Secreta · horario de avisos push de "Mi Colmillín". Se puede correr más de una vez.
-- Las claves VAPID y la llave del horario viven en Supabase Vault (vapid_private, vapid_public, push_cron_key).
-- Requiere la función del servidor "push-send" (supabase/functions/push-send), desplegada con verify_jwt = false.
create extension if not exists pg_cron;
create extension if not exists pg_net;

-- Solo la función del servidor (service_role) puede leer las claves
create or replace function public.push_keys()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'public', (select decrypted_secret from vault.decrypted_secrets where name = 'vapid_public'),
    'private', (select decrypted_secret from vault.decrypted_secrets where name = 'vapid_private'),
    'cron', (select decrypted_secret from vault.decrypted_secrets where name = 'push_cron_key'))
$$;
revoke all on function public.push_keys() from anon, authenticated, public;
grant execute on function public.push_keys() to service_role;

create or replace function public.push_run()
returns bigint language sql security definer set search_path = '' as $$
  select net.http_post(
    url := 'https://aicwdhnqlcopllqkcmzk.supabase.co/functions/v1/push-send',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-cron-key', (select decrypted_secret from vault.decrypted_secrets where name = 'push_cron_key')),
    body := '{"mode":"auto"}'::jsonb, timeout_milliseconds := 30000)
$$;
revoke all on function public.push_run() from anon, authenticated, public;

-- 3 momentos al día en hora de Honduras (UTC-6): 10:05, 15:05 y 19:05. Nunca de noche.
-- Cada persona recibe como máximo "push_max_day" avisos al día (ajuste del panel) y solo si le falta algo.
do $$ begin
  perform cron.unschedule(jobid) from cron.job where jobname like 'colmillin-push-%';
  perform cron.schedule('colmillin-push-manana', '5 16 * * *', 'select public.push_run()');
  perform cron.schedule('colmillin-push-tarde', '5 21 * * *', 'select public.push_run()');
  perform cron.schedule('colmillin-push-noche', '5 1 * * *', 'select public.push_run()');
end $$;
