-- Honduras Secreta · Invita amigos (amplía los referidos de 10_misiones.sql con fichas y cacao). Se puede correr más de una vez.
-- Premios por etapas para que el amigo se quede:
--   1) Se registra con el código (cuenta nueva, correo confirmado): fichas para los dos (y las monedas de antes).
--   2) Amigo activo de verdad (nivel 3 de Colmillín o 3 días distintos usando la app): cacao para los dos.
--   3) El amigo llega al nivel 10: bono mayor de cacao para los dos.
--   Metas de quien invita: 3, 5 y 10 amigos activos → título "Embajador catracho", sombrero exclusivo y marco + cacao.
-- Antitrampa: no a ti mismo; solo cuentas nuevas con correo confirmado; el cacao solo cuando el amigo está activo;
--   máximo de amigos premiados por semana; si el amigo usa el mismo teléfono que quien invita, o ese teléfono ya registró
--   varias cuentas invitadas, el referido queda marcado y no da premios. El "teléfono" es un id al azar que guarda la app
--   (no es un dato personal) y aquí solo se guarda su huella sha256. No se guardan IPs.

insert into public.settings (key, value) values
 ('ref_cfg', '{"fichas_inv":20,"fichas_friend":20,"active_days":3,"active_lvl":3,
   "cacao_act_inv":20,"cacao_act_friend":15,"cacao_l10_inv":40,"cacao_l10_friend":25,"week_max":2,"dev_max":2,"goal10_cacao":50}')
on conflict (key) do nothing;
create or replace function public.ref_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(public.setting_json('ref_cfg', null), '{}'::jsonb) $$;
revoke all on function public.ref_cfg() from anon, authenticated, public;

alter table public.referrals add column if not exists dev text;
alter table public.referrals add column if not exists flagged text;
alter table public.referrals add column if not exists fichas_inviter int not null default 0;
alter table public.referrals add column if not exists fichas_friend int not null default 0;
alter table public.referrals add column if not exists active_at timestamptz;
alter table public.referrals add column if not exists act_inv_at timestamptz;     -- cuándo se pagó a quien invita (puede esperar por el máximo semanal)
alter table public.referrals add column if not exists l10_at timestamptz;
alter table public.referrals add column if not exists l10_inv_at timestamptz;
alter table public.referrals add column if not exists cacao_inviter int not null default 0;
alter table public.referrals add column if not exists cacao_friend int not null default 0;

create table if not exists public.ref_devices (
  user_id uuid not null references public.profiles(id) on delete cascade,
  dev text not null check (dev ~ '^[0-9a-f]{64}$'),
  seen_at timestamptz not null default now(),
  primary key (user_id, dev)
);
create index if not exists ref_devices_dev_idx on public.ref_devices (dev);
alter table public.ref_devices enable row level security;
revoke all on public.ref_devices from anon, authenticated;

-- premios exclusivos de embajador (no se venden: solo por metas de amigos)
insert into public.pet_items (id, kind, name, name_en, img, cost, rarity, in_shop, in_box, effect, sort) values
 ('cc_embajador','hat','Sombrero de embajador','Ambassador hat','hat_cc_embajador',0,'legendario',false,false,'{}',56)
on conflict (id) do update set in_shop = false, in_box = false;
insert into public.fichas_items (id, kind, pet_item, name, name_en, descr, descr_en, icon, cost, sort, active) values
 ('t_embajador','title',null,'Embajador catracho','Catracho ambassador','Por invitar a 3 amigos activos','For inviting 3 active friends','🤝',100000,90,false),
 ('p_embajador','pet','cc_embajador','Sombrero de embajador','Ambassador hat','Por invitar a 5 amigos activos','For inviting 5 active friends','hat_cc_embajador',100000,91,false),
 ('f_embajador','frame',null,'Marco de embajador','Ambassador frame','Por invitar a 10 amigos activos','For inviting 10 active friends','🇭🇳',100000,92,false)
on conflict (id) do nothing;
-- fichas_items inactivos no se pueden comprar (fichas_buy pide active), pero sí se pueden tener y usar
create or replace function public.fichas_equip(kind text, item text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if kind not in ('title','frame') then raise exception 'No válido'; end if;
  if item is not null and not exists (select 1 from public.fichas_inv v join public.fichas_items i on i.id = v.item_id where v.user_id = uid and v.item_id = item and i.kind = fichas_equip.kind) then
    raise exception 'Todavía no lo tienes'; end if;
  perform public.fichas_wallet_row(uid);
  if kind = 'title' then update public.fichas_wallet set title = item where user_id = uid; else update public.fichas_wallet set frame = item where user_id = uid; end if;
  return public.fichas_badge(uid);
end $$;

-- huella del id local del teléfono
create or replace function public.ref_dev_hash(dev text) returns text language sql immutable set search_path = '' as $$
  select case when dev ~ '^[A-Za-z0-9_-]{16,64}$' then encode(extensions.digest('hs-dev:' || dev, 'sha256'), 'hex') end $$;
drop function if exists public.ref_seen(uuid, text);
create or replace function public.ref_seen(uid uuid, devid text) returns void language plpgsql security definer set search_path = '' as $$
declare h text := public.ref_dev_hash(devid);
begin
  if uid is null or h is null then return; end if;
  insert into public.ref_devices (user_id, dev) values (uid, h) on conflict (user_id, dev) do update set seen_at = now();
  delete from public.ref_devices x where x.user_id = uid and x.dev not in (select d.dev from public.ref_devices d where d.user_id = uid order by d.seen_at desc limit 5);
end $$;
revoke all on function public.ref_dev_hash(text), public.ref_seen(uuid, text) from anon, authenticated, public;

-- El amigo usa el código. Mismas reglas de antes + fichas para los dos + revisión del teléfono.
create or replace function public.ref_redeem(code text, dev text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); inv uuid; ci int; cf int; tot int; mon int; rc jsonb := public.ref_cfg(); h text := public.ref_dev_hash(dev); flag text := null; fi int; ff int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ref'));
  select r.user_id into inv from public.ref_codes r where r.code = upper(trim(ref_redeem.code));
  if inv is null then raise exception 'Ese código no existe'; end if;
  if inv = uid then raise exception 'No puedes usar tu propio código'; end if;
  if exists (select 1 from public.referrals where friend = uid) then raise exception 'Ya usaste un código de amigo'; end if;
  if exists (select 1 from public.referrals where friend = inv and inviter = uid) then raise exception 'Ese amigo ya entró con tu código'; end if;
  if (select created_at from public.profiles where id = uid) < now() - make_interval(days => public.setting_int('ref_days', 7)) then raise exception 'El código es solo para cuentas nuevas'; end if;
  if (select email_confirmed_at from auth.users where id = uid) is null then raise exception 'Primero confirma tu correo'; end if;
  if (select created_at from public.profiles where id = inv) > (select created_at from public.profiles where id = uid) then raise exception 'Ese código no es válido para tu cuenta'; end if;
  if h is not null then
    perform public.ref_seen(uid, dev);
    if exists (select 1 from public.ref_devices x where x.user_id = inv and x.dev = h) then flag := 'mismo teléfono que quien invita';
    elsif (select count(*) from public.referrals r where r.dev = h) >= coalesce((rc->>'dev_max')::int, 2) then flag := 'teléfono con varias cuentas invitadas'; end if;
  end if;
  select count(*), count(*) filter (where created_at > date_trunc('month', now())) into tot, mon from public.referrals where inviter = inv;
  ci := case when flag is not null or tot >= public.setting_int('ref_max_total', 20) or mon >= public.setting_int('ref_max_month', 5) then 0
    else coalesce((select points from public.missions where id = 'invita' and active), 0) end;
  cf := case when flag is null then greatest(0, least(100, public.setting_int('ref_coins_friend', 10))) else 0 end;
  ci := greatest(0, least(200, ci));
  fi := case when ci > 0 then greatest(0, least(200, coalesce((rc->>'fichas_inv')::int, 20))) else 0 end;
  ff := case when flag is null then greatest(0, least(200, coalesce((rc->>'fichas_friend')::int, 20))) else 0 end;
  insert into public.referrals (inviter, friend, coins_inviter, coins_friend, dev, flagged, fichas_inviter, fichas_friend) values (inv, uid, ci, cf, h, flag, fi, ff);
  if ci > 0 then insert into public.points_log (user_id, amount, kind, note) values (inv, ci, 'mission', 'invita'); end if;
  if cf > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, cf, 'mission', 'ref_amigo'); end if;
  if fi > 0 then insert into public.fichas_log (user_id, amount, kind, ref) values (inv, fi, 'mission', 'referido'); end if;
  if ff > 0 then insert into public.fichas_log (user_id, amount, kind, ref) values (uid, ff, 'mission', 'referido'); end if;
  return jsonb_build_object('added', cf, 'fichas_added', ff, 'points', public.points_of(uid), 'fichas', public.fichas_of(uid), 'inviter_paid', ci > 0);
end $$;
-- la versión vieja (sin teléfono) sigue funcionando
create or replace function public.ref_redeem(code text) returns jsonb language sql security definer set search_path = '' as $$
  select public.ref_redeem(code, null::text) $$;

-- días distintos usando la app (monedas, juegos o fichas)
create or replace function public.ref_days_of(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select count(distinct d)::int from (
    select (created_at at time zone 'America/Tegucigalpa')::date d from public.points_log where user_id = uid
    union select day from public.game_runs where user_id = uid
    union select (created_at at time zone 'America/Tegucigalpa')::date from public.fichas_log where user_id = uid) x $$;

-- Revisa las etapas de los referidos de un usuario (como amigo y como quien invita) y paga lo que toque
create or replace function public.ref_tick(uid uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare rc jsonb := public.ref_cfg(); r record; lv int; dd int; wk timestamptz := public.game_week_from(); nw int; act int; paid jsonb := '[]'::jsonb; a int; b int;
  wmax int := coalesce((rc->>'week_max')::int, 2);
begin
  if uid is null then return paid; end if;
  perform pg_advisory_xact_lock(hashtext('ref'));
  for r in select * from public.referrals where (friend = uid or inviter = uid) and flagged is null and (active_at is null or act_inv_at is null or l10_at is null or l10_inv_at is null) for update loop
    lv := coalesce((select level from public.pet_xp where user_id = r.friend), 1);
    -- etapa 2: amigo activo
    if r.active_at is null then
      dd := public.ref_days_of(r.friend);
      if lv >= coalesce((rc->>'active_lvl')::int, 3) or dd >= coalesce((rc->>'active_days')::int, 3) then
        a := greatest(0, least(200, coalesce((rc->>'cacao_act_friend')::int, 15)));
        update public.referrals set active_at = now(), cacao_friend = cacao_friend + a where id = r.id;
        if a > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (r.friend, a, 'mission', 'amigo activo'); end if;
        r.active_at := now();
        paid := paid || jsonb_build_object('who', 'friend', 'stage', 'active', 'cacao', a, 'me', r.friend = uid);
      end if;
    end if;
    if r.active_at is not null and r.act_inv_at is null then
      select count(*) into nw from public.referrals where inviter = r.inviter and act_inv_at >= wk and cacao_inviter > 0;
      if nw < wmax then
        b := greatest(0, least(200, coalesce((rc->>'cacao_act_inv')::int, 20)));
        update public.referrals set act_inv_at = now(), cacao_inviter = cacao_inviter + b where id = r.id;
        if b > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (r.inviter, b, 'mission', 'amigo activo'); end if;
        paid := paid || jsonb_build_object('who', 'inviter', 'stage', 'active', 'cacao', b, 'me', r.inviter = uid);
      end if;
    end if;
    -- etapa 3: nivel 10
    if r.active_at is not null and r.l10_at is null and lv >= 10 then
      a := greatest(0, least(300, coalesce((rc->>'cacao_l10_friend')::int, 25)));
      update public.referrals set l10_at = now(), cacao_friend = cacao_friend + a where id = r.id;
      if a > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (r.friend, a, 'mission', 'amigo nivel 10'); end if;
      r.l10_at := now();
      paid := paid || jsonb_build_object('who', 'friend', 'stage', 'l10', 'cacao', a, 'me', r.friend = uid);
    end if;
    if r.l10_at is not null and r.l10_inv_at is null then
      select count(*) into nw from public.referrals where inviter = r.inviter and l10_inv_at >= wk;
      if nw < wmax then
        b := greatest(0, least(300, coalesce((rc->>'cacao_l10_inv')::int, 40)));
        update public.referrals set l10_inv_at = now(), cacao_inviter = cacao_inviter + b where id = r.id;
        if b > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (r.inviter, b, 'mission', 'amigo nivel 10'); end if;
        paid := paid || jsonb_build_object('who', 'inviter', 'stage', 'l10', 'cacao', b, 'me', r.inviter = uid);
      end if;
    end if;
  end loop;
  -- metas de quien invita: amigos activos (no marcados)
  select count(*) into act from public.referrals where inviter = uid and flagged is null and active_at is not null;
  if act >= 3 then insert into public.fichas_inv (user_id, item_id) values (uid, 't_embajador') on conflict do nothing;
    if found then paid := paid || jsonb_build_object('who', 'inviter', 'stage', 'goal3', 'item', 't_embajador', 'me', true); end if; end if;
  if act >= 5 then insert into public.fichas_inv (user_id, item_id) values (uid, 'p_embajador') on conflict do nothing;
    if found then
      perform public.pet_row(uid);
      insert into public.pet_inv (user_id, item_id, qty) values (uid, 'cc_embajador', 1) on conflict (user_id, item_id) do update set qty = greatest(1, public.pet_inv.qty);
      paid := paid || jsonb_build_object('who', 'inviter', 'stage', 'goal5', 'item', 'p_embajador', 'me', true);
    end if; end if;
  if act >= 10 then insert into public.fichas_inv (user_id, item_id) values (uid, 'f_embajador') on conflict do nothing;
    if found then
      a := greatest(0, least(500, coalesce((rc->>'goal10_cacao')::int, 50)));
      if a > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (uid, a, 'mission', 'embajador 10'); end if;
      paid := paid || jsonb_build_object('who', 'inviter', 'stage', 'goal10', 'item', 'f_embajador', 'cacao', a, 'me', true);
    end if; end if;
  return paid;
end $$;
revoke all on function public.ref_days_of(uuid), public.ref_tick(uuid) from anon, authenticated, public;

-- Pantalla "Invita amigos"
create or replace function public.ref_status(dev text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); my jsonb; rc jsonb := public.ref_cfg(); paid jsonb; act int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform public.ref_seen(uid, dev);
  paid := public.ref_tick(uid);
  my := public.ref_my();
  select count(*) into act from public.referrals where inviter = uid and flagged is null and active_at is not null;
  return my || jsonb_build_object('cfg', rc - 'dev_max', 'active', act, 'paid', paid,
    'goals', jsonb_build_array(jsonb_build_object('n', 3, 'item', 't_embajador', 'done', act >= 3), jsonb_build_object('n', 5, 'item', 'p_embajador', 'done', act >= 5),
      jsonb_build_object('n', 10, 'item', 'f_embajador', 'cacao', coalesce((rc->>'goal10_cacao')::int, 50), 'done', act >= 10)),
    'week_paid', (select count(*) from public.referrals where inviter = uid and act_inv_at >= public.game_week_from() and cacao_inviter > 0),
    'friends', coalesce((select jsonb_agg(jsonb_build_object('nick', public.game_nick_of(r.friend), 'av', public.game_av_of(r.friend), 'at', r.created_at,
        'lvl', coalesce((select level from public.pet_xp where user_id = r.friend), 1), 'days', public.ref_days_of(r.friend),
        'active', r.active_at is not null, 'l10', r.l10_at is not null, 'waiting', r.active_at is not null and r.act_inv_at is null,
        'blocked', r.flagged is not null, 'cacao', r.cacao_inviter, 'fichas', r.fichas_inviter) order by r.created_at desc)
      from public.referrals r where r.inviter = uid), '[]'::jsonb),
    'me_friend', (select jsonb_build_object('active', r.active_at is not null, 'l10', r.l10_at is not null, 'cacao', r.cacao_friend, 'fichas', r.fichas_friend, 'blocked', r.flagged is not null)
      from public.referrals r where r.friend = uid));
end $$;

-- fichas_state también revisa los referidos (paga etapas pendientes sin que el usuario tenga que abrir otra pantalla)
create or replace function public.fichas_state_ref(dev text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); paid jsonb := '[]'::jsonb;
begin
  if uid is not null then perform public.ref_seen(uid, dev); paid := public.ref_tick(uid); end if;
  return public.fichas_state() || jsonb_build_object('ref_paid', paid);
end $$;

-- Subir de nivel también revisa los referidos del amigo
create or replace function public.hs_on_level() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.level > coalesce(old.level, 1) then
    insert into public.cacao_log (user_id, amount, kind, ref) values (new.user_id, least(5, new.level - coalesce(old.level, 1)) * coalesce((public.cacao_cfg()->>'pet_level')::int, 15), 'pet_level', 'nivel ' || new.level);
    if exists (select 1 from public.referrals where friend = new.user_id) then perform public.ref_tick(new.user_id); end if;
  end if;
  return new;
exception when others then raise warning 'hs_on_level: %', sqlerrm; return new;
end $$;

-- Panel: quién invitó a más gente y la lista con etapas
create or replace function public.ref_admin() returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('cfg', public.ref_cfg(),
    'top', (select coalesce(jsonb_agg(x order by x.total desc), '[]'::jsonb) from (select r.inviter user_id, p.name, public.game_nick_of(r.inviter) nick, count(*) total,
        count(*) filter (where r.active_at is not null and r.flagged is null) active, count(*) filter (where r.l10_at is not null and r.flagged is null) l10,
        count(*) filter (where r.flagged is not null) flagged, sum(r.cacao_inviter) cacao, sum(r.fichas_inviter) fichas
      from public.referrals r join public.profiles p on p.id = r.inviter group by r.inviter, p.name order by count(*) desc limit 50) x),
    'list', (select coalesce(jsonb_agg(x order by x.at desc), '[]'::jsonb) from (select r.id, r.created_at at, a.name inviter, public.game_nick_of(r.inviter) inviter_nick, b.name friend,
        public.game_nick_of(r.friend) friend_nick, r.flagged, r.active_at, r.act_inv_at, r.l10_at, r.cacao_inviter, r.cacao_friend, r.fichas_inviter, r.fichas_friend, r.coins_inviter, r.coins_friend,
        coalesce((select level from public.pet_xp where user_id = r.friend), 1) friend_lvl
      from public.referrals r join public.profiles a on a.id = r.inviter join public.profiles b on b.id = r.friend order by r.created_at desc limit 300) x));
end $$;

create or replace function public.ref_admin_save(cfg jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if cfg is null or coalesce((cfg->>'week_max')::int, -1) not between 0 and 50 then raise exception 'Ajustes no válidos'; end if;
  insert into public.settings (key, value) values ('ref_cfg', cfg::text) on conflict (key) do update set value = excluded.value;
  return public.ref_admin();
end $$;

revoke all on function public.ref_redeem(text, text), public.ref_redeem(text), public.ref_status(text), public.fichas_state_ref(text), public.ref_admin(), public.ref_admin_save(jsonb) from public, anon;
grant execute on function public.ref_redeem(text, text), public.ref_redeem(text), public.ref_status(text), public.fichas_state_ref(text), public.ref_admin(), public.ref_admin_save(jsonb) to authenticated;
