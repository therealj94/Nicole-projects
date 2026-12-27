-- Honduras Secreta · Apartado "Invita amigos" más visible (orden 32). Se puede correr más de una vez.
-- 1) ref_inviter(code): pública y mínima. Para la bienvenida de quien abre un enlace ?ref=.
--    Devuelve SOLO el apodo de juego que la persona eligió (game_profile.nick). Nunca correo, nombre ni nada más.
--    Si no eligió apodo, devuelve nick = null y la app dice "Un amigo te invitó".
-- 2) ref_played: igual que en 17_referidos_boletos.sql (mismas reglas contra trampas: mismo teléfono no cuenta,
--    boletos con ref_tk_award, máximo 6), y además avisa a quien invitó cuando su amigo termina la primera partida validada.

create or replace function public.ref_inviter(code text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare inv uuid; nk text;
begin
  if code is null or upper(trim(code)) !~ '^[A-Z2-9]{6}$' then return jsonb_build_object('ok', false); end if;
  select r.user_id into inv from public.ref_codes r where r.code = upper(trim(ref_inviter.code));
  if inv is null then return jsonb_build_object('ok', false); end if;
  select g.nick into nk from public.game_profile g where g.user_id = inv;
  return jsonb_build_object('ok', true, 'nick', nk);
end $$;
revoke all on function public.ref_inviter(text) from public;
grant execute on function public.ref_inviter(text) to anon, authenticated;

create or replace function public.ref_played(fr uuid) returns void language plpgsql security definer set search_path = '' as $$
declare r public.referrals; got int := 0; v int; tk int; per int; mx int; rc jsonb := public.ref_cfg(); nk text; prog int;
begin
  select * into r from public.referrals where friend = fr;
  if r.id is null or r.played_at is not null then return; end if;
  -- revisión de teléfono también al jugar: si el amigo usa un teléfono de quien invita, no cuenta
  if r.flagged is null and exists (select 1 from public.ref_devices a join public.ref_devices b on a.dev = b.dev where a.user_id = r.inviter and b.user_id = fr) then
    update public.referrals set flagged = 'mismo teléfono que quien invita' where id = r.id;
    r.flagged := 'mismo teléfono que quien invita';
  end if;
  update public.referrals set played_at = now() where id = r.id and played_at is null;
  if not found then return; end if;
  got := public.ref_tk_award(r.inviter);
  -- aviso a quien invitó (si ganó boleto, ese aviso ya lo manda ref_tk_award)
  if r.flagged is null and got = 0 then
    begin
      per := greatest(1, coalesce((rc->>'tk_per')::int, 10)); mx := least(6, coalesce((rc->>'tk_max')::int, 6));
      v := public.ref_valid_count(r.inviter); tk := (select count(*) from public.ref_tickets where user_id = r.inviter);
      prog := least(per, v - tk * per); nk := left(public.game_nick_of(fr), 20);
      insert into public.push_queue (user_id, kind, t_es, b_es, t_en, b_en, url) values (r.inviter, 'ref_played',
        left('🎮 ¡' || nk || ' ya jugó con tu código!', 80),
        left(case when tk >= mx then 'Gracias por invitar. Ya tienes el máximo de boletos por amigos.' else 'Vas ' || prog || '/' || per || ' para tu próximo boleto para Roatán.' end, 160),
        left('🎮 ' || nk || ' played with your code!', 80),
        left(case when tk >= mx then 'Thanks for inviting. You already have the most friend tickets.' else 'You are at ' || prog || '/' || per || ' for your next Roatán ticket.' end, 160),
        './#invitar');
      perform public.push_flush();
    exception when others then raise warning 'ref_played aviso: %', sqlerrm; end;
  end if;
end $$;
revoke all on function public.ref_played(uuid) from anon, authenticated, public;

-- 3) Arreglo: la función push-send (service_role) no podía leer ni marcar push_queue, así que los avisos en cola
--    (boleto por referidos, "recordarle" y "tu amigo ya jugó") nunca salían. Solo el servidor usa esta tabla.
grant select, insert, update, delete on public.push_queue to service_role;
