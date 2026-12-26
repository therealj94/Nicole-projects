-- Honduras Secreta · permisos de la API (Supabase ya no los da solo en proyectos nuevos).
-- Se puede correr más de una vez. Solo da lo mínimo: la seguridad fila por fila (RLS) sigue igual.
grant usage on schema public to anon, authenticated, service_role;

-- Lectura pública (todo el mundo, con o sin cuenta)
grant select on public.episodes, public.rewards, public.places, public.products, public.news, public.settings to anon, authenticated;
revoke select on public.operators from anon, authenticated;
grant select (id, place_id, name, type, descr, whatsapp, phone, website, instagram, img, price, ally, stamp_points, sort, active) on public.operators to anon, authenticated;

-- Datos propios de cada usuario (las reglas RLS limitan cada quien a lo suyo; el admin ve todo)
grant select on public.profiles, public.episode_views, public.coupons, public.watch, public.points_log, public.stamps to authenticated;
grant update (name, avatar, notif, country) on public.profiles to authenticated;

-- Estadísticas anónimas y solicitudes de negocios
grant insert on public.events, public.leads to anon, authenticated;
grant select on public.events, public.leads to authenticated;
grant usage on all sequences in schema public to anon, authenticated;

-- Llave secreta del servidor (solo para mantenimiento)
grant all on all tables in schema public to service_role;
grant all on all sequences in schema public to service_role;
grant execute on all functions in schema public to service_role;
