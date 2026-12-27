-- Honduras Secreta · Boletos del Giveaway de Roatán: números de boleto, boletos por referidos, recordatorios y sorteo.
-- Se puede correr más de una vez (después de 09_niveles.sql, 15_cacao.sql y 16_referidos.sql).
--
-- 1) NÚMERO DE BOLETO. Cada boleto (de nivel, misiones, juegos, cacao o referidos) tiene un número único al azar "HS-123456",
--    generado en el servidor con aleatoriedad segura (gen_random_bytes), sin repetirse. Nadie lo elige.
--    Los números se crean solos al escribir en ticket_log (+n crea n números, -n al meter boletos en un premio los asigna,
--    otro -n los anula). Los boletos que ya existían reciben su número con la migración de abajo.
-- 2) REFERIDOS. Un amigo es "válido" si entró con tu código, no está marcado (mismo teléfono o teléfono con varias cuentas)
--    y terminó al menos 1 partida validada en el servidor (game_end / Modo Reto con estado ok, o ¡Cruzá! guardada o perdida).
--    Cada 10 amigos válidos = 1 boleto que entra DIRECTO al Giveaway, hasta 6, aparte del máximo de 20 (total 26).
--    Solo hasta el cierre (setting giveaway_end = 29 de enero de 2027, 11:59 p. m. hora de Honduras).
--    El tope semanal de 16_referidos.sql (2 amigos premiados por semana) aplica solo a fichas y cacao, no a este conteo.
-- 3) RECORDATORIO. Quien invita puede avisar con push a un amigo que todavía no juega: 1 vez cada 24 h por amigo,
--    máximo 10 al día, y solo si el amigo tiene avisos activados.
-- 4) SORTEO. Solo admin y solo después del cierre: 1 ganador + 2 suplentes (personas distintas) entre los boletos metidos
--    en el Giveaway. El resultado se guarda una vez; repetirlo exige escribir un motivo y queda registrado.

-- ===== Ajustes =====
update public.settings set value = ('{"tk_per":10,"tk_max":6,"tk_prize":1,"nudge_day":10,"nudge_gap_h":24}'::jsonb || value::jsonb)::text where key = 'ref_cfg';

alter table public.referrals add column if not exists played_at timestamptz;   -- primera partida validada del amigo
alter table public.prize_entries add column if not exists ref_tickets int not null default 0;
do $$ begin
  alter table public.prize_entries add constraint prize_entries_ref_ck check (ref_tickets between 0 and 6 and ref_tickets <= tickets);
exception when duplicate_object then null; end $$;

-- ===== 1) Números de boleto =====
create table if not exists public.ticket_nums (
  id bigint generated always as identity primary key,
  num text not null unique check (num ~ '^HS-[0-9]{6}$'),
  user_id uuid not null references public.profiles(id) on delete cascade,
  src text not null check (src in ('nivel','misiones','juegos','cacao','referidos','otro')),
  reason text check (char_length(reason) <= 80),
  log_id bigint,
  prize_id bigint,                 -- null = en tu bolsa; con valor = metido en ese premio
  entered_at timestamptz,
  void_at timestamptz,             -- anulado (canje cancelado, ajuste)
  created_at timestamptz not null default now()
);
create index if not exists ticket_nums_user_idx on public.ticket_nums (user_id, created_at);
create index if not exists ticket_nums_prize_idx on public.ticket_nums (prize_id) where void_at is null;
alter table public.ticket_nums enable row level security;
revoke all on public.ticket_nums from anon, authenticated;

create or replace function public.ticket_num_new() returns text language plpgsql volatile security definer set search_path = '' as $$
declare v bigint; s text; i int := 0;
begin
  loop
    i := i + 1;
    if i > 50 then raise exception 'No se pudo generar un número de boleto'; end if;
    v := ('x' || encode(extensions.gen_random_bytes(4), 'hex'))::bit(32)::bigint;   -- 0 .. 2^32-1, aleatoriedad segura
    if v >= 4294800000 then continue; end if;                                       -- rechazo: evita sesgo del módulo
    s := 'HS-' || lpad((v % 900000 + 100000)::text, 6, '0');
    if not exists (select 1 from public.ticket_nums where num = s) then return s; end if;
  end loop;
end $$;

create or replace function public.ticket_src(reason text) returns text language sql immutable set search_path = '' as $$
  select case when reason ilike 'Nivel%' then 'nivel' when reason ilike 'Canje de cacao%' then 'cacao' when reason ilike 'Referidos%' then 'referidos'
    when reason ilike 'Misión%' then 'misiones' when reason ilike 'Juego%' or reason ilike 'Ruleta%' or reason ilike 'Ranking%' then 'juegos' else 'otro' end $$;

-- aplica un movimiento de ticket_log a los números (lo usan el disparador y la migración)
create or replace function public.ticket_nums_apply(uid uuid, amt int, why text, lid bigint) returns void language plpgsql security definer set search_path = '' as $$
declare k int; pid bigint;
begin
  if uid is null or coalesce(amt, 0) = 0 then return; end if;
  if amt > 0 then
    if why ilike 'Referidos%' then return; end if;   -- los de referidos los numera ref_tk_award (entran directo al Giveaway)
    for k in 1..least(amt, 100) loop
      insert into public.ticket_nums (num, user_id, src, reason, log_id) values (public.ticket_num_new(), uid, public.ticket_src(why), left(why, 80), lid);
    end loop;
  elsif why ~ '^Premio [0-9]+$' then
    pid := substring(why from 8)::bigint;
    update public.ticket_nums set prize_id = pid, entered_at = now()
     where id in (select id from public.ticket_nums where user_id = uid and prize_id is null and void_at is null order by created_at, id limit -amt);
  else
    update public.ticket_nums set void_at = now()
     where id in (select id from public.ticket_nums where user_id = uid and prize_id is null and void_at is null
                  order by (case when why ilike '%cacao%' and src = 'cacao' then 0 else 1 end), created_at desc, id desc limit -amt);
  end if;
end $$;

create or replace function public.ticket_log_nums() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  perform public.ticket_nums_apply(new.user_id, new.amount, new.reason, new.id);
  return new;
end $$;
drop trigger if exists ticket_log_nums on public.ticket_log;
create trigger ticket_log_nums after insert on public.ticket_log for each row execute function public.ticket_log_nums();
revoke all on function public.ticket_num_new(), public.ticket_nums_apply(uuid, int, text, bigint), public.ticket_log_nums() from anon, authenticated, public;

-- Migración idempotente: quien tiene boletos y todavía no tiene números los recibe (repitiendo su historial),
-- y luego se cuadra contra el saldo y lo metido en cada premio.
do $$
declare u uuid; l record; d int; e record;
begin
  for u in select distinct user_id from public.ticket_log where user_id not in (select user_id from public.ticket_nums) loop
    for l in select * from public.ticket_log where user_id = u order by created_at, id loop
      perform public.ticket_nums_apply(l.user_id, l.amount, l.reason, l.id);
    end loop;
  end loop;
  -- cuadre: boletos en la bolsa
  for u, d in select x.user_id, x.tickets - (select count(*) from public.ticket_nums n where n.user_id = x.user_id and n.prize_id is null and n.void_at is null)
      from public.pet_xp x loop
    if d > 0 then for i in 1..d loop insert into public.ticket_nums (num, user_id, src, reason) values (public.ticket_num_new(), u, 'otro', 'Migración'); end loop;
    elsif d < 0 then update public.ticket_nums set void_at = now() where id in (select id from public.ticket_nums where user_id = u and prize_id is null and void_at is null order by created_at desc limit -d); end if;
  end loop;
  -- cuadre: boletos metidos en premios (sin contar los de referidos)
  for e in select * from public.prize_entries loop
    d := (e.tickets - e.ref_tickets) - (select count(*) from public.ticket_nums n where n.user_id = e.user_id and n.prize_id = e.prize_id and n.void_at is null and n.src <> 'referidos');
    if d > 0 then for i in 1..d loop insert into public.ticket_nums (num, user_id, src, reason, prize_id, entered_at) values (public.ticket_num_new(), e.user_id, 'otro', 'Migración', e.prize_id, now()); end loop; end if;
  end loop;
end $$;

-- Mis boletos con su número y de dónde salió cada uno
create or replace function public.ticket_nums_mine() returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); pid bigint := coalesce((public.ref_cfg()->>'tk_prize')::int, 1);
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  return jsonb_build_object('giveaway', pid,
    'list', coalesce((select jsonb_agg(jsonb_build_object('num', n.num, 'src', n.src, 'reason', n.reason, 'prize', n.prize_id, 'at', n.created_at,
        'title', p.title, 'title_en', p.title_en) order by n.prize_id nulls first, n.created_at desc)
      from public.ticket_nums n left join public.prizes p on p.id = n.prize_id where n.user_id = uid and n.void_at is null), '[]'::jsonb),
    'ref', coalesce((select ref_tickets from public.prize_entries where prize_id = pid and user_id = uid), 0),
    'in_giveaway', coalesce((select count(*) from public.ticket_nums where user_id = uid and prize_id = pid and void_at is null), 0));
end $$;

-- Meter boletos: el máximo de 20 por persona NO cuenta los de referidos (máximo total 20 + 6)
create or replace function public.prize_enter(pid bigint, n int default 1)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); p public.prizes; r public.pet_xp; mine int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into p from public.prizes where id = pid;
  if p.id is null or p.status = 'oculto' then raise exception 'Premio no encontrado'; end if;
  if p.status <> 'abierto' then raise exception 'Este premio todavía no recibe boletos'; end if;
  if p.ends_at is not null and p.ends_at < public.hn_today() then raise exception 'Ya cerró la participación'; end if;
  insert into public.pet_xp (user_id) values (uid) on conflict do nothing;
  select * into r from public.pet_xp where user_id = uid for update;
  if r.level < p.min_level then raise exception 'Se desbloquea en el nivel %', p.min_level; end if;
  n := greatest(1, least(coalesce(n, 1), 20));
  if r.tickets < n then raise exception 'No tienes boletos suficientes'; end if;
  mine := coalesce((select tickets - ref_tickets from public.prize_entries where prize_id = pid and user_id = uid), 0);
  if mine + n > p.max_tickets then raise exception 'Máximo % boletos por persona en este premio', p.max_tickets; end if;
  update public.pet_xp set tickets = tickets - n where user_id = uid;
  insert into public.ticket_log (user_id, amount, reason) values (uid, -n, 'Premio ' || pid);
  insert into public.prize_entries (prize_id, user_id, tickets) values (pid, uid, n)
    on conflict (prize_id, user_id) do update set tickets = public.prize_entries.tickets + n, updated_at = now();
  return public.lvl_state();
end $$;

create or replace function public.prize_list()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  return coalesce((select jsonb_agg(to_jsonb(p) || jsonb_build_object(
      'mine', coalesce((select e.tickets from public.prize_entries e where e.prize_id = p.id and e.user_id = uid), 0),
      'ref', coalesce((select e.ref_tickets from public.prize_entries e where e.prize_id = p.id and e.user_id = uid), 0),
      'people', (select count(*) from public.prize_entries e where e.prize_id = p.id),
      'total', coalesce((select sum(e.tickets) from public.prize_entries e where e.prize_id = p.id), 0)) order by p.sort, p.id)
    from public.prizes p where p.status <> 'oculto'), '[]'::jsonb);
end $$;

-- ===== Avisos push en cola (los manda la función push-send, modo "queue", y también en cada corrida del horario) =====
create table if not exists public.push_queue (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  kind text not null check (char_length(kind) <= 30),
  t_es text not null check (char_length(t_es) <= 80), b_es text check (char_length(b_es) <= 160),
  t_en text not null check (char_length(t_en) <= 80), b_en text check (char_length(b_en) <= 160),
  url text not null default './#colmillin' check (char_length(url) <= 120),
  created_at timestamptz not null default now(), sent_at timestamptz, ok boolean
);
create index if not exists push_queue_pending_idx on public.push_queue (created_at) where sent_at is null;
alter table public.push_queue enable row level security;
revoke all on public.push_queue from anon, authenticated;

create or replace function public.push_flush() returns bigint language plpgsql security definer set search_path = '' as $$
declare k text := (select decrypted_secret from vault.decrypted_secrets where name = 'push_cron_key');
begin
  if k is null or not exists (select 1 from public.push_queue where sent_at is null) then return null; end if;
  return net.http_post(url := 'https://aicwdhnqlcopllqkcmzk.supabase.co/functions/v1/push-send',
    headers := jsonb_build_object('Content-Type', 'application/json', 'x-cron-key', k),
    body := '{"mode":"queue"}'::jsonb, timeout_milliseconds := 20000);
exception when others then raise warning 'push_flush: %', sqlerrm; return null;
end $$;
revoke all on function public.push_flush() from anon, authenticated, public;

-- avisos guardados para mostrar en la app (boleto ganado por referidos)
create table if not exists public.ref_tickets (
  user_id uuid not null references public.profiles(id) on delete cascade,
  n int not null check (n between 1 and 6),
  prize_id bigint not null,
  num text not null,
  friends int not null,
  seen boolean not null default false,
  created_at timestamptz not null default now(),
  primary key (user_id, n)
);
alter table public.ref_tickets enable row level security;
revoke all on public.ref_tickets from anon, authenticated;

-- ===== 2) Boletos por referidos =====
create or replace function public.ref_valid_count(inv uuid) returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.referrals where inviter = inv and flagged is null and played_at is not null $$;

create or replace function public.ref_tk_award(inv uuid) returns int language plpgsql security definer set search_path = '' as $$
declare rc jsonb := public.ref_cfg(); per int := greatest(1, coalesce((rc->>'tk_per')::int, 10)); mx int := least(6, greatest(0, coalesce((rc->>'tk_max')::int, 6)));
  pid bigint := coalesce((rc->>'tk_prize')::int, 1); endt timestamptz; v int; have int; target int; k int; s text; got int := 0; pst text;
begin
  if inv is null then return 0; end if;
  perform pg_advisory_xact_lock(hashtext('reftk:' || inv::text));
  begin endt := (select value from public.settings where key = 'giveaway_end')::timestamptz; exception when others then endt := '2027-01-30T05:59:59Z'; end;
  if endt is null then endt := '2027-01-30T05:59:59Z'; end if;
  if now() > endt then return 0; end if;
  select status into pst from public.prizes where id = pid;
  if pst is null or pst not in ('proximamente','abierto') then return 0; end if;
  v := public.ref_valid_count(inv);
  target := least(mx, v / per);
  select coalesce(max(n), 0) into have from public.ref_tickets where user_id = inv;
  if target <= have then return 0; end if;
  for k in have + 1 .. target loop
    s := public.ticket_num_new();
    insert into public.ref_tickets (user_id, n, prize_id, num, friends) values (inv, k, pid, s, k * per) on conflict do nothing;
    if not found then continue; end if;
    insert into public.ticket_nums (num, user_id, src, reason, prize_id, entered_at) values (s, inv, 'referidos', 'Referidos: ' || (k * per) || ' amigos', pid, now());
    insert into public.prize_entries (prize_id, user_id, tickets, ref_tickets) values (pid, inv, 1, 1)
      on conflict (prize_id, user_id) do update set tickets = public.prize_entries.tickets + 1, ref_tickets = public.prize_entries.ref_tickets + 1, updated_at = now();
    insert into public.ticket_log (user_id, amount, reason) values (inv, 1, left('Referidos: ' || (k * per) || ' amigos (directo al Giveaway)', 80));
    insert into public.push_queue (user_id, kind, t_es, b_es, t_en, b_en, url) values (inv, 'ref_ticket',
      '🎟️ ¡Ganaste un boleto para Roatán!', left((k * per) || ' amigos ya jugaron con tu código. Tu boleto ' || s || ' ya está en el sorteo.', 160),
      '🎟️ You won a Roatán ticket!', left((k * per) || ' friends already played with your code. Your ticket ' || s || ' is in the draw.', 160), './#juegos');
    got := got + 1;
  end loop;
  if got > 0 then perform public.push_flush(); end if;
  return got;
end $$;

-- El amigo terminó una partida validada: queda "ya jugó" y se revisan los boletos de quien invitó
create or replace function public.ref_played(fr uuid) returns void language plpgsql security definer set search_path = '' as $$
declare r public.referrals;
begin
  select * into r from public.referrals where friend = fr;
  if r.id is null or r.played_at is not null then return; end if;
  -- revisión de teléfono también al jugar: si el amigo usa un teléfono de quien invita, no cuenta
  if r.flagged is null and exists (select 1 from public.ref_devices a join public.ref_devices b on a.dev = b.dev where a.user_id = r.inviter and b.user_id = fr) then
    update public.referrals set flagged = 'mismo teléfono que quien invita' where id = r.id;
  end if;
  update public.referrals set played_at = now() where id = r.id and played_at is null;
  if found then perform public.ref_tk_award(r.inviter); end if;
end $$;

create or replace function public.ref_on_game() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  begin
    if new.status = 'ok' and old.status is distinct from 'ok' and exists (select 1 from public.referrals where friend = new.user_id and played_at is null) then
      perform public.ref_played(new.user_id);
    end if;
  exception when others then raise warning 'ref_on_game: %', sqlerrm; end;
  return new;
end $$;
drop trigger if exists ref_on_game on public.game_runs;
create trigger ref_on_game after update of status on public.game_runs for each row execute function public.ref_on_game();

create or replace function public.ref_on_cruza() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  begin
    if new.kind = 'cruza' and new.status in ('cashed','lost') and old.status = 'open' and exists (select 1 from public.referrals where friend = new.user_id and played_at is null) then
      perform public.ref_played(new.user_id);
    end if;
  exception when others then raise warning 'ref_on_cruza: %', sqlerrm; end;
  return new;
end $$;
drop trigger if exists ref_on_cruza on public.fichas_runs;
create trigger ref_on_cruza after update of status on public.fichas_runs for each row execute function public.ref_on_cruza();
revoke all on function public.ref_valid_count(uuid), public.ref_tk_award(uuid), public.ref_played(uuid), public.ref_on_game(), public.ref_on_cruza() from anon, authenticated, public;

-- referidos que ya existían y ya jugaron (idempotente)
update public.referrals r set played_at = coalesce(
    (select min(g.ended_at) from public.game_runs g where g.user_id = r.friend and g.status = 'ok'),
    (select min(f.ended_at) from public.fichas_runs f where f.user_id = r.friend and f.kind = 'cruza' and f.status in ('cashed','lost')))
 where r.played_at is null and (exists (select 1 from public.game_runs g where g.user_id = r.friend and g.status = 'ok')
   or exists (select 1 from public.fichas_runs f where f.user_id = r.friend and f.kind = 'cruza' and f.status in ('cashed','lost')));
select public.ref_tk_award(x.inviter) from (select distinct inviter from public.referrals where played_at is not null) x;

-- ===== 3) Recordarle a un amigo que juegue =====
create table if not exists public.ref_nudges (
  id bigint generated always as identity primary key,
  ref_id bigint not null references public.referrals(id) on delete cascade,
  inviter uuid not null references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now()
);
create index if not exists ref_nudges_inv_idx on public.ref_nudges (inviter, created_at desc);
create index if not exists ref_nudges_ref_idx on public.ref_nudges (ref_id, created_at desc);
alter table public.ref_nudges enable row level security;
revoke all on public.ref_nudges from anon, authenticated;

create or replace function public.ref_nudges_today(uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.ref_nudges where inviter = uid and (created_at at time zone 'America/Tegucigalpa')::date = public.hn_today() $$;

create or replace function public.ref_nudge(rid bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.referrals; rc jsonb := public.ref_cfg(); gap int := greatest(1, coalesce((rc->>'nudge_gap_h')::int, 24));
  mx int := greatest(0, coalesce((rc->>'nudge_day')::int, 10)); nk text;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('refnudge:' || uid::text));
  select * into r from public.referrals where id = rid and inviter = uid;
  if r.id is null then raise exception 'Amigo no encontrado'; end if;
  if r.flagged is not null then raise exception 'Este amigo no cuenta para premios'; end if;
  if r.played_at is not null then raise exception 'Tu amigo ya jugó'; end if;
  if not exists (select 1 from public.push_subs where user_id = r.friend and enabled) then raise exception 'No tiene avisos activados'; end if;
  if exists (select 1 from public.ref_nudges where ref_id = rid and created_at > now() - make_interval(hours => gap)) then raise exception 'Ya le recordaste hoy'; end if;
  if public.ref_nudges_today(uid) >= mx then raise exception 'Llegaste al máximo de % recordatorios de hoy', mx; end if;
  insert into public.ref_nudges (ref_id, inviter) values (rid, uid);
  nk := left(public.game_nick_of(uid), 20);
  insert into public.push_queue (user_id, kind, t_es, b_es, t_en, b_en, url) values (r.friend, 'ref_nudge',
    left('🦜 ' || nk || ' te espera en Honduras Secreta', 80), 'Juega 1 partida con Colmillín y ayudas a tu amigo a ganar un boleto para Roatán.',
    left('🦜 ' || nk || ' is waiting for you in Honduras Secreta', 80), 'Play 1 game with Colmillín and help your friend win a Roatán ticket.', './#juegos');
  perform public.push_flush();
  return jsonb_build_object('ok', true, 'left', greatest(0, mx - public.ref_nudges_today(uid)));
end $$;

-- ===== Pantalla "Invita amigos" (amplía la de 16_referidos.sql) =====
create or replace function public.ref_status(dev text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); my jsonb; rc jsonb := public.ref_cfg(); paid jsonb; act int; v int; per int; mx int; tk int; endt timestamptz; news jsonb; gap int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform public.ref_seen(uid, dev);
  paid := public.ref_tick(uid);
  perform public.ref_tk_award(uid);
  my := public.ref_my();
  per := greatest(1, coalesce((rc->>'tk_per')::int, 10)); mx := least(6, coalesce((rc->>'tk_max')::int, 6)); gap := greatest(1, coalesce((rc->>'nudge_gap_h')::int, 24));
  begin endt := (select value from public.settings where key = 'giveaway_end')::timestamptz; exception when others then endt := '2027-01-30T05:59:59Z'; end;
  select count(*) into act from public.referrals where inviter = uid and flagged is null and active_at is not null;
  v := public.ref_valid_count(uid);
  tk := (select count(*) from public.ref_tickets where user_id = uid);
  select coalesce(jsonb_agg(jsonb_build_object('n', n, 'num', num, 'friends', friends) order by n), '[]'::jsonb) into news from public.ref_tickets where user_id = uid and not seen;
  update public.ref_tickets set seen = true where user_id = uid and not seen;
  return my || jsonb_build_object('cfg', rc - 'dev_max', 'active', act, 'paid', paid,
    'tk', jsonb_build_object('valid', v, 'per', per, 'max', mx, 'won', tk, 'next', case when tk >= mx then 0 else per - (v - tk * per) end,
      'prog', case when tk >= mx then per else least(per, v - tk * per) end, 'open', now() <= endt, 'ends', endt,
      'nums', (select coalesce(jsonb_agg(num order by n), '[]'::jsonb) from public.ref_tickets where user_id = uid),
      'pending', (select count(*) from public.referrals where inviter = uid and flagged is null and played_at is null),
      'nudges_left', greatest(0, coalesce((rc->>'nudge_day')::int, 10) - public.ref_nudges_today(uid)), 'new', news),
    'goals', jsonb_build_array(jsonb_build_object('n', 3, 'item', 't_embajador', 'done', act >= 3), jsonb_build_object('n', 5, 'item', 'p_embajador', 'done', act >= 5),
      jsonb_build_object('n', 10, 'item', 'f_embajador', 'cacao', coalesce((rc->>'goal10_cacao')::int, 50), 'done', act >= 10)),
    'week_paid', (select count(*) from public.referrals where inviter = uid and act_inv_at >= public.game_week_from() and cacao_inviter > 0),
    'friends', coalesce((select jsonb_agg(jsonb_build_object('rid', r.id, 'nick', public.game_nick_of(r.friend), 'av', public.game_av_of(r.friend), 'at', r.created_at,
        'lvl', coalesce((select level from public.pet_xp where user_id = r.friend), 1), 'days', public.ref_days_of(r.friend),
        'played', r.played_at is not null,
        'push', exists (select 1 from public.push_subs s where s.user_id = r.friend and s.enabled),
        'nudged', exists (select 1 from public.ref_nudges z where z.ref_id = r.id and z.created_at > now() - make_interval(hours => gap)),
        'active', r.active_at is not null, 'l10', r.l10_at is not null, 'waiting', r.active_at is not null and r.act_inv_at is null,
        'blocked', r.flagged is not null, 'cacao', r.cacao_inviter, 'fichas', r.fichas_inviter) order by (r.played_at is null and r.flagged is null) desc, r.created_at desc)
      from public.referrals r where r.inviter = uid), '[]'::jsonb),
    'me_friend', (select jsonb_build_object('active', r.active_at is not null, 'l10', r.l10_at is not null, 'cacao', r.cacao_friend, 'fichas', r.fichas_friend, 'blocked', r.flagged is not null, 'played', r.played_at is not null)
      from public.referrals r where r.friend = uid));
end $$;

-- fichas_state_ref también avisa en la app del boleto nuevo por referidos
create or replace function public.fichas_state_ref(dev text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); paid jsonb := '[]'::jsonb; news jsonb := '[]'::jsonb;
begin
  if uid is not null then
    perform public.ref_seen(uid, dev); paid := public.ref_tick(uid); perform public.ref_tk_award(uid);
    select coalesce(jsonb_agg(jsonb_build_object('n', n, 'num', num, 'friends', friends) order by n), '[]'::jsonb) into news from public.ref_tickets where user_id = uid and not seen;
    update public.ref_tickets set seen = true where user_id = uid and not seen;
  end if;
  return public.fichas_state() || jsonb_build_object('ref_paid', paid, 'ref_tk_new', news);
end $$;

-- Panel: por usuario, referidos válidos, pendientes y boletos ganados
create or replace function public.ref_admin() returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('cfg', public.ref_cfg(),
    'top', (select coalesce(jsonb_agg(x order by x.total desc), '[]'::jsonb) from (select r.inviter user_id, p.name, public.game_nick_of(r.inviter) nick, count(*) total,
        count(*) filter (where r.active_at is not null and r.flagged is null) active, count(*) filter (where r.l10_at is not null and r.flagged is null) l10,
        count(*) filter (where r.played_at is not null and r.flagged is null) valid, count(*) filter (where r.played_at is null and r.flagged is null) pending,
        (select count(*) from public.ref_tickets t where t.user_id = r.inviter) tk,
        count(*) filter (where r.flagged is not null) flagged, sum(r.cacao_inviter) cacao, sum(r.fichas_inviter) fichas
      from public.referrals r join public.profiles p on p.id = r.inviter group by r.inviter, p.name order by count(*) desc limit 50) x),
    'list', (select coalesce(jsonb_agg(x order by x.at desc), '[]'::jsonb) from (select r.id, r.created_at at, a.name inviter, public.game_nick_of(r.inviter) inviter_nick, b.name friend,
        public.game_nick_of(r.friend) friend_nick, r.flagged, r.active_at, r.act_inv_at, r.l10_at, r.played_at, r.cacao_inviter, r.cacao_friend, r.fichas_inviter, r.fichas_friend, r.coins_inviter, r.coins_friend,
        coalesce((select level from public.pet_xp where user_id = r.friend), 1) friend_lvl
      from public.referrals r join public.profiles a on a.id = r.inviter join public.profiles b on b.id = r.friend order by r.created_at desc limit 300) x));
end $$;

-- ===== 4) Sorteo del Giveaway (solo admin, solo después del cierre) =====
create table if not exists public.giveaway_draws (
  id bigint generated always as identity primary key,
  prize_id bigint not null,
  drawn_at timestamptz not null default now(),
  total int not null, people int not null,
  pool_hash text not null,                 -- md5 de todos los números ordenados: permite comprobar qué boletos participaron
  rnd text not null,                       -- bytes aleatorios usados (hex), para auditar
  picks jsonb not null,                    -- [{rank, num, user_id, idx}] rank 1 = ganador, 2 y 3 = suplentes
  status text not null default 'vigente' check (status in ('vigente','repetido')),
  reason text check (char_length(reason) <= 300),
  by_user uuid
);
create unique index if not exists giveaway_draws_one on public.giveaway_draws (prize_id) where status = 'vigente';
alter table public.giveaway_draws enable row level security;
revoke all on public.giveaway_draws from anon, authenticated;

create or replace function public.giveaway_end_at() returns timestamptz language plpgsql stable security definer set search_path = '' as $$
declare t timestamptz;
begin
  begin t := (select value from public.settings where key = 'giveaway_end')::timestamptz; exception when others then t := null; end;
  return coalesce(t, '2027-01-30T05:59:59Z'::timestamptz);
end $$;

create or replace function public.giveaway_rand(n bigint, out v bigint, out hx text) language plpgsql volatile security definer set search_path = '' as $$
declare b bytea; lim bigint;
begin
  lim := (9223372036854775807 / n) * n;
  loop
    b := extensions.gen_random_bytes(8);
    v := ('x' || encode(b, 'hex'))::bit(64)::bigint & 9223372036854775807;
    hx := encode(b, 'hex');
    exit when v < lim;
  end loop;
  v := v % n;
end $$;
revoke all on function public.giveaway_rand(bigint) from anon, authenticated, public;

create or replace function public.giveaway_admin(pid bigint default null) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare p bigint := coalesce(pid, (public.ref_cfg()->>'tk_prize')::bigint, 1); e timestamptz := public.giveaway_end_at();
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('prize', (select jsonb_build_object('id', id, 'title', title, 'status', status, 'stock', stock) from public.prizes where id = p),
    'ends', e, 'can_draw', now() > e,
    'total', (select count(*) from public.ticket_nums where prize_id = p and void_at is null),
    'people', (select count(distinct user_id) from public.ticket_nums where prize_id = p and void_at is null),
    'by_src', (select coalesce(jsonb_object_agg(src, c), '{}'::jsonb) from (select src, count(*) c from public.ticket_nums where prize_id = p and void_at is null group by src) s),
    'sample', (select coalesce(jsonb_agg(num), '[]'::jsonb) from (select num from public.ticket_nums where prize_id = p and void_at is null order by random() limit 120) s),
    'draws', (select coalesce(jsonb_agg(jsonb_build_object('id', d.id, 'at', d.drawn_at, 'total', d.total, 'people', d.people, 'status', d.status, 'reason', d.reason, 'hash', d.pool_hash, 'rnd', d.rnd,
        'picks', (select jsonb_agg(k || jsonb_build_object('nick', public.game_nick_of((k->>'user_id')::uuid), 'name', pr.name, 'email', u.email,
              'adult', w.adult_name, 'phone', w.adult_phone) order by (k->>'rank')::int)
          from jsonb_array_elements(d.picks) k left join public.profiles pr on pr.id = (k->>'user_id')::uuid left join auth.users u on u.id = (k->>'user_id')::uuid
          left join lateral (select adult_name, adult_phone from public.prize_draws x where x.prize_id = d.prize_id and x.user_id = (k->>'user_id')::uuid and x.status <> 'anulado' order by x.id desc limit 1) w on true)
        ) order by d.id desc), '[]'::jsonb) from public.giveaway_draws d where d.prize_id = p));
end $$;

create or replace function public.giveaway_draw(pid bigint default null, why text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p public.prizes; pp bigint := coalesce(pid, (public.ref_cfg()->>'tk_prize')::bigint, 1); old public.giveaway_draws; tot int; ppl int; h text;
  picks jsonb := '[]'::jsonb; excl uuid[] := '{}'; rk int; n int; rr record; t record; rx text := ''; did bigint;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if now() <= public.giveaway_end_at() then raise exception 'El sorteo solo se puede hacer después del cierre (29 de enero, 11:59 p. m. hora de Honduras)'; end if;
  select * into p from public.prizes where id = pp for update;
  if p.id is null then raise exception 'Premio no encontrado'; end if;
  select * into old from public.giveaway_draws where prize_id = pp and status = 'vigente';
  if old.id is not null and char_length(trim(coalesce(why, ''))) < 5 then raise exception 'El sorteo ya se hizo. Para repetirlo escribe el motivo'; end if;
  select count(*), count(distinct user_id), md5(coalesce(string_agg(num, ',' order by num), '')) into tot, ppl, h from public.ticket_nums where prize_id = pp and void_at is null;
  if tot = 0 then raise exception 'No hay boletos en este sorteo'; end if;
  if old.id is not null then
    update public.giveaway_draws set status = 'repetido' where id = old.id;
    update public.prize_draws set status = 'anulado', note = left('Sorteo repetido: ' || trim(why), 300) where prize_id = pp and status in ('ganador','reclamado') and picked_at >= old.drawn_at - interval '1 minute';
  end if;
  -- 1 ganador + 2 suplentes, personas distintas. Cada boleto vale lo mismo.
  for rk in 1..3 loop
    select count(*) into n from public.ticket_nums where prize_id = pp and void_at is null and not (user_id = any(excl));
    exit when n = 0;
    select * into rr from public.giveaway_rand(n);
    select num, user_id into t from public.ticket_nums where prize_id = pp and void_at is null and not (user_id = any(excl)) order by num offset rr.v limit 1;
    picks := picks || jsonb_build_object('rank', rk, 'num', t.num, 'user_id', t.user_id, 'idx', rr.v, 'of', n);
    excl := excl || t.user_id; rx := rx || case when rx = '' then '' else ',' end || rr.hx;
  end loop;
  insert into public.giveaway_draws (prize_id, total, people, pool_hash, rnd, picks, reason, by_user)
    values (pp, tot, ppl, h, rx, picks, nullif(left(trim(coalesce(why, '')), 300), ''), auth.uid()) returning id into did;
  -- el ganador recibe el premio en "Mis premios" (lo reclama un adulto, como los demás premios)
  insert into public.prize_draws (prize_id, user_id, seed, pick, total, pool, picked_by)
    values (pp, (picks->0->>'user_id')::uuid, 'giveaway:' || did || ':' || rx, (picks->0->>'idx')::bigint, tot, jsonb_build_object('hash', h, 'num', picks->0->>'num', 'draw', did), auth.uid());
  update public.prizes set status = 'sorteado' where id = pp;
  return public.giveaway_admin(pp);
end $$;

-- el sorteo general no se usa para el Giveaway (tiene su propio sorteo con números)
create or replace function public.admin_prize_draw(pid bigint)
 returns jsonb language plpgsql security definer set search_path = '' as $function$
declare p public.prizes; seed text := gen_random_uuid()::text; rnd int := 0; pool jsonb; total bigint; pick bigint; acc bigint; e jsonb; winner uuid;
  have int; excl uuid[] := '{}'; out jsonb := '[]'::jsonb;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if pid = coalesce((public.ref_cfg()->>'tk_prize')::bigint, 1) then raise exception 'El Giveaway de Roatán se sortea con el botón «Hacer sorteo» (números de boleto)'; end if;
  select * into p from public.prizes where id = pid for update;
  if p.id is null then raise exception 'Premio no encontrado'; end if;
  if p.is_example then raise exception 'Es un premio de ejemplo: cámbialo por uno real antes de sortear'; end if;
  if p.status not in ('abierto','cerrado','sorteado') then raise exception 'Primero abre o cierra el premio'; end if;
  excl := coalesce((select array_agg(user_id) from public.prize_draws where prize_id = pid and status <> 'anulado' and user_id is not null), '{}');
  have := (select count(*) from public.prize_draws where prize_id = pid and status <> 'anulado');
  if have >= p.stock then raise exception 'Ya se sortearon todas las unidades de este premio'; end if;
  while have < p.stock loop
    select jsonb_agg(jsonb_build_object('u', e.user_id, 't', e.tickets) order by e.created_at, e.user_id), sum(e.tickets) into pool, total
      from public.prize_entries e where e.prize_id = pid and not (e.user_id = any(excl));
    if coalesce(total, 0) = 0 then exit; end if;
    rnd := rnd + 1;
    pick := ('x' || substr(md5(seed || ':' || rnd), 1, 15))::bit(60)::bigint % total;
    acc := 0; winner := null;
    for e in select * from jsonb_array_elements(pool) loop
      acc := acc + (e->>'t')::bigint;
      if pick < acc then winner := (e->>'u')::uuid; exit; end if;
    end loop;
    insert into public.prize_draws (prize_id, user_id, seed, pick, total, pool, picked_by) values (pid, winner, seed || ':' || rnd, pick, total, pool, auth.uid());
    excl := excl || winner; have := have + 1;
    out := out || jsonb_build_object('user', winner, 'pick', pick, 'total', total);
  end loop;
  if jsonb_array_length(out) = 0 then raise exception 'No hay participantes'; end if;
  update public.prizes set status = 'sorteado' where id = pid;
  return out;
end $function$;

-- "En premios" también cuenta los boletos de referidos que ya entraron al Giveaway aunque esté en "Próximamente"
create or replace function public.lvl_state()
 returns jsonb language plpgsql security definer set search_path = '' as $function$
declare uid uuid := auth.uid(); r public.pet_xp; cur public.pet_levels; nxt public.pet_levels; d date := public.hn_today();
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  insert into public.pet_xp (user_id) values (uid) on conflict do nothing;
  select * into r from public.pet_xp where user_id = uid;
  select * into cur from public.pet_levels where lvl = r.level;
  select * into nxt from public.pet_levels where lvl > r.level order by lvl limit 1;
  return jsonb_build_object('xp', r.xp, 'level', r.level, 'name', cur.name, 'name_en', cur.name_en, 'icon', cur.icon,
    'xp_from', coalesce(cur.xp, 0), 'xp_to', nxt.xp, 'max', nxt.lvl is null,
    'today', case when r.day = d then r.today else 0 end, 'cap', public.setting_int('xp_daily_cap', 150),
    'tickets', r.tickets, 'gift_boxes', r.gift_boxes, 'seen_level', r.seen_level,
    'tickets_in', coalesce((select sum(e.tickets) from public.prize_entries e join public.prizes p on p.id = e.prize_id where e.user_id = uid and p.status in ('proximamente','abierto','cerrado')), 0),
    'wins', coalesce((select jsonb_agg(jsonb_build_object('id', w.id, 'prize_id', w.prize_id, 'title', p.title, 'title_en', p.title_en, 'status', w.status, 'partner', p.partner, 'claimed', w.adult_name is not null) order by w.picked_at desc)
      from public.prize_draws w join public.prizes p on p.id = w.prize_id where w.user_id = uid and w.status <> 'anulado'), '[]'::jsonb));
end $function$;

-- ===== Texto del premio =====
update public.prizes set
  descr = 'Sorteo de viaje a Roatán: ferry ida y vuelta, 3 días y 2 noches de hotel con desayuno incluido, y transporte ida y vuelta al aeropuerto. Lleva a Colmillín al nivel 15 y mete tus boletos, o gánalos invitando amigos. Sorteo el 30 de enero. Gratis, sin compra. Aplican bases.',
  descr_en = 'Roatán trip giveaway: round-trip ferry, 3 days and 2 nights at a hotel with breakfast included, and round-trip airport transfer. Take Colmillín to level 15 and enter your tickets, or win them by inviting friends. Draw on January 30. Free, no purchase. Rules apply.'
where id = 1;

revoke all on function public.ref_nudges_today(uuid), public.giveaway_end_at() from anon, authenticated, public;
revoke all on function public.ticket_nums_mine(), public.ref_nudge(bigint), public.ref_status(text), public.fichas_state_ref(text), public.giveaway_admin(bigint), public.giveaway_draw(bigint, text),
  public.prize_enter(bigint, int), public.prize_list(), public.ref_admin(), public.admin_prize_draw(bigint) from public, anon;
grant execute on function public.ticket_nums_mine(), public.ref_nudge(bigint), public.ref_status(text), public.fichas_state_ref(text), public.giveaway_admin(bigint), public.giveaway_draw(bigint, text),
  public.prize_enter(bigint, int), public.ref_admin(), public.admin_prize_draw(bigint) to authenticated;
grant execute on function public.prize_list() to anon, authenticated;

-- ===== Bases del sorteo (solo cambia los puntos 2 y 4 si siguen con el texto original) =====
update public.prize_rules set body = replace(replace(body,
  '2. Los boletos se ganan al subir de nivel a Colmillín y con misiones especiales dentro de la app.',
  '2. Los boletos se ganan al subir de nivel a Colmillín, con misiones especiales y juegos, canjeando cacao y por referidos: cada 10 amigos que entran con tu código y juegan al menos 1 partida dan 1 boleto que entra solo al Giveaway de Roatán (máximo 6 por referidos, aparte del máximo de 20; en total 26 por persona). Las cuentas desde el mismo teléfono no cuentan.'),
  '4. El sorteo se hace al azar en el servidor, después de la fecha límite. Cada boleto es una oportunidad. Queda un registro auditable de cada sorteo.',
  '4. Cada boleto tiene un número único al azar (por ejemplo HS-482193) que genera el servidor; nadie lo elige y no se repite. El sorteo se hace en el servidor con aleatoriedad segura, después de la fecha límite: se eligen 1 ganador y 2 suplentes (personas distintas) entre todos los boletos del premio. Cada boleto es una oportunidad. El resultado (fecha, total de boletos y números ganadores) se guarda una sola vez; si hubiera que repetirlo, queda registrado con el motivo.'),
  updated_at = now()
where id = 1 and body like '%2. Los boletos se ganan al subir de nivel a Colmillín y con misiones especiales dentro de la app.%';
