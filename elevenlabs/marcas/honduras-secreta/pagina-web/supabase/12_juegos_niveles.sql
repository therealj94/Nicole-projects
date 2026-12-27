-- Honduras Secreta · Mi Colmillín: niveles en todos los juegos y trivia grande sin repetir.
-- Se puede correr más de una vez. Después de este archivo, correr 13_trivia_banco.sql (las preguntas).
-- Las monedas siguen con los mismos topes (diario, por partida y por puntaje): los niveles no inflan la economía.

-- ===== Ajustes =====
-- trivia: las partidas por niveles duran más (max_s 1500); memoria: el desafío pide nivel 3 (ch 70);
-- atrapa: en niveles altos caen más cosas (pps 9). Topes de monedas por partida ("max") sin cambios.
update public.settings set value = (value::jsonb || '{"max_s":1500}'::jsonb)::text where key = 'games_trivia';
update public.settings set value = (value::jsonb || '{"ch":70}'::jsonb)::text where key = 'games_memoria';
update public.settings set value = (value::jsonb || '{"pps":9}'::jsonb)::text where key = 'games_atrapa';

-- ===== Nivel máximo por juego =====
alter table public.game_stats add column if not exists lvl int not null default 0;
alter table public.game_runs add column if not exists lvl int;

-- ===== Banco de trivia (las respuestas nunca salen al teléfono antes de responder) =====
create table if not exists public.game_trivia (
  id serial primary key,
  cat text not null check (cat in ('geo','his','cul','nat','com','pue')),
  diff int not null check (diff between 1 and 3),
  q_es text not null, q_en text not null,
  o_es jsonb not null, o_en jsonb not null,      -- la correcta es el primer elemento
  exp_es text not null, exp_en text not null,
  src text not null                               -- archivo de colmillin-ia o URL comprobable
);
create table if not exists public.game_trivia_seen (
  user_id uuid not null references public.profiles(id) on delete cascade,
  qid int not null references public.game_trivia(id) on delete cascade,
  at timestamptz not null default now(),
  primary key (user_id, qid)
);
alter table public.game_trivia enable row level security;
alter table public.game_trivia_seen enable row level security;
revoke all on public.game_trivia, public.game_trivia_seen from anon, authenticated;

-- Dificultad que toca en cada nivel de la trivia
create or replace function public.trivia_diff(lv int) returns int[] language sql immutable set search_path = '' as $$
  select case when lv <= 2 then array[1,2] when lv <= 4 then array[2] when lv <= 6 then array[2,3] else array[3] end $$;

-- Siguientes n preguntas no vistas (servidor para cuentas; 'seen' del teléfono para invitados).
-- Devuelve las opciones barajadas, sin decir cuál es la correcta.
create or replace function public.trivia_next(lv int default 1, n int default 5, seen int[] default '{}')
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); k int := greatest(1, least(coalesce(n, 5), 10)); d int[] := public.trivia_diff(greatest(1, coalesce(lv, 1)));
  ids int[]; left_n int; res jsonb;
begin
  seen := coalesce(seen, '{}');
  if uid is not null then seen := seen || coalesce((select array_agg(qid) from public.game_trivia_seen where user_id = uid), '{}'); end if;
  select count(*) into left_n from public.game_trivia where id <> all(seen);
  -- banco agotado: se vuelve a empezar (en el servidor; el teléfono hace lo mismo con su lista)
  if left_n < k then
    if uid is not null then delete from public.game_trivia_seen where user_id = uid; end if;
    seen := '{}';
  end if;
  -- primero la dificultad del nivel; si no alcanza, la más cercana
  select array_agg(id) into ids from (
    select id from public.game_trivia where id <> all(seen)
     order by (diff = any(d)) desc, abs(diff - d[1]), random() limit k) x;
  if uid is not null then
    insert into public.game_trivia_seen (user_id, qid) select uid, unnest(ids) on conflict do nothing;
  end if;
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'cat', t.cat, 'diff', t.diff, 'q_es', t.q_es, 'q_en', t.q_en,
      'o_es', (select jsonb_agg(t.o_es->x.p order by x.o) from unnest(sh.perm) with ordinality x(p, o)),
      'o_en', (select jsonb_agg(t.o_en->x.p order by x.o) from unnest(sh.perm) with ordinality x(p, o)))
      order by array_position(ids, t.id)), '[]'::jsonb) into res
    from public.game_trivia t,
    lateral (select array_agg(i order by random()) perm from generate_series(0, jsonb_array_length(t.o_es) - 1) i) sh
   where t.id = any(ids);
  return jsonb_build_object('qs', res, 'total', (select count(*) from public.game_trivia), 'reset', left_n < k);
end $$;

-- Revisar una respuesta (por el texto elegido, en cualquiera de los dos idiomas)
create or replace function public.trivia_check(q int, a text)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('ok', coalesce(a, '') in (t.o_es->>0, t.o_en->>0), 'right_es', t.o_es->>0, 'right_en', t.o_en->>0,
    'exp_es', t.exp_es, 'exp_en', t.exp_en, 'src', t.src)
  from public.game_trivia t where t.id = q $$;

revoke all on function public.trivia_diff(int) from public;
grant execute on function public.trivia_next(int, int, int[]), public.trivia_check(int, text) to anon, authenticated;

-- ===== Estado con nivel máximo por juego =====
create or replace function public.game_state()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); d date := public.hn_today(); gp public.game_profile; np int; ch jsonb := public.game_challenge();
begin
  if uid is null then
    return jsonb_build_object('guest', true, 'challenge', ch, 'cfg', public.game_cfg(), 'spin', public.setting_json('games_spin', '{}'),
      'on', coalesce((select value from public.settings where key = 'games_on'), 'true') <> 'false');
  end if;
  select * into gp from public.game_profile where user_id = uid;
  select count(*) into np from public.game_runs where user_id = uid and day = d and status = 'ok' and coins > 0;
  return jsonb_build_object(
    'on', coalesce((select value from public.settings where key = 'games_on'), 'true') <> 'false',
    'nick', public.game_nick_of(uid), 'has_nick', gp.nick is not null,
    'stats', coalesce((select jsonb_object_agg(game, jsonb_build_object('best', best, 'plays', plays, 'medal', medal, 'lvl', lvl)) from public.game_stats where user_id = uid), '{}'::jsonb),
    'plays_left', greatest(0, public.setting_int('games_daily_plays', 5) - np), 'plays_max', public.setting_int('games_daily_plays', 5),
    'coins_today', public.game_coins_today(uid), 'coins_cap', public.setting_int('games_daily_coins', 20),
    'tickets_week', public.game_tickets_week(uid), 'tickets_cap', public.setting_int('games_tickets_week', 2),
    'challenge', ch || jsonb_build_object('done', gp.challenge_day is not distinct from d),
    'spin_ready', gp.spin_day is distinct from d, 'spin', public.setting_json('games_spin', '{}'),
    'cfg', public.game_cfg(), 'points', public.points_of(uid));
end $$;

-- ===== Terminar partida con nivel =====
-- lvl = nivel más alto superado en esta partida. Se acota en el servidor:
--  memoria / atrapa: un nivel por partida y solo el siguiente al ya superado (desbloqueo);
--  trivia: como mucho un nivel cada 15 s de juego; vuelo: zonas según el puntaje (una cada 5 puntos como máximo).
-- Memoria además tiene tope de puntaje por nivel: (2 + 2·nivel)·10 + 30.
drop function if exists public.game_end(uuid, int);
create or replace function public.game_end(run uuid, score int, lvl int default 0)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.game_runs; cfg jsonb; c jsonb; dur float; maxs float; cn int := 0; left_c int; st public.game_stats;
  med int := 0; newrec boolean := false; tk boolean := false; bonus int := 0; ch jsonb := public.game_challenge(); m jsonb; i int; d date := public.hn_today();
  sc int := game_end.score; lv int := greatest(0, least(coalesce(game_end.lvl, 0), 30)); cap int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  select * into r from public.game_runs where id = run and user_id = uid for update;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  cfg := public.game_cfg(); c := coalesce(cfg->r.game, '{}'::jsonb);
  dur := extract(epoch from now() - r.started_at);
  maxs := coalesce((c->>'pps')::float, 5) * dur + 3;
  insert into public.game_stats (user_id, game) values (uid, r.game) on conflict do nothing;
  select * into st from public.game_stats where user_id = uid and game = r.game for update;
  cap := case r.game when 'memoria' then st.lvl + 1 when 'atrapa' then st.lvl + 1
    when 'trivia' then st.lvl + greatest(1, floor(dur / 15)::int) else least(11, 1 + greatest(0, coalesce(sc, 0)) / 5) end;
  lv := least(lv, cap);
  if r.game = 'memoria' and lv > 0 then maxs := least(maxs, (2 + 2 * least(lv, 5)) * 10 + 30); end if;
  if sc is null or sc < 0 or dur > coalesce((c->>'max_s')::float, 600) + 30 or sc > maxs then
    update public.game_runs set status = 'rejected', ended_at = now(), score = greatest(0, least(coalesce(sc, 0), 100000)), lvl = lv where id = r.id;
    return jsonb_build_object('ok', false, 'error', 'Partida no válida', 'dur', round(dur::numeric, 1));
  end if;
  if r.prize and dur >= coalesce((c->>'min_s')::float, 5) then
    left_c := greatest(0, public.setting_int('games_daily_coins', 20) - public.game_coins_today(uid));
    cn := least(left_c, coalesce((c->>'max')::int, 5), sc / greatest(1, coalesce((c->>'div')::int, 10)));
  end if;
  update public.game_runs set status = 'ok', ended_at = now(), score = sc, coins = cn, lvl = lv where id = r.id;
  if cn > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, cn, 'game', r.game); end if;
  newrec := sc > st.best and st.plays > 0;
  m := coalesce(c->'medals', '[10,20,30]'::jsonb);
  for i in 0..2 loop if sc >= coalesce((m->>i)::int, 999999) then med := i + 1; end if; end loop;
  update public.game_stats set best = greatest(best, sc), plays = plays + 1, medal = greatest(medal, med), lvl = greatest(game_stats.lvl, lv) where user_id = uid and game = r.game;
  if med = 3 and st.medal < 3 and public.game_tickets_week(uid) < public.setting_int('games_tickets_week', 2) then
    insert into public.game_awards (user_id, kind, game) values (uid, 'gold', r.game) on conflict do nothing;
    if found then tk := public.game_give_ticket(uid, 'Juego oro ' || r.game); end if;
  end if;
  if r.game = ch->>'game' and sc >= (ch->>'target')::int then
    update public.game_profile set challenge_day = d where user_id = uid and challenge_day is distinct from d;
    if found then
      bonus := least(50, greatest(0, (ch->>'bonus')::int));
      if bonus > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, bonus, 'game', 'desafio'); end if;
    end if;
  end if;
  return jsonb_build_object('ok', true, 'score', sc, 'coins', cn, 'bonus', bonus, 'prize', r.prize, 'best', greatest(st.best, sc),
    'new_record', newrec, 'medal', greatest(st.medal, med), 'medal_now', med, 'ticket', tk, 'dur', round(dur::numeric, 1),
    'lvl', greatest(st.lvl, lv), 'lvl_now', lv, 'lvl_up', lv > st.lvl,
    'coins_today', public.game_coins_today(uid), 'coins_cap', public.setting_int('games_daily_coins', 20), 'points', public.points_of(uid),
    'rank', (select count(*) + 1 from (select gr.user_id from public.game_runs gr where gr.game = r.game and gr.status = 'ok' and gr.ended_at >= public.game_week_from() and gr.user_id <> uid group by gr.user_id having max(gr.score) > sc) z));
end $$;
revoke execute on function public.game_end(uuid, int, int) from anon, public;
grant execute on function public.game_end(uuid, int, int) to authenticated;
