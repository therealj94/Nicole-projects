-- 33: guardar el Vuelo que alguien juega ANTES de crear cuenta. PREPARADO, SIN APLICAR: falta la aprobación de la usuaria.
-- No toca game_start, game_end, premios ni probabilidades. Volver atrás: antes_33.sql
do $$ begin raise exception 'SEGURO: borrar esta línea solo cuando esté aprobado'; end $$;

create table public.guest_runs (
  ticket uuid primary key default gen_random_uuid(),
  game text not null default 'vuelo' check (game = 'vuelo'),
  k text,                                   -- huella de la conexión, solo para el límite de abuso; se borra a la hora
  started_at timestamptz not null default now(),
  ended_at timestamptz,
  status text not null default 'open' check (status in ('open','ok','rejected','claimed')),
  score int check (score between 0 and 100000),
  lvl int,
  user_id uuid unique references public.profiles(id) on delete cascade,   -- una por cuenta
  claimed_at timestamptz);
create index guest_runs_started on public.guest_runs (started_at);
alter table public.guest_runs enable row level security;
revoke all on public.guest_runs from public, anon, authenticated;

create function public.guest_start(g text default 'vuelo') returns jsonb language plpgsql security definer set search_path to '' as $$
declare h json; kk text; t uuid;
begin
  if g is distinct from 'vuelo' then raise exception 'Juego no válido'; end if;
  if coalesce((select value from public.settings where key = 'games_on'), 'true') = 'false' then raise exception 'La sala de juegos está cerrada'; end if;
  h := nullif(current_setting('request.headers', true), '')::json;
  kk := md5('hs-vuelo' || split_part(coalesce(h->>'cf-connecting-ip', h->>'x-real-ip', h->>'x-forwarded-for', ''), ',', 1));
  -- 40 por conexión (muchos teléfonos comparten una) y 1000 en total cada 10 minutos
  if (select count(*) from public.guest_runs where started_at > now() - interval '10 minutes' and k = kk) >= 40
     or (select count(*) from public.guest_runs where started_at > now() - interval '10 minutes') >= 1000 then raise exception 'Más despacio: espera un momento'; end if;
  delete from public.guest_runs where user_id is null and started_at < now() - interval '50 hours';
  update public.guest_runs set k = null where k is not null and started_at < now() - interval '1 hour';
  insert into public.guest_runs (k) values (kk) returning ticket into t;
  return jsonb_build_object('ticket', t);
end $$;

-- Puesto que tendría un puntaje en Vuelo, sin entrar a la tabla (en empate queda detrás de quien ya lo logró)
create function public.guest_pos(sc int, per text) returns jsonb language sql stable security definer set search_path to '' as $$
  select jsonb_build_object('pos', case when sc > 0 then 1 + count(*) filter (where q.best >= sc) end, 'total', count(*) + (sc > 0)::int) from public.rank_game('vuelo', per) q $$;

create function public.guest_end(ticket uuid, score int, lvl int default 0) returns jsonb language plpgsql security definer set search_path to '' as $$
declare r public.guest_runs; c jsonb := coalesce(public.game_cfg()->'vuelo', '{}'::jsonb); sc int := guest_end.score; dur float; lv int;
begin
  select * into r from public.guest_runs x where x.ticket = guest_end.ticket for update;
  if r.ticket is null then raise exception 'Partida no válida'; end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  dur := extract(epoch from now() - r.started_at);
  lv := least(greatest(0, coalesce(guest_end.lvl, 0)), 11, 1 + greatest(0, coalesce(sc, 0)) / 5);
  -- Topes de game_end y, por no haber cuenta, uno más estricto: 2 puntos por segundo + 8 (lo más rápido visto jugando: 29 en 13 s)
  if sc is null or sc < 0 or dur > coalesce((c->>'max_s')::float, 600) + 30 or sc > coalesce((c->>'pps')::float, 5) * dur + 3 or sc > 2 * dur + 8 then
    update public.guest_runs x set status = 'rejected', ended_at = now(), score = greatest(0, least(coalesce(sc, 0), 100000)), lvl = lv where x.ticket = r.ticket;
    return jsonb_build_object('ok', false, 'error', 'Partida no válida');
  end if;
  update public.guest_runs x set status = 'ok', ended_at = now(), score = sc, lvl = lv where x.ticket = r.ticket;
  return jsonb_build_object('ok', true, 'score', sc) || public.guest_pos(sc, 'all') || jsonb_build_object('hoy', public.guest_pos(sc, 'day'), 'vence', now() + interval '48 hours');
end $$;

create function public.guest_claim(ticket uuid) returns jsonb language plpgsql security definer set search_path to '' as $$
declare uid uuid := auth.uid(); r public.guest_runs; b int; ps bigint; tot bigint;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  select * into r from public.guest_runs x where x.ticket = guest_claim.ticket for update;
  if r.ticket is null then raise exception 'Ese puntaje ya venció'; end if;
  if r.status = 'claimed' and r.user_id <> uid then raise exception 'Ese puntaje ya se guardó en otra cuenta'; end if;
  if r.status <> 'claimed' then   -- repetir la misma llamada responde lo mismo, sin guardar dos veces
    if r.status <> 'ok' then raise exception 'Partida no válida'; end if;
    if r.score = 0 then raise exception 'Ese vuelo no sumó puntos'; end if;
    if r.ended_at < now() - interval '48 hours' then raise exception 'Ese puntaje ya venció'; end if;
    if exists (select 1 from public.guest_runs x where x.user_id = uid) then raise exception 'Tu cuenta ya guardó un puntaje'; end if;
    update public.guest_runs x set status = 'claimed', user_id = uid, claimed_at = now() where x.ticket = r.ticket;
    -- Récord inicial con 0 partidas: sin medalla, tokens, cacao ni boleto. Si ya había récord no se toca (subirlo pagaría cacao); el ranking igual cuenta este puntaje.
    insert into public.game_stats (user_id, game, best, plays) values (uid, 'vuelo', r.score, 0) on conflict do nothing;
  end if;
  select q.best, q.pos into b, ps from public.rank_game('vuelo', 'all') q where q.user_id = uid;
  select count(*) into tot from public.rank_game('vuelo', 'all');
  return jsonb_build_object('ok', true, 'score', r.score, 'best', b, 'pos', ps, 'total', tot);
end $$;

-- El ranking suma los vuelos de invitado que ya pasaron a una cuenta
create or replace function public.rank_game(p_g text, p_per text) returns table(user_id uuid, best int, pos bigint) language sql stable security definer set search_path to '' as $$
  with s as (select public.rank_since(p_per) d),
  a as (select x.user_id, x.score, x.ended_at from public.game_runs x where x.game = p_g and x.status = 'ok' and x.score > 0
        union all select y.user_id, y.score, y.ended_at from public.guest_runs y where y.game = p_g and y.status = 'claimed'),
  r as (select distinct on (a.user_id) a.user_id, a.score, a.ended_at from a, s where s.d is null or a.ended_at >= s.d order by a.user_id, a.score desc, a.ended_at),
  b as (select user_id, max(score) best, min(at) at from (
          select r.user_id, r.score, r.ended_at at from r
          union all select g.user_id, g.best, null from public.game_stats g, s where s.d is null and g.game = p_g and g.best > 0) z group by user_id)
  select b.user_id, b.best, row_number() over (order by b.best desc, b.at nulls last, b.user_id) from b $$;

revoke all on function public.guest_start(text), public.guest_end(uuid,int,int), public.guest_claim(uuid), public.guest_pos(int,text) from public, anon, authenticated;
grant execute on function public.guest_start(text), public.guest_end(uuid,int,int) to anon, authenticated;
grant execute on function public.guest_claim(uuid) to authenticated;
