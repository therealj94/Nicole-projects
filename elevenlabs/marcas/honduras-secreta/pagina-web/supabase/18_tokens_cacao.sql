-- Honduras Secreta · Economía simple: solo TOKENS y CACAO.
-- Se puede correr más de una vez (después de 15_cacao.sql, 16_referidos.sql y 17_referidos_boletos.sql).
--
-- 1) TOKENS = las antiguas "monedas" + las antiguas "fichas", en un solo saldo (1 moneda = 1 token, 1 ficha = 1 token).
--    No se mueve ningún dato: el saldo se calcula sumando los dos libros (points_log − cupones − pet_spend + fichas_log).
--    Por eso points_of(), my_points() y fichas_of() devuelven el MISMO número y todas las funciones viejas siguen
--    funcionando: lo que antes daba monedas (videos, misiones, cuidar, juegos, niveles, referidos) ahora da tokens,
--    y lo que antes costaba monedas o fichas (tienda y vestidor de Colmillín, caja, ruleta, premios de la app,
--    ¡Cruzá! y Modo Reto) ahora cuesta tokens. Nadie pierde nada.
--    Como 1 ficha valía 2 monedas, los premios de la app que costaban fichas suben ×2 (una sola vez).
-- 2) CACAO: premios de verdad (sticker, llavero, peluche, boleto de Roatán) y ahora también los cupones de descuento
--    de la tienda (antes se pagaban con monedas). Precio nuevo en cacao = precio viejo × 5 (una sola vez).
-- 3) TOKENS → CACAO, en una sola dirección: tasa y tope semanal en settings 'tokens_cacao' (se editan en admin.html).
--    Por defecto 10 tokens = 1 cacao y máximo 150 cacao por semana por persona (week = 0 → sin límite).
--    Simulación y tiempos para cada premio: ../cacao_reglas.md
-- 4) El cambio "monedas → fichas" ya no existe (fichas_exchange avisa con un error claro).

-- ===== Ajustes =====
insert into public.settings (key, value) values ('tokens_cacao', '{"on":true,"rate":10,"week":150}') on conflict (key) do nothing;

do $$ begin
  alter table public.fichas_log drop constraint if exists fichas_log_kind_check;
  alter table public.fichas_log add constraint fichas_log_kind_check check (kind in ('welcome','daily','exchange','bet','win','refund','reto_bet','reto_win','mission','social','episode','care','goal','ach','buy','admin','cambio'));
  alter table public.cacao_log drop constraint if exists cacao_log_kind_check;
  alter table public.cacao_log add constraint cacao_log_kind_check check (kind in ('daily','streak','episode','mission','pet_level','record','game_level','medal','weekly','reto','cruza','redeem','refund','admin','cambio','cupon'));
end $$;
alter table public.coupons add column if not exists cacao int not null default 0;   -- cupones nuevos: se pagan con cacao (cost = 0 tokens)
create index if not exists cacao_log_cambio_idx on public.cacao_log (user_id, created_at) where kind = 'cambio';

-- ===== 1) Un solo saldo de tokens =====
create or replace function public.tokens_of(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select (coalesce((select sum(amount) from public.points_log where user_id = uid), 0)
        - coalesce((select sum(cost) from public.coupons where user_id = uid), 0)
        - coalesce((select sum(cost) from public.pet_spend where user_id = uid), 0)
        + coalesce((select sum(amount) from public.fichas_log where user_id = uid), 0))::int $$;
create or replace function public.points_of(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select public.tokens_of(uid) $$;
create or replace function public.fichas_of(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select public.tokens_of(uid) $$;
create or replace function public.my_points() returns int language sql stable security definer set search_path = '' as $$
  select public.tokens_of(auth.uid()) $$;
revoke all on function public.tokens_of(uuid) from public, anon, authenticated;

-- Precios: una sola vez (marca en settings)
do $$ begin
  if not exists (select 1 from public.settings where key = 'tokens_migr_v1') then
    update public.fichas_items set cost = least(100000, cost * 2);
    update public.rewards set cost = cost * 5;
    insert into public.settings (key, value) values ('tokens_migr_v1', now()::text);
  end if;
end $$;

-- El cambio de monedas por fichas ya no existe
create or replace function public.fichas_exchange(coins int) returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  raise exception 'Ya no hace falta cambiar: monedas y fichas ahora son tokens';
end $$;

-- ===== 2) Cupones de descuento: ahora con cacao =====
create or replace function public.redeem(rid integer) returns text language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c int; code text; cid bigint;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('cacao' || uid::text));
  select cost into c from public.rewards where id = rid and active;
  if c is null then raise exception 'Recompensa no válida'; end if;
  if public.cacao_of(uid) < c then raise exception 'Todavía no tienes cacao suficiente'; end if;
  code := 'HS-' || upper(substr(md5(gen_random_uuid()::text), 1, 6));
  insert into public.coupons (user_id, reward_id, cost, cacao, code) values (uid, rid, 0, c, code) returning id into cid;
  insert into public.cacao_log (user_id, amount, kind, ref) values (uid, -c, 'cupon', 'cupón ' || cid);
  return code;
end $$;

-- ===== 3) Tokens → cacao (una sola dirección, atómico, con tope semanal) =====
create or replace function public.tc_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select '{"on":true,"rate":10,"week":150}'::jsonb || coalesce(public.setting_json('tokens_cacao', null), '{}'::jsonb) $$;
create or replace function public.tc_week_from() returns timestamptz language sql stable set search_path = '' as $$
  select date_trunc('week', now() at time zone 'America/Tegucigalpa') at time zone 'America/Tegucigalpa' $$;
create or replace function public.tc_used(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select coalesce(sum(amount), 0)::int from public.cacao_log where user_id = uid and kind = 'cambio' and created_at >= public.tc_week_from() $$;
create or replace function public.tc_info(uid uuid) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare c jsonb := public.tc_cfg(); u int := case when uid is null then 0 else public.tc_used(uid) end; wk int := greatest(0, coalesce((c->>'week')::int, 150));
begin
  return jsonb_build_object('on', coalesce((c->>'on')::boolean, true), 'rate', greatest(1, coalesce((c->>'rate')::int, 10)), 'week', wk, 'used', u,
    'left', case when wk = 0 then null else greatest(0, wk - u) end);
end $$;

-- tokens = cuántos tokens cambiar (entero, múltiplo de la tasa). req = id del envío para que un doble toque no cobre dos veces.
create or replace function public.tokens_to_cacao(tokens int, req text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.tc_cfg(); rate int := greatest(1, coalesce((c->>'rate')::int, 10)); wk int := greatest(0, coalesce((c->>'week')::int, 150));
  got int; used int; tag text := case when req ~ '^[A-Za-z0-9_-]{8,64}$' then 'req:' || req end; prev int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if coalesce((c->>'on')::boolean, true) is not true then raise exception 'El cambio está cerrado por ahora'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  perform pg_advisory_xact_lock(hashtext('fichas' || uid::text));
  perform pg_advisory_xact_lock(hashtext('cacao' || uid::text));
  if tag is not null then
    select amount into prev from public.cacao_log where user_id = uid and kind = 'cambio' and ref = tag;
    if prev is not null then
      return jsonb_build_object('added', prev, 'repeat', true, 'tokens', public.tokens_of(uid), 'cacao', public.cacao_of(uid)) || jsonb_build_object('tc', public.tc_info(uid));
    end if;
  end if;
  if tokens is null or tokens <= 0 then raise exception 'La cantidad debe ser mayor que cero'; end if;
  if tokens % rate <> 0 then raise exception 'Cambia de % en % tokens', rate, rate; end if;
  got := tokens / rate;
  used := public.tc_used(uid);
  if wk > 0 and used + got > wk then raise exception 'Esta semana solo puedes cambiar % cacao más', greatest(0, wk - used); end if;
  if public.tokens_of(uid) < tokens then raise exception 'No tienes tokens suficientes'; end if;
  insert into public.fichas_log (user_id, amount, kind, ref) values (uid, -tokens, 'cambio', coalesce(tag, got || ' cacao'));
  insert into public.cacao_log (user_id, amount, kind, ref) values (uid, got, 'cambio', coalesce(tag, tokens || ' tokens'));
  return jsonb_build_object('added', got, 'spent', tokens, 'tokens', public.tokens_of(uid), 'cacao', public.cacao_of(uid), 'tc', public.tc_info(uid));
end $$;

-- ===== Estado: añade la info del cambio (también para quien no tiene cuenta) =====
create or replace function public.fichas_state_ref(dev text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); paid jsonb := '[]'::jsonb; news jsonb := '[]'::jsonb;
begin
  if uid is not null then
    perform public.ref_seen(uid, dev); paid := public.ref_tick(uid); perform public.ref_tk_award(uid);
    select coalesce(jsonb_agg(jsonb_build_object('n', n, 'num', num, 'friends', friends) order by n), '[]'::jsonb) into news from public.ref_tickets where user_id = uid and not seen;
    update public.ref_tickets set seen = true where user_id = uid and not seen;
  end if;
  return public.fichas_state() || jsonb_build_object('ref_paid', paid, 'ref_tk_new', news, 'tc', public.tc_info(uid),
    'coupons', (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'title', title, 'description', description, 'cost', cost) order by cost), '[]'::jsonb) from public.rewards where active));
end $$;

-- ===== Boleto de 1500 cacao: máximo 20 (boletos en la bolsa + metidos en el Giveaway, sin contar los de referidos) =====
create or replace function public.cacao_redeem(rid text, adult text, phone text, addr text, accept boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); rw public.cacao_rewards; n int; tk int; oid bigint; endt timestamptz;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if coalesce((select value from public.settings where key = 'cacao_real_on'), 'true') <> 'true' then raise exception 'Los canjes están cerrados por ahora'; end if;
  if accept is not true then raise exception 'Un adulto debe autorizar el canje'; end if;
  if coalesce((select last_sign_in_at from auth.users where id = uid), '-infinity') < now() - interval '5 minutes' then raise exception 'Un adulto debe volver a escribir la contraseña'; end if;
  if coalesce(trim(adult), '') !~ '\S{2,}' or coalesce(trim(phone), '') !~ '^[+0-9 ()-]{7,20}$' then raise exception 'Escribe el nombre y el teléfono del adulto responsable'; end if;
  perform pg_advisory_xact_lock(hashtext('cacao' || uid::text));
  select * into rw from public.cacao_rewards where id = rid and active for update;
  if rw.id is null then raise exception 'Premio no válido'; end if;
  if rw.stock is not null and rw.stock <= 0 then raise exception 'Premio agotado'; end if;
  select count(*) into n from public.cacao_orders where user_id = uid and reward_id = rid and status <> 'cancelado';
  if n >= rw.per_user then raise exception 'Ya canjeaste este premio el máximo de veces'; end if;
  if rw.kind = 'fisico' and coalesce(trim(addr), '') !~ '\S{5,}' then raise exception 'Escribe la dirección de entrega'; end if;
  if rw.kind = 'boleto' then
    begin endt := (select value from public.settings where key = 'giveaway_end')::timestamptz; exception when others then endt := '2027-01-30T05:59:59Z'; end;
    if endt is null then endt := '2027-01-30T05:59:59Z'; end if;
    if now() > endt then raise exception 'El Giveaway ya cerró: no se pueden canjear boletos'; end if;
    tk := coalesce((select tickets from public.pet_xp where user_id = uid), 0)
        + coalesce((select tickets - ref_tickets from public.prize_entries where user_id = uid and prize_id = coalesce((public.ref_cfg()->>'tk_prize')::int, 1)), 0);
    if tk >= 20 then raise exception 'Ya tienes el máximo de 20 boletos'; end if;
  end if;
  if public.cacao_of(uid) < rw.cost then raise exception 'No tienes cacao suficiente'; end if;
  if rw.stock is not null then update public.cacao_rewards set stock = stock - 1 where id = rw.id; end if;
  insert into public.cacao_orders (user_id, reward_id, cost, status, adult_name, adult_phone, address, user_seen)
    values (uid, rw.id, rw.cost, case when rw.kind = 'boleto' then 'entregado' else 'pendiente' end, left(trim(adult), 80), left(trim(phone), 30), left(nullif(trim(addr), ''), 300), true)
    returning id into oid;
  insert into public.cacao_log (user_id, amount, kind, ref) values (uid, -rw.cost, 'redeem', 'pedido ' || oid);
  if rw.kind = 'boleto' then
    insert into public.pet_xp (user_id) values (uid) on conflict do nothing;
    update public.pet_xp set tickets = tickets + 1 where user_id = uid;
    insert into public.ticket_log (user_id, amount, reason) values (uid, 1, 'Canje de cacao');
  end if;
  return jsonb_build_object('ok', true, 'order', oid, 'status', case when rw.kind = 'boleto' then 'entregado' else 'pendiente' end, 'cacao', public.cacao_of(uid));
end $$;

-- ===== Panel =====
create or replace function public.tc_admin() returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('cfg', public.tc_cfg(),
    'week', (select jsonb_build_object('cacao', coalesce(sum(amount), 0), 'users', count(distinct user_id), 'n', count(*)) from public.cacao_log where kind = 'cambio' and created_at >= public.tc_week_from()),
    'weeks', (select coalesce(jsonb_agg(x order by x.week desc), '[]'::jsonb) from (select date_trunc('week', created_at at time zone 'America/Tegucigalpa')::date week, sum(amount) cacao, count(distinct user_id) users
              from public.cacao_log where kind = 'cambio' and created_at > now() - interval '12 weeks' group by 1) x));
end $$;
create or replace function public.tc_admin_save(cfg jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare r int; w int;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  begin r := (cfg->>'rate')::int; w := (cfg->>'week')::int; exception when others then raise exception 'Escribe números enteros'; end;
  if r is null or r not between 1 and 1000 then raise exception 'La tasa debe ser de 1 a 1000 tokens por cacao'; end if;
  if w is null or w not between 0 and 100000 then raise exception 'El tope semanal debe ser de 0 a 100000 cacao (0 = sin límite)'; end if;
  insert into public.settings (key, value) values ('tokens_cacao', jsonb_build_object('on', coalesce((cfg->>'on')::boolean, true), 'rate', r, 'week', w)::text)
    on conflict (key) do update set value = excluded.value;
  return public.tc_admin();
end $$;

-- Panel de cupones: "cost" muestra el cacao pagado (los cupones viejos, en monedas, muestran su costo viejo)
create or replace function public.admin_coupons() returns table(id bigint, code text, reward text, cost integer, user_name text, email text, created_at timestamptz, used_at timestamptz)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query
  select c.id, c.code, r.title, case when c.cacao > 0 then c.cacao else c.cost end, p.name, u.email::text, c.created_at, c.used_at
  from public.coupons c join public.rewards r on r.id = c.reward_id
  join public.profiles p on p.id = c.user_id join auth.users u on u.id = c.user_id
  order by c.created_at desc limit 500;
end $$;

-- ===== Permisos =====
revoke all on function public.tc_cfg(), public.tc_used(uuid), public.tc_info(uuid), public.tokens_to_cacao(int, text), public.tc_admin(), public.tc_admin_save(jsonb),
  public.redeem(integer), public.fichas_exchange(int), public.cacao_redeem(text, text, text, text, boolean), public.fichas_state_ref(text) from public, anon;
revoke all on function public.tc_used(uuid), public.tc_info(uuid) from authenticated;
grant execute on function public.tokens_to_cacao(int, text), public.tc_admin(), public.tc_admin_save(jsonb), public.redeem(integer), public.fichas_exchange(int),
  public.cacao_redeem(text, text, text, text, boolean) to authenticated;
grant execute on function public.fichas_state_ref(text) to anon, authenticated;
grant execute on function public.tc_week_from() to authenticated;
