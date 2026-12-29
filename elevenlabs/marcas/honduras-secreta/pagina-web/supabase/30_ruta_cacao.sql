-- 30 · Ruta Catracha V2, ronda 3: cacao dorado escondido, derrotas con tramo y nombres de las carreras.
--      Se puede correr más de una vez (después de 27, 28 y 29). Si se vuelve a correr la 27, hay que correr esta otra vez.
--      Contrato: ../ruta/servidor/CONTRATO_V2.md · Definiciones anteriores: ../ruta/servidor/antes_30.sql
-- No toca los demás juegos, golden_roll, golden_claim ni ajustes existentes: los valores nuevos salen por defecto de ruta_race_cfg() y se guardan
-- en 'ruta_carrera' → "cacao" al editarlos en admin.html.

-- ===== Datos =====
alter table public.ruta_race_spots add column if not exists cacao_at int[] not null default '{}',   -- vacío = usa los escondites del cofre
  add column if not exists name_es text, add column if not exists name_en text, add column if not exists segs text[] not null default '{}';
update public.ruta_race_spots set name_es = 'Oak Ridge', name_en = 'Oak Ridge', segs = array['Canales','Manglar','La ola','Bahía'] where mission = '1-1' and name_es is null;
alter table public.ruta_race_runs add column if not exists cacao_spot int, add column if not exists cacao_at int, add column if not exists cacao_got int, add column if not exists cacao_got_at timestamptz;
create index if not exists ruta_race_runs_cacao on public.ruta_race_runs (user_id, cacao_got_at) where cacao_got is not null;
do $$ begin
  if (select pg_get_constraintdef(oid) from pg_constraint where conname = 'ruta_race_runs_status_check' and conrelid = 'public.ruta_race_runs'::regclass) !~ 'lost' then
    alter table public.ruta_race_runs drop constraint ruta_race_runs_status_check, add constraint ruta_race_runs_status_check check (status in ('open','ok','rejected','left','lost'));
  end if;
end $$;
create table if not exists public.ruta_race_fails (       -- una fila por derrota: en qué tramo y por qué, para ajustar la dificultad
  id bigint generated always as identity primary key,
  run_id uuid not null references public.ruta_race_runs(id) on delete cascade, user_id uuid not null references public.profiles(id) on delete cascade,
  mission text not null, lv text not null, seg int not null check (seg between 0 and 20), why text not null check (why ~ '^[a-z_]{2,20}$'), ms int, at timestamptz not null default now(),
  foreign key (mission, lv) references public.ruta_race_levels (mission, lv)
);
create index if not exists ruta_race_fails_run on public.ruta_race_fails (run_id);
create index if not exists ruta_race_fails_user on public.ruta_race_fails (user_id);
create index if not exists ruta_race_fails_m on public.ruta_race_fails (mission, lv, seg);
alter table public.ruta_race_fails enable row level security;
revoke all on public.ruta_race_fails from anon, authenticated, public;
grant select on public.ruta_race_fails to authenticated;
drop policy if exists "carrera leer" on public.ruta_race_fails;
create policy "carrera leer" on public.ruta_race_fails for select to authenticated using (user_id = (select auth.uid()) or (select public.is_admin()));

-- ===== Trayectoria: la misma revisión, con saltos extra por cada derrota avisada (volver a un punto de control) =====
do $$ declare d text := pg_get_functiondef('public.ruta_race_track_bad(jsonb,integer,integer,numeric)'::regprocedure); n text; begin
  if to_regprocedure('public.ruta_race_track_bad(jsonb,integer,integer,numeric,integer)') is not null then return; end if;
  n := replace(replace(d, 'p_vmax numeric)', 'p_vmax numeric, p_extra integer)'), 'jumps > 12', 'jumps > 12 + p_extra');
  if n !~ 'p_extra integer' or n !~ '12 \+ p_extra' then raise exception 'No se reconoce ruta_race_track_bad'; end if;
  execute n;
end $$;
revoke all on function public.ruta_race_track_bad(jsonb, int, int, numeric, int) from public, anon, authenticated;

-- ===== Cacao dorado =====
-- Cuántos puede agarrar todavía hoy
create or replace function public.ruta_cacao_left(p_uid uuid) returns int language sql stable security definer set search_path = '' as $$
  select greatest(0, coalesce((public.ruta_race_cfg()->'cacao'->>'day')::int, 0) - (select count(*)::int from public.ruta_race_runs r where r.user_id = p_uid and r.cacao_got is not null
    and r.cacao_got_at >= (public.hn_today()::timestamp at time zone 'America/Tegucigalpa'))) $$;

-- Tirada de una carrera recién abierta (la llama ruta_race_start después de la del boleto). Devuelve dónde sale o null
create or replace function public.ruta_cacao_roll(p_run uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare r public.ruta_race_runs; s public.ruta_race_spots; c jsonb := public.ruta_race_cfg()->'cacao'; own boolean; i int; a int;
begin
  select * into r from public.ruta_race_runs x where x.id = p_run;
  if r.id is null or not coalesce((c->>'on')::boolean, false) or public.ruta_cacao_left(r.user_id) = 0 then return null; end if;
  -- reiniciar para buscarlo no sirve: cada carrera empezada cuenta como tirada del día
  if (select count(*) from public.ruta_race_runs x where x.user_id = r.user_id and x.started_at >= (public.hn_today()::timestamp at time zone 'America/Tegucigalpa')) > coalesce((c->>'rolls')::int, 40) then return null; end if;
  if public.bol_rand() >= 1.0 / greatest(1, coalesce((c->>'n')::int, 6)) then return null; end if;
  select * into s from public.ruta_race_spots x where x.mission = r.mission;
  own := cardinality(s.cacao_at) > 0;
  select (q.k - 1)::int, q.v into i, a from unnest(case when own then s.cacao_at else s.chest_at end) with ordinality q(v, k)
    where own or q.k - 1 is distinct from r.chest_spot order by public.bol_rand() limit 1;
  if i is null then return null; end if;
  update public.ruta_race_runs x set cacao_spot = i, cacao_at = a where x.id = r.id;
  return jsonb_build_object('spot', i, 'at', a, 'list', case when own then 'cacao' else 'chest' end);
end $$;

create or replace function public.ruta_cacao(run uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); r public.ruta_race_runs; c jsonb := public.ruta_race_cfg()->'cacao'; a int; b int; amt int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ruta' || uid::text));
  select * into r from public.ruta_race_runs x where x.id = ruta_cacao.run and x.user_id = uid for update;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.cacao_spot is null then raise exception 'No hay cacao dorado en esta carrera'; end if;
  if r.cacao_got is not null then raise exception 'Ya agarraste este cacao dorado'; end if;
  if r.status <> 'open' or now() - r.started_at < make_interval(secs => r.cacao_at) then raise exception 'El cacao dorado solo se agarra durante la carrera'; end if;
  if public.ruta_cacao_left(uid) = 0 then raise exception 'Ya encontraste todo el cacao dorado de hoy'; end if;
  a := greatest(1, least(20, (c->'amount'->>0)::int)); b := greatest(a, least(20, (c->'amount'->>1)::int)); amt := a + floor(public.bol_rand() * (b - a + 1))::int;
  update public.ruta_race_runs x set cacao_got = amt, cacao_got_at = now() where x.id = r.id;
  insert into public.cacao_log (user_id, amount, kind, ref) values (uid, amt, 'ruta', 'Cacao dorado ' || r.mission);
  return jsonb_build_object('ok', true, 'amount', amt, 'cacao', public.cacao_of(uid), 'left', public.ruta_cacao_left(uid));
end $$;

-- ===== Derrota (la llama ruta_race_end cuando extra trae "lost") =====
create or replace function public.ruta_race_lose(p_run uuid, p_ms int, p_l jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare r public.ruta_race_runs; el int; sg int; wy text; kp boolean; n int;
begin
  select * into r from public.ruta_race_runs x where x.id = p_run;
  el := least(floor(extract(epoch from now() - r.started_at) * 1000), 2000000000)::int;
  sg := case when jsonb_typeof(p_l->'seg') = 'number' then greatest(0, least(20, floor((p_l->>'seg')::numeric)))::int else 0 end;
  wy := case when coalesce(p_l->>'why', '') ~ '^[a-z_]{2,20}$' then p_l->>'why' else 'otro' end;
  kp := p_l->'keep' is not distinct from 'true'::jsonb;
  select count(*) into n from public.ruta_race_fails f where f.run_id = r.id;
  if n < 50 then
    insert into public.ruta_race_fails (run_id, user_id, mission, lv, seg, why, ms) values (r.id, r.user_id, r.mission, r.lv, sg, wy, greatest(0, least(coalesce(p_ms, el), el))); n := n + 1;
  end if;
  if not kp then update public.ruta_race_runs x set status = 'lost', ended_at = now(), why = wy, real_ms = el, ms = greatest(0, least(coalesce(p_ms, el), el)) where x.id = r.id; end if;
  return jsonb_build_object('ok', true, 'lost', true, 'open', kp, 'ranked', false, 'seg', sg, 'fails', n, 'score', 0, 'medal', 0, 'tokens', 0, 'cacao', 0, 'state', public.ruta_state());
end $$;

-- ===== Cambios puntuales en las funciones de la carrera =====
do $$ declare x record; d text; begin
  for x in select * from (values
    ('ruta_race_cfg()', 1, $a$"chest":{"on":true,$a$, $b$"cacao":{"on":true,"n":6,"amount":[3,6],"day":4,"rolls":40},"chest":{"on":true,$b$),
    ('ruta_race_state()', 1, $a$  base := jsonb_build_object('on', coalesce((r->>'on')::boolean, false), 'tokens', c->'tokens',$a$,
      $b$  base := jsonb_build_object('on', coalesce((r->>'on')::boolean, false), 'tokens', c->'tokens',
    'names', (select coalesce(jsonb_object_agg(s.mission, jsonb_build_object('es', coalesce(s.name_es, m.es), 'en', coalesce(s.name_en, m.en), 'segs', to_jsonb(s.segs))), '{}'::jsonb)
        from public.ruta_race_spots s join public.ruta_missions m on m.id = s.mission where m.active and m.chapter <= ch),$b$),
    ('ruta_race_state()', 2, $a$  return base || jsonb_build_object('gold',$a$,
      $b$  return base || jsonb_build_object('cacao_gold', jsonb_build_object('on', c->'cacao'->'on', 'left', public.ruta_cacao_left(uid), 'max', c->'cacao'->'day'), 'gold',$b$),
    ('ruta_race_start(text,text)', 1, $a$cs int; ca int; g jsonb;$a$, $b$cs int; ca int; g jsonb; cg jsonb;$b$),
    ('ruta_race_start(text,text)', 2, $a$  return jsonb_build_object('run', rid,$a$, $b$  -- cacao dorado: nunca en la misma carrera que un boleto
  if not coalesce((g->>'hit')::boolean, false) then cg := public.ruta_cacao_roll(rid); end if;
  return jsonb_build_object('cacao', cg, 'run', rid,$b$),
    ('ruta_race_end(uuid,integer,integer,integer,jsonb,jsonb)', 2, $a$  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;$a$,
      $b$  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  if jsonb_typeof(ruta_race_end.extra->'lost') = 'object' then return public.ruta_race_lose(r.id, v_ms, ruta_race_end.extra->'lost'); end if;
  select count(*) into nf from public.ruta_race_fails x where x.run_id = r.id;$b$),
    ('ruta_race_end(uuid,integer,integer,integer,jsonb,jsonb)', 1, $a$i_new jsonb := '[]';$a$, $b$i_new jsonb := '[]'; nf int := 0;$b$),
    ('ruta_race_end(uuid,integer,integer,integer,jsonb,jsonb)', 3, $a$l.min_ms, (c->>'vmax')::numeric);$a$, $b$l.min_ms, (c->>'vmax')::numeric, least(nf, 30));$b$),
    ('ruta_race_end(uuid,integer,integer,integer,jsonb,jsonb)', 4, $a$  return jsonb_build_object('ok', true, 'ranked', bad is null,$a$, $b$  return jsonb_build_object('ok', true, 'lost', false, 'fails', nf, 'ranked', bad is null,$b$),
    -- con derrotas el tiempo total crece: el máximo se alarga una vez por derrota (hasta 5) para que ganar sí cuente
    ('ruta_race_end(uuid,integer,integer,integer,jsonb,jsonb)', 5, $a$when v_ms > l.max_ms then$a$, $b$when v_ms > l.max_ms::bigint * (1 + least(nf, 5)) then$b$),
    ('ruta_race_board(text,text,text,integer)', 1, $a$  return jsonb_build_object('m', m,$a$, $b$  return jsonb_build_object('name', case when m like 'c%' then jsonb_build_object('es', 'Capítulo ' || substr(m, 2), 'en', 'Chapter ' || substr(m, 2))
      else (select jsonb_build_object('es', coalesce(s.name_es, x.es), 'en', coalesce(s.name_en, x.en)) from public.ruta_missions x left join public.ruta_race_spots s on s.mission = x.id where x.id = m) end, 'm', m,$b$),
    ('ruta_race_admin(text,text,text)', 1, $a$  return jsonb_build_object('cfg', public.ruta_race_cfg(),$a$, $b$  return jsonb_build_object('cfg', public.ruta_race_cfg(),
    'names', (select coalesce(jsonb_object_agg(x.id, coalesce(s.name_es, x.es)), '{}'::jsonb) from public.ruta_missions x left join public.ruta_race_spots s on s.mission = x.id),
    -- dificultad del nivel elegido: carreras, cómo terminaron y en qué tramo se pierde
    'diff', (select jsonb_build_object('starts', count(*), 'people', count(distinct r.user_id), 'won', count(*) filter (where r.status = 'ok'), 'won_people', count(distinct r.user_id) filter (where r.status = 'ok'),
        'lost', count(*) filter (where r.status <> 'ok' and exists (select 1 from public.ruta_race_fails f where f.run_id = r.id)),
        'left', count(*) filter (where r.status in ('left','open') and not exists (select 1 from public.ruta_race_fails f where f.run_id = r.id))) from public.ruta_race_runs r where r.mission = m and r.lv = nivel),
    'fails', (select coalesce(jsonb_agg(jsonb_build_object('seg', z.seg, 'name', (select s.segs[z.seg] from public.ruta_race_spots s where s.mission = m), 'n', z.n, 'people', z.p, 'why', z.w) order by z.seg), '[]'::jsonb)
      from (select y.seg, sum(y.c)::int n, (select count(distinct f.user_id) from public.ruta_race_fails f where f.mission = m and f.lv = nivel and f.seg = y.seg) p, jsonb_object_agg(y.why, y.c) w
        from (select f.seg, f.why, count(*) c from public.ruta_race_fails f where f.mission = m and f.lv = nivel group by f.seg, f.why) y group by y.seg) z),
    'pods', (select jsonb_build_object('out', count(*) filter (where r.cacao_spot is not null), 'got', count(r.cacao_got), 'cacao', coalesce(sum(r.cacao_got), 0)) from public.ruta_race_runs r),$b$),
    ('ruta_race_admin_save(jsonb,jsonb,jsonb,jsonb)', 1, $a$'tokens','chest') and x.value$a$, $b$'tokens','chest','cacao') and x.value$b$),
    ('ruta_race_admin_save(jsonb,jsonb,jsonb,jsonb)', 2, $a$    insert into public.settings (key, value) values ('ruta_carrera'$a$, $b$    if jsonb_typeof(c->'cacao'->'on') is distinct from 'boolean' or coalesce((c->'cacao'->>'n')::int, 0) not between 1 and 10000 or coalesce((c->'cacao'->'amount'->>0)::int, 0) < 1 or coalesce((c->'cacao'->'amount'->>1)::int, 99) > 20
       or (c->'cacao'->'amount'->>0)::int > (c->'cacao'->'amount'->>1)::int or coalesce((c->'cacao'->>'day')::int, -1) not between 0 and 20 or coalesce((c->'cacao'->>'rolls')::int, -1) not between 1 and 500
      then raise exception 'Cacao dorado no válido: 1 de cada 1 a 10000, de 1 a 20 de cacao, 0 a 20 al día y 1 a 500 tiradas'; end if;
    insert into public.settings (key, value) values ('ruta_carrera'$b$),
    ('ruta_race_admin_save(jsonb,jsonb,jsonb,jsonb)', 3, $a$from unnest(s.gold_at || s.chest_at) q$a$, $b$from unnest(s.gold_at || s.chest_at || s.cacao_at) q$b$),
    ('ruta_race_admin_save(jsonb,jsonb,jsonb,jsonb)', 4, $a$s.chest_at is null or cardinality$a$, $b$s.chest_at is null or s.cacao_at is null or cardinality(s.cacao_at) > 50 or cardinality$b$),
    ('ruta_race_admin_save(jsonb,jsonb,jsonb,jsonb)', 5, $a$chest_at = s.chest_at where$a$, $b$chest_at = s.chest_at, cacao_at = s.cacao_at where$b$)
  ) v(f, i, a, b) order by f, i loop
    d := pg_get_functiondef(('public.' || x.f)::regprocedure);
    continue when position(x.b in d) > 0;
    if (length(d) - length(replace(d, x.a, ''))) / length(x.a) <> 1 then raise exception 'No se reconoce % (%)', x.f, x.i; end if;
    execute replace(d, x.a, x.b);
  end loop;
end $$;

-- ===== Permisos =====
revoke all on function public.ruta_cacao_left(uuid), public.ruta_cacao_roll(uuid), public.ruta_race_lose(uuid, int, jsonb), public.ruta_cacao(uuid) from public, anon, authenticated;
grant execute on function public.ruta_cacao(uuid) to authenticated;
