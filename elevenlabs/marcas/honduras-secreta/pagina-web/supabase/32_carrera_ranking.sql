-- 32 · Gran Premio Catracho: tokens y ranking. El servidor pone el número de carrera, los puntos y los tokens; el teléfono solo dice puesto y tiempo.
-- No da boletos ni cacao. Una carrera terminada cuenta como partida (referidos y días activos) por game_runs.
alter table public.game_runs drop constraint if exists game_runs_game_check;
alter table public.game_runs add constraint game_runs_game_check check (game in ('vuelo','atrapa','memoria','trivia','ruta','carrera'));
create table if not exists public.gp_runs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  cn int not null, k int not null, base int not null default 0,
  started_at timestamptz not null default now(), ended_at timestamptz,
  puesto int, ms int, pts int, total int, coins int not null default 0,
  pasa boolean, usada boolean not null default false,
  status text not null default 'open' check (status in ('open','ok','rejected','left')));
create index if not exists gp_runs_user on public.gp_runs (user_id, started_at desc);
create index if not exists gp_runs_rank on public.gp_runs (total desc) where status = 'ok';
alter table public.gp_runs enable row level security;
revoke all on public.gp_runs from anon, authenticated;
insert into public.settings (key, value) values ('gp_cfg', '{"tokens":[6,4,3,2],"fin":1,"pts":[100,80,65,50,40,30,20,10],"metas":[4,3,2,1],"par_ms":170000}') on conflict (key) do nothing;

create or replace function public.gp_start(n int) returns jsonb language plpgsql security definer set search_path to '' as $f$
declare uid uuid := auth.uid(); p public.gp_runs; r public.gp_runs; c int := greatest(1, least(coalesce(gp_start.n, 1), 200)); kk int := 1; b int := 0;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if coalesce((select value from public.settings where key = 'games_on'), 'true') = 'false' then raise exception 'La sala de juegos está cerrada'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  if exists (select 1 from public.gp_runs x where x.user_id = uid and x.started_at > now() - interval '2 seconds') then raise exception 'Más despacio'; end if;
  update public.gp_runs set status = 'left', ended_at = now() where user_id = uid and status = 'open';
  if c > 1 then
    -- sigue la copa solo si la última carrera terminada fue la anterior, la pasó y no se usó ya
    select * into p from public.gp_runs x where x.user_id = uid order by x.started_at desc limit 1;
    if p.id is not null and p.status = 'ok' and p.pasa and not p.usada and p.cn = c - 1 and p.ended_at > now() - interval '3 hours' then
      kk := p.k + 1; b := p.total; update public.gp_runs set usada = true where id = p.id;
    end if;
  end if;
  insert into public.gp_runs (user_id, cn, k, base) values (uid, c, kk, b) returning * into r;
  insert into public.game_profile (user_id) values (uid) on conflict do nothing;
  return jsonb_build_object('run', r.id, 'k', r.k, 'base', r.base);
end $f$;

create or replace function public.gp_rank(p_per text) returns table(user_id uuid, best int, k int, ms int, pos bigint) language sql stable security definer set search_path to '' as $f$
  with s as (select public.rank_since(p_per) d),
  b as (select distinct on (x.user_id) x.user_id, x.total, x.k, x.ms, x.ended_at from public.gp_runs x, s
        where x.status = 'ok' and x.total > 0 and (s.d is null or x.ended_at >= s.d)
          and not exists (select 1 from public.ruta_race_hidden h where h.user_id = x.user_id)
        order by x.user_id, x.total desc, x.ended_at)
  select b.user_id, b.total, b.k, b.ms, row_number() over (order by b.total desc, b.ended_at, b.user_id) from b $f$;

create or replace function public.gp_end(run uuid, puesto int, ms int) returns jsonb language plpgsql security definer set search_path to '' as $f$
declare uid uuid := auth.uid(); r public.gp_runs; c jsonb := public.setting_json('gp_cfg', '{}'); dur float; pt int; tk int; mt int; pa boolean; ant int; gid uuid; po bigint; de int; mj int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('game' || uid::text));
  select * into r from public.gp_runs x where x.id = gp_end.run and x.user_id = uid for update;
  if r.id is null or r.status <> 'open' then raise exception 'Esta carrera ya terminó'; end if;
  dur := extract(epoch from now() - r.started_at) * 1000;
  if gp_end.puesto is null or gp_end.ms is null or gp_end.puesto not between 1 and 8 or gp_end.ms < (case when r.cn <= 3 then 115000 when r.cn <= 7 then 100000 else 85000 end) or gp_end.ms > dur + 15000 or dur > 3600000 then
    update public.gp_runs set status = 'rejected', ended_at = now(), puesto = gp_end.puesto, ms = gp_end.ms where id = r.id;
    return jsonb_build_object('ok', false);
  end if;
  pt := round(coalesce((c->'pts'->>(gp_end.puesto - 1))::int, 10) * (1 + 0.1 * (least(r.k, 50) - 1))) + greatest(0, (coalesce((c->>'par_ms')::int, 170000) - gp_end.ms) / 1000);
  tk := greatest(0, least(20, coalesce((c->'tokens'->>(gp_end.puesto - 1))::int, (c->>'fin')::int, 1)));
  mt := coalesce((c->'metas'->>(r.cn - 1))::int, 1); pa := gp_end.puesto <= mt;
  select max(total) into ant from public.gp_runs x where x.user_id = uid and x.status = 'ok';
  update public.gp_runs set status = 'ok', ended_at = now(), puesto = gp_end.puesto, ms = gp_end.ms, pts = pt, total = r.base + pt, coins = tk, pasa = pa where id = r.id;
  insert into public.game_runs (user_id, game, started_at, prize, day) values (uid, 'carrera', r.started_at, true, public.hn_today()) returning id into gid;
  update public.game_runs set status = 'ok', ended_at = now(), score = r.base + pt, coins = tk, lvl = r.k where id = gid;
  if tk > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, tk, 'game', 'carrera'); end if;
  select max(g.pos) filter (where g.user_id = uid), count(*), max(g.best) filter (where g.user_id = uid) into po, de, mj from public.gp_rank('all') g;
  return jsonb_build_object('ok', true, 'tokens', tk, 'puntos', pt, 'total', r.base + pt, 'k', r.k, 'mejor', coalesce(mj, r.base + pt), 'record', ant is not null and r.base + pt > ant, 'pasa', pa, 'saldo', public.points_of(uid), 'pos', po, 'de', de);
end $f$;

create or replace function public.gp_board(per text default 'all', n int default 50) returns jsonb language plpgsql stable security definer set search_path to '' as $f$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(gp_board.n, 50), 50)); p text := case when gp_board.per in ('week','day') then gp_board.per else 'all' end; top jsonb; me jsonb; total int;
begin
  with l as materialized (select q.*, lag(q.best) over (order by q.pos) prev from public.gp_rank(p) q)
  select count(*), coalesce(jsonb_agg(jsonb_build_object('pos', l.pos, 'nick', public.rank_nick(l.user_id), 'av', public.game_av_of(l.user_id), 'best', l.best, 'k', l.k, 'me', l.user_id is not distinct from uid) order by l.pos) filter (where l.pos <= lim), '[]'::jsonb),
    (select jsonb_build_object('pos', x.pos, 'best', x.best, 'k', x.k, 'gap', coalesce(x.prev - x.best + 1, 0), 'nick', public.rank_nick(uid), 'av', public.game_av_of(uid)) from l x where x.user_id = uid)
    into total, top, me from l;
  return jsonb_build_object('per', p, 'top', top, 'me', me, 'total', total);
end $f$;
revoke all on function public.gp_start(int), public.gp_end(uuid,int,int), public.gp_rank(text), public.gp_board(text,int) from public, anon, authenticated;
grant execute on function public.gp_start(int), public.gp_end(uuid,int,int) to authenticated;
grant execute on function public.gp_board(text,int) to anon, authenticated;
