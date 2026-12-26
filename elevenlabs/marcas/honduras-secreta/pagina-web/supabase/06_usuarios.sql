-- Honduras Secreta · ficha completa de usuarios en el panel: detalle, regalar puntos y borrar. Se puede correr más de una vez.

create or replace function public.admin_user_detail(uid uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r jsonb;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  select jsonb_build_object(
    'id', p.id, 'name', p.name, 'avatar', p.avatar, 'country', p.country, 'is_admin', p.is_admin, 'notif', p.notif,
    'email', u.email, 'created_at', p.created_at, 'last_sign_in', u.last_sign_in_at, 'confirmed', u.email_confirmed_at is not null,
    'earned', coalesce((select sum(amount) from public.points_log where user_id = p.id), 0),
    'spent', coalesce((select sum(cost) from public.coupons where user_id = p.id), 0),
    'today', public.points_today(p.id),
    'by_kind', coalesce((select jsonb_object_agg(kind, s) from (select kind, sum(amount) s from public.points_log where user_id = p.id group by kind) k), '{}'::jsonb),
    'log', coalesce((select jsonb_agg(x order by x->>'at' desc) from (select jsonb_build_object('at', l.created_at, 'kind', l.kind, 'amount', l.amount, 'episode', e.title) x
        from public.points_log l left join public.episodes e on e.id = l.episode_id where l.user_id = p.id order by l.created_at desc limit 150) q), '[]'::jsonb),
    'watch', coalesce((select jsonb_agg(jsonb_build_object('episode', e.title, 'minutes', round(w.watched_s / 60.0, 1), 'credited', w.credited_min,
        'duration', e.duration_s, 'completed', w.completed_at, 'updated', w.updated_at) order by w.updated_at desc)
        from public.watch w join public.episodes e on e.id = w.episode_id where w.user_id = p.id), '[]'::jsonb),
    'coupons', coalesce((select jsonb_agg(jsonb_build_object('code', c.code, 'reward', rw.title, 'cost', c.cost, 'used', c.used_at, 'at', c.created_at) order by c.created_at desc)
        from public.coupons c join public.rewards rw on rw.id = c.reward_id where c.user_id = p.id), '[]'::jsonb),
    'stamps', coalesce((select jsonb_agg(jsonb_build_object('business', o.name, 'at', s.created_at) order by s.created_at desc)
        from public.stamps s join public.operators o on o.id = s.operator_id where s.user_id = p.id), '[]'::jsonb),
    'activity', coalesce((select jsonb_agg(x) from (select jsonb_build_object('at', ev.created_at, 'type', ev.type, 'target', ev.target, 'device', ev.device, 'os', ev.os) x
        from public.events ev where ev.user_id = p.id order by ev.created_at desc limit 40) q), '[]'::jsonb),
    'visits', (select count(*) from public.events ev where ev.user_id = p.id and ev.type = 'visit')
  ) into r
  from public.profiles p join auth.users u on u.id = p.id where p.id = uid;
  if r is null then raise exception 'Usuario no encontrado'; end if;
  return r;
end $$;

-- Regalar puntos (premios, concursos, compensaciones). Solo suma; máximo 500 por vez.
create or replace function public.admin_give_points(uid uuid, amt int)
returns int language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if amt is null or amt < 1 or amt > 500 then raise exception 'Escribe entre 1 y 500 puntos'; end if;
  if not exists (select 1 from public.profiles where id = uid) then raise exception 'Usuario no encontrado'; end if;
  insert into public.points_log (user_id, amount, kind) values (uid, amt, 'extra');
  return amt;
end $$;

-- Borrar la cuenta por completo (perfil, puntos, minutos, cupones y sellos). Las visitas quedan anónimas.
create or replace function public.admin_delete_user(uid uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if uid = auth.uid() then raise exception 'No puedes borrar tu propia cuenta desde aquí'; end if;
  if exists (select 1 from public.profiles where id = uid and is_admin) then raise exception 'Primero quítale el permiso de administrador'; end if;
  delete from auth.users where id = uid;
  if not found then raise exception 'Usuario no encontrado'; end if;
end $$;

do $$ declare f text; begin
  foreach f in array array['admin_user_detail(uuid)','admin_give_points(uuid,int)','admin_delete_user(uuid)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated, service_role', f);
  end loop;
end $$;
