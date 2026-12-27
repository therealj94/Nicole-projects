-- Si alguien todavía no eligió apodo: su primer nombre de explorador (si es válido) o "Explorador"; ya no "Guara 1234"
create or replace function public.game_nick_of(uid uuid) returns text language sql stable security definer set search_path = '' as $$
  select coalesce(
    (select nick from public.game_profile where user_id = uid),
    (select case when public.game_nick_ok(f) then f end
       from (select left(split_part(trim(coalesce(name,'')), ' ', 1), 16) as f from public.profiles where id = uid) x),
    'Explorador') $$;
revoke all on function public.game_nick_of(uuid) from anon, authenticated, public;
