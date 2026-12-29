-- 27 · Ruta Catracha V2: "La Gran Carrera del Corazón", objetivos, cofres, postales y boleto dorado escondido.
--      Se puede correr más de una vez (después de 24_ruta.sql y 26_limite_partidas.sql). Contrato: ../ruta/servidor/CONTRATO_V2.md
--
-- Cada misión es una carrera con 3 niveles (explorador, aventurero, leyenda). El servidor calcula puntaje y medalla, valida tiempos y
-- trayectoria, guarda la mejor marca y su repetición ("fantasma") y paga UNA vez por medalla nueva. Terminar una carrera avanza la historia.
-- Los tokens van a fichas_log ('ruta'): no dan experiencia ni, por los niveles, boletos. Ranking, medallas, objetivos y cofres no dan boletos.
-- BOLETO DORADO: el mismo de toda la app (golden_roll / golden_claim: misma probabilidad, topes y cierre de dorado_cfg). Aquí solo se agrega que
--   acepten una carrera de historia: una tirada por carrera, el servidor elige el escondite y se reclama con la carrera abierta y pasado su tiempo mínimo.
--   Definiciones anteriores de esas dos funciones: ../ruta/servidor/antes_27.sql
-- Tiempos y metas: tabla ruta_race_levels · escondites y cofre: ruta_race_spots · valores generales: settings 'ruta_carrera' (admin.html).

insert into public.settings (key, value) values ('ruta_carrera',
  '{"time_pts":5000,"time_cap":8000,"disc_pts":200,"vmax":80,"ghost_max":150,"tokens":{"explorador":[1,1,2,3],"aventurero":[2,2,3,4],"leyenda":[3,3,4,6]},"chest":{"on":true,"tokens":[3,8],"cacao":[1,3],"odds":{"tokens":75,"cacao":15,"pieza":10}}}')
on conflict (key) do nothing;

-- ===== Tablas =====
create table if not exists public.ruta_race_levels (
  mission text not null references public.ruta_missions(id), lv text not null check (lv in ('explorador','aventurero','leyenda')),
  guazalo_ms int not null check (guazalo_ms between 5000 and 1800000),          -- tiempo de Don Guazalo (el que hay que vencer)
  min_ms int not null check (min_ms >= 5000), max_ms int not null check (max_ms <= 1800000),  -- más rápido o más lento que esto no se acepta
  style_max int not null check (style_max between 0 and 100000), disc_max int not null check (disc_max between 0 and 100),
  medals int[] not null check (array_length(medals, 1) = 4 and medals[1] <= medals[2] and medals[2] <= medals[3] and medals[3] <= medals[4]),
  jade_ms int not null check (jade_ms >= 5000),                                  -- la de jade pide además llegar en este tiempo
  primary key (mission, lv), check (min_ms < guazalo_ms and guazalo_ms <= max_ms and jade_ms >= min_ms)
);
insert into public.ruta_race_levels (mission, lv, guazalo_ms, min_ms, max_ms, style_max, disc_max, medals, jade_ms)
  select m.id, v.lv, v.g, 55000, 600000, 3000, 6, v.md, v.j from public.ruta_missions m
    cross join (values ('explorador', 120000, array[3500,5000,6500,8000], 102000), ('aventurero', 100000, array[4000,5500,7000,8500], 88000),
      ('leyenda', 85000, array[4500,6000,7500,9000], 76000)) v(lv, g, md, j)
  where m.chapter = 1 on conflict do nothing;
create table if not exists public.ruta_race_spots (        -- escondites por misión
  mission text primary key references public.ruta_missions(id),
  gold_at int[] not null default '{}',                      -- segundo mínimo para llegar a cada escondite del boleto dorado (posición 0, 1, 2…)
  chest_at int[] not null default '{}'                      -- lo mismo para el cofre
);
insert into public.ruta_race_spots (mission, gold_at, chest_at)
  select m.id, array[15,22,30,38,46,54], array[12,25,35,48] from public.ruta_missions m where m.chapter = 1 on conflict do nothing;

create table if not exists public.ruta_race_runs (
  id uuid primary key default gen_random_uuid(), user_id uuid not null references public.profiles(id) on delete cascade,
  mission text not null, lv text not null, started_at timestamptz not null default now(), ended_at timestamptz,
  status text not null default 'open' check (status in ('open','ok','rejected','left')), chest_spot int,
  ranked boolean not null default false, why text, real_ms int, ms int, style int, disc int, score int, medal int not null default 0, tokens int not null default 0,
  foreign key (mission, lv) references public.ruta_race_levels (mission, lv)
);
create index if not exists ruta_race_runs_user on public.ruta_race_runs (user_id, started_at desc);
create index if not exists ruta_race_runs_rank on public.ruta_race_runs (mission, lv, ended_at desc) where ranked;
create table if not exists public.ruta_race_best (
  user_id uuid not null references public.profiles(id) on delete cascade, mission text not null, lv text not null,
  score int not null, ms int not null, medal int not null default 0, run_id uuid, at timestamptz not null default now(),
  primary key (user_id, mission, lv), foreign key (mission, lv) references public.ruta_race_levels (mission, lv)
);
create index if not exists ruta_race_best_rank on public.ruta_race_best (mission, lv, score desc);
create table if not exists public.ruta_race_medals (      -- una fila = un solo pago
  user_id uuid not null references public.profiles(id) on delete cascade, mission text not null, lv text not null,
  medal int not null check (medal between 1 and 4), tokens int not null default 0, at timestamptz not null default now(),
  primary key (user_id, mission, lv, medal), foreign key (mission, lv) references public.ruta_race_levels (mission, lv)
);
create index if not exists ruta_race_medals_m on public.ruta_race_medals (mission, lv);
create table if not exists public.ruta_race_ghosts (      -- repetición de la mejor carrera: solo números (450 muestras × 6 = 10,8 KB)
  user_id uuid not null references public.profiles(id) on delete cascade, mission text not null, lv text not null,
  dt int not null, d int[] not null check (array_length(d, 1) <= 2700), at timestamptz not null default now(),
  primary key (user_id, mission, lv), foreign key (mission, lv) references public.ruta_race_levels (mission, lv)
);
create index if not exists ruta_race_ghosts_at on public.ruta_race_ghosts (mission, lv, at);
create table if not exists public.ruta_race_hidden (      -- personas quitadas del ranking desde el panel
  user_id uuid primary key references public.profiles(id) on delete cascade, why text check (char_length(why) <= 200), by_admin uuid, at timestamptz not null default now()
);

-- Objetivos (pago único), postales, piezas para Colmillín y cofres del día
create table if not exists public.ruta_objectives (
  id text primary key check (id ~ '^o[a-z0-9_]{2,30}$'), mission text not null references public.ruta_missions(id), n int not null default 1,
  es text not null, en text not null, secret boolean not null default false, tokens int not null default 3 check (tokens between 0 and 50), active boolean not null default true
);
create index if not exists ruta_objectives_m on public.ruta_objectives (mission);
insert into public.ruta_objectives (id, mission, n, es, en, secret, tokens) values
  ('o11_casas', '1-1', 1, 'Pasa por debajo de 3 casas', 'Go under 3 houses', false, 3),
  ('o11_rasante', '1-1', 2, 'Vuela rozando el agua 5 segundos', 'Skim the water in flight for 5 seconds', false, 3),
  ('o11_sin_caer', '1-1', 3, 'Llega sin caerte', 'Finish without falling', false, 4),
  ('o11_gato', '1-1', 4, 'Encuentra al gato', 'Find the cat', true, 5)
on conflict (id) do nothing;
create table if not exists public.ruta_objectives_done (
  user_id uuid not null references public.profiles(id) on delete cascade, objective text not null references public.ruta_objectives(id),
  tokens int not null default 0, at timestamptz not null default now(), primary key (user_id, objective)
);
create index if not exists ruta_objectives_done_o on public.ruta_objectives_done (objective);
create table if not exists public.ruta_cards (
  id text primary key check (id ~ '^m[a-z0-9_]{2,30}$'), mission text not null references public.ruta_missions(id), n int not null default 1,
  es text not null, en text not null, active boolean not null default true
);
create index if not exists ruta_cards_m on public.ruta_cards (mission);
-- textos con fuente en borrador/data/ruta_lugares.json (campo "descubre")
insert into public.ruta_cards (id, mission, n, es, en) values
  ('m1_lancha', '1-1', 1, 'Lancha: en Oak Ridge se va en ella a trabajar, a comprar y a visitar.', 'Skiff: in Oak Ridge it takes you to work, to shop and to visit.'),
  ('m1_pilotes', '1-1', 2, 'Pilotes: mirá la marca verde, hasta ahí sube el agua.', 'Stilts: see the green line? That is how high the water gets.'),
  ('m1_iglesia', '1-1', 3, 'Iglesia de madera: en el pueblo se oye español e inglés isleño.', 'Wooden church: around town you hear Spanish and island English.'),
  ('m1_mangle', '1-1', 4, 'Mangle: sus raíces salen al aire para sostenerlo y respirar.', 'Mangrove: its roots rise into the air to hold it up and help it breathe.'),
  ('m1_arrecife', '1-1', 5, 'Arrecife: está vivo. Se mira, no se toca.', 'Reef: it is alive. Look, don''t touch.'),
  ('m2_pezloro', '1-2', 1, 'Pez loro: con su pico raspa el coral y fabrica arena.', 'Parrotfish: its beak scrapes coral and makes sand.'),
  ('m2_cuerno', '1-2', 2, 'Coral cuerno de ciervo: parece planta, pero es una colonia de animalitos.', 'Staghorn coral: it looks like a plant, but it is a colony of tiny animals.'),
  ('m2_mero', '1-2', 3, 'Meros y pargos se juntan aquí para reproducirse.', 'Groupers and snappers gather here to spawn.'),
  ('m2_tiburon', '1-2', 4, 'Tiburón de arrecife: vive en Roatán y está protegido.', 'Reef shark: it lives around Roatán and is protected.'),
  ('m3_bonacca', '1-3', 1, 'Bonacca: un pueblo de casas sobre pilotes frente a Guanaja.', 'Bonacca: a town of stilt houses just off Guanaja.'),
  ('m3_fragata', '1-3', 2, 'Fragata: alas larguísimas y cola en tijera.', 'Frigatebird: very long wings and a scissor tail.'),
  ('m3_tromba_d', '1-3', 3, 'Muchas trombas empiezan en el agua y crecen hacia arriba.', 'Many waterspouts start at the water and grow upward.'),
  ('m4_limpieza', '1-4', 1, 'Playa limpia: las tortugas confunden el plástico con medusas.', 'Clean beach: turtles mistake plastic for jellyfish.'),
  ('m4_huellas', '1-4', 2, 'Huellas en la arena: por aquí pasó una mamá tortuga.', 'Tracks in the sand: a mother turtle came through here.'),
  ('m4_baula', '1-4', 3, 'Tortuga baula: visita estas costas y es la tortuga marina más grande del mundo.', 'Leatherback: it visits these shores and is the largest sea turtle in the world.'),
  ('m4_casa', '1-4', 4, 'Casas de madera, sombra de árboles y senderos entre la laguna y el mar.', 'Wooden houses, tree shade and footpaths between lagoon and sea.'),
  ('m5_manati', '1-5', 1, 'Manatí: grandote, tranquilo y vulnerable. Vive en lagunas y ríos de la costa.', 'Manatee: big, gentle and vulnerable. It lives in coastal lagoons and rivers.'),
  ('m5_guara', '1-5', 2, 'Guacamaya verde mayor: está en peligro y vive en esta selva.', 'Great green macaw: endangered, and at home in this forest.'),
  ('m5_pipante', '1-5', 3, 'Pipante: canoa larga y angosta para subir el río.', 'Pipante: a long, narrow canoe for going upriver.'),
  ('m5_petro', '1-5', 4, 'Petroglifo: dibujo tallado en la roca hace muchísimo tiempo.', 'Petroglyph: a picture carved into rock a very long time ago.')
on conflict (id) do nothing;
create table if not exists public.ruta_cards_got (
  user_id uuid not null references public.profiles(id) on delete cascade, card text not null references public.ruta_cards(id), at timestamptz not null default now(), primary key (user_id, card)
);
create index if not exists ruta_cards_got_c on public.ruta_cards_got (card);
create table if not exists public.ruta_items (
  id text primary key check (id ~ '^p[a-z0-9_]{2,30}$'), kind text not null check (kind in ('tabla','sombrero','estela')), es text not null, en text not null,
  album text references public.ruta_missions(id),            -- si tiene misión: se gana completando sus postales, no sale en cofres
  active boolean not null default false                       -- encender cuando el juego ya tenga el modelo
);
insert into public.ruta_items (id, kind, es, en, album) values
  ('ptabla_oak_ridge', 'tabla', 'Tabla de Oak Ridge', 'Oak Ridge board', '1-1'), ('ptabla_pintada', 'tabla', 'Tabla pintada', 'Painted board', null),
  ('psombrero_pescador', 'sombrero', 'Sombrero de pescador', 'Fisherman hat', null), ('pestela_jade', 'estela', 'Estela de jade', 'Jade trail', null)
on conflict (id) do nothing;
create table if not exists public.ruta_items_got (
  user_id uuid not null references public.profiles(id) on delete cascade, item text not null references public.ruta_items(id), at timestamptz not null default now(), primary key (user_id, item)
);
create table if not exists public.ruta_chests (
  user_id uuid not null references public.profiles(id) on delete cascade, mission text not null references public.ruta_missions(id), day date not null default public.hn_today(),
  run uuid, prize jsonb not null, at timestamptz not null default now(), primary key (user_id, mission, day)
);

do $$ declare t text; begin
  foreach t in array array['ruta_race_levels','ruta_race_spots','ruta_race_runs','ruta_race_best','ruta_race_medals','ruta_race_ghosts','ruta_race_hidden','ruta_objectives','ruta_objectives_done','ruta_cards','ruta_cards_got','ruta_items','ruta_items_got','ruta_chests'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on public.%I from anon, authenticated, public', t);
    execute format('grant select on public.%I to authenticated', t);
    execute format('drop policy if exists "carrera leer" on public.%I', t);
    execute format('create policy "carrera leer" on public.%I for select to authenticated using (%s)', t,
      case when t in ('ruta_race_levels','ruta_cards','ruta_items') then 'true' when t in ('ruta_race_hidden','ruta_race_spots','ruta_objectives') then '(select public.is_admin())'
        else 'user_id = (select auth.uid()) or (select public.is_admin())' end);
  end loop;
end $$;

-- ===== Ayudantes (sin acceso desde la app) =====
create or replace function public.ruta_race_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select '{"time_pts":5000,"time_cap":8000,"disc_pts":200,"vmax":80,"ghost_max":150,"tokens":{},"chest":{"on":true,"tokens":[3,8],"cacao":[1,3],"odds":{"tokens":75,"cacao":15,"pieza":10}}}'::jsonb || coalesce(public.setting_json('ruta_carrera', null), '{}'::jsonb) $$;

-- Clasificación ordenada. p_m = misión ("1-1") o capítulo ("c1"); p_lv = nivel o "todos" (solo capítulo)
create or replace function public.ruta_race_list(p_m text, p_lv text, p_per text)
returns table (user_id uuid, score bigint, ms bigint, pos bigint) language sql stable security definer set search_path = '' as $$
  with b as (
    select b.user_id, b.mission, b.lv, b.score, b.ms, b.at from public.ruta_race_best b
      where p_per = 'all' and (p_lv = 'todos' or b.lv = p_lv) and (b.mission = p_m or (p_m like 'c%' and b.mission like substr(p_m, 2) || '-%'))
    union all
    select * from (select distinct on (r.user_id, r.mission, r.lv) r.user_id, r.mission, r.lv, r.score, r.ms, r.ended_at from public.ruta_race_runs r
      where p_per = 'week' and r.ranked and r.ended_at >= public.game_week_from() and (p_lv = 'todos' or r.lv = p_lv)
        and (r.mission = p_m or (p_m like 'c%' and r.mission like substr(p_m, 2) || '-%'))
      order by r.user_id, r.mission, r.lv, r.score desc, r.ms, r.ended_at) w)
  select b.user_id, sum(b.score), sum(b.ms), row_number() over (order by sum(b.score) desc, sum(b.ms), max(b.at), b.user_id)
    from b where not exists (select 1 from public.ruta_race_hidden h where h.user_id = b.user_id) group by b.user_id $$;

-- Mi puesto y quién está justo arriba
create or replace function public.ruta_race_pos(p_uid uuid, p_m text, p_lv text, p_per text) returns jsonb language sql stable security definer set search_path = '' as $$
  with l as materialized (select * from public.ruta_race_list(p_m, p_lv, p_per)), me as (select * from l where l.user_id = p_uid)
  select jsonb_build_object('pos', (select me.pos from me), 'total', (select count(*) from l),
    'above', (select jsonb_build_object('pos', a.pos, 'nick', public.game_nick_of(a.user_id), 'av', public.game_av_of(a.user_id), 'score', a.score, 'ms', a.ms, 'gap', a.score - me.score + 1)
      from l a, me where a.pos = me.pos - 1)) $$;

-- ¿La trayectoria cuadra con el tiempo enviado? Devuelve null si está bien o el motivo
create or replace function public.ruta_race_track_bad(p_t jsonb, p_ms int, p_min int, p_vmax numeric) returns text language plpgsql immutable set search_path = '' as $$
declare d int[]; dt int; n int; i int; o int; jumps int := 0; dist float; c int;
begin
  if p_t is null or jsonb_typeof(p_t) <> 'object' then return 'sin trayectoria'; end if;
  if p_t - 'v' - 'dt' - 'd' <> '{}'::jsonb or p_t->'v' is distinct from '1'::jsonb or jsonb_typeof(p_t->'dt') is distinct from 'number' or jsonb_typeof(p_t->'d') is distinct from 'array' then return 'formato de trayectoria'; end if;
  c := jsonb_array_length(p_t->'d');
  if c > 2700 or c < 60 or c % 6 <> 0 then return 'tamaño de trayectoria'; end if;
  begin
    if exists (select 1 from jsonb_array_elements(p_t->'d') e where jsonb_typeof(e) <> 'number') then return 'formato de trayectoria'; end if;
    dt := (p_t->>'dt')::int; select array_agg(e.v::int order by e.k) into d from jsonb_array_elements_text(p_t->'d') with ordinality e(v, k);
  exception when others then return 'formato de trayectoria'; end;
  if dt not between 100 and 2000 then return 'formato de trayectoria'; end if;
  n := c / 6;
  if abs((n - 1)::bigint * dt - p_ms) > dt + 250 then return 'la duración no coincide'; end if;
  if d[1] > 500 or d[(n - 1) * 6 + 1] < 9800 then return 'el recorrido no está completo'; end if;
  for i in 0 .. n - 1 loop
    o := i * 6;
    if d[o+1] not between 0 and 10000 or abs(d[o+2]::bigint) > 200000 or abs(d[o+3]::bigint) > 200000 or abs(d[o+4]::bigint) > 200000
       or d[o+5] not between -180 and 180 or d[o+6] not between 0 and 9 then return 'valores de trayectoria'; end if;
    if i > 0 then
      dist := sqrt((d[o+2] - d[o-4])::float ^ 2 + (d[o+3] - d[o-3])::float ^ 2 + (d[o+4] - d[o-2])::float ^ 2) / 100;
      if dist > p_vmax * dt / 1000 or d[o+1] - d[o-5] > 40000.0 * dt / p_min + 100 then jumps := jumps + 1; end if;
    end if;
  end loop;
  if jumps > 12 then return 'saltos imposibles'; end if;
  return null;
end $$;

-- Escondite al azar para el boleto dorado de una carrera (posición desde 0 y segundo mínimo); sin filas si la misión no tiene
create or replace function public.ruta_race_gold_spot(p_run uuid) returns table (i int, at int) language sql volatile security definer set search_path = '' as $$
  select (a.k - 1)::int, a.v from public.ruta_race_runs r join public.ruta_race_spots s on s.mission = r.mission cross join lateral unnest(s.gold_at) with ordinality a(v, k)
    where r.id = p_run order by public.bol_rand() limit 1 $$;

-- ===== Boleto dorado: las dos funciones de siempre aceptan además carreras de historia (kind 'ruta'). Nada cambia para los demás juegos =====
do $$ declare x record; d text; begin
  for x in select * from (values
    ('golden_roll(uuid,text)', 1, $a$    else
      select * into gr from public.game_runs x where x.id = golden_roll.run$a$, $b$    elsif g = 'ruta' and exists (select 1 from public.ruta_race_runs x where x.id = golden_roll.run) then
      if not exists (select 1 from public.ruta_race_runs x where x.id = golden_roll.run and x.user_id = uid and x.status = 'open' and x.started_at >= now() - interval '3 minutes') then raise exception 'Partida no válida'; end if;
    else
      select * into gr from public.game_runs x where x.id = golden_roll.run$b$),
    ('golden_roll(uuid,text)', 2, $a$      if g = 'cruza' then cl :=$a$, $b$      if g = 'ruta' and exists (select 1 from public.ruta_race_runs x where x.id = golden_roll.run) then   -- escondite de la carrera
        select k.i, k.at into cl, at from public.ruta_race_gold_spot(golden_roll.run) k; hit := cl is not null;
      end if;
      if g = 'cruza' then cl :=$b$),
    ('golden_claim(uuid,integer)', 1, $a$  else
    select * into gr from public.game_runs x where x.id = r.run$a$, $b$  elsif r.kind = 'ruta' and exists (select 1 from public.ruta_race_runs x where x.id = r.run) then
    if not exists (select 1 from public.ruta_race_runs x where x.id = r.run and x.user_id = uid and x.status = 'open' and x.started_at <= now() - make_interval(secs => r.at_s::float)) then
      raise exception 'El boleto dorado solo se agarra durante la carrera'; end if;
  else
    select * into gr from public.game_runs x where x.id = r.run$b$)
  ) v(f, i, a, b) order by f, i loop
    d := pg_get_functiondef(('public.' || x.f)::regprocedure);
    continue when position(x.b in d) > 0;
    if (length(d) - length(replace(d, x.a, ''))) / length(x.a) <> 1 then raise exception 'No se reconoce % (%)', x.f, x.i; end if;
    execute replace(d, x.a, x.b);
  end loop;
end $$;

-- ===== App =====
create or replace function public.ruta_race_state() returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.ruta_race_cfg(); r jsonb := public.ruta_cfg(); ch int := coalesce((r->>'chapters')::int, 1); base jsonb;
begin
  base := jsonb_build_object('on', coalesce((r->>'on')::boolean, false), 'tokens', c->'tokens',
    'score', jsonb_build_object('time_pts', c->'time_pts', 'time_cap', c->'time_cap', 'disc_pts', c->'disc_pts'),
    'levels', (select coalesce(jsonb_object_agg(z.mission, z.j), '{}'::jsonb) from (select l.mission, jsonb_object_agg(l.lv, to_jsonb(l) - 'mission' - 'lv') j
        from public.ruta_race_levels l join public.ruta_missions m on m.id = l.mission where m.active and m.chapter <= ch group by l.mission) z),
    -- el objetivo secreto viaja sin texto hasta que se cumple
    'goals', (select coalesce(jsonb_object_agg(z.mission, z.j), '{}'::jsonb) from (select o.mission, jsonb_agg(jsonb_build_object('id', o.id, 'secret', o.secret, 'tokens', o.tokens, 'done', q.user_id is not null)
          || case when o.secret and q.user_id is null then '{}'::jsonb else jsonb_build_object('es', o.es, 'en', o.en) end order by o.n, o.id) j
        from public.ruta_objectives o join public.ruta_missions m on m.id = o.mission left join public.ruta_objectives_done q on q.objective = o.id and q.user_id = uid
        where o.active and m.active and m.chapter <= ch group by o.mission) z),
    'cards', (select coalesce(jsonb_object_agg(z.mission, z.j), '{}'::jsonb) from (select o.mission, jsonb_agg(jsonb_build_object('id', o.id, 'es', o.es, 'en', o.en, 'got', q.user_id is not null) order by o.n, o.id) j
        from public.ruta_cards o join public.ruta_missions m on m.id = o.mission left join public.ruta_cards_got q on q.card = o.id and q.user_id = uid
        where o.active and m.active and m.chapter <= ch group by o.mission) z),
    'items', (select coalesce(jsonb_agg(jsonb_build_object('id', i.id, 'kind', i.kind, 'es', i.es, 'en', i.en, 'album', i.album, 'got', q.user_id is not null) order by i.kind, i.id), '[]'::jsonb)
        from public.ruta_items i left join public.ruta_items_got q on q.item = i.id and q.user_id = uid where i.active));
  if uid is null then return base || jsonb_build_object('guest', true, 'me', '{}'::jsonb, 'chests', '[]'::jsonb, 'gold', null); end if;
  return base || jsonb_build_object('gold', public.gold_info(uid) || jsonb_build_object('open', public.gold_ok(uid)),
    'chests', (select coalesce(jsonb_agg(s.mission order by s.mission), '[]'::jsonb) from public.ruta_race_spots s join public.ruta_missions m on m.id = s.mission
      where m.active and m.chapter <= ch and s.chest_at <> '{}' and coalesce((c->'chest'->>'on')::boolean, true)
        and not exists (select 1 from public.ruta_chests k where k.user_id = uid and k.mission = s.mission and k.day = public.hn_today())),
    'me', (select coalesce(jsonb_object_agg(z.mission, z.j), '{}'::jsonb) from (select b.mission, jsonb_object_agg(b.lv,
      jsonb_build_object('score', b.score, 'ms', b.ms, 'medal', b.medal)) j from public.ruta_race_best b where b.user_id = uid group by b.mission) z));
end $$;

create or replace function public.ruta_race_start(m text, nivel text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.ruta_cfg(); mi public.ruta_missions; prev text; n1 int; rid uuid; cs int; ca int; g jsonb;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ruta' || uid::text));
  select (select count(*) from public.ruta_race_runs r where r.user_id = uid and r.started_at > now() - interval '1 minute')
       + (select count(*) from public.ruta_runs r where r.user_id = uid and r.started_at > now() - interval '1 minute') into n1;
  if n1 >= least(20, greatest(1, coalesce((c->>'rate_min')::int, 20))) then raise exception 'Muchas partidas seguidas: espera un minuto'; end if;
  select * into mi from public.ruta_missions x where x.id = ruta_race_start.m and x.active;
  if mi.id is null then raise exception 'Misión no válida'; end if;
  if mi.chapter > coalesce((c->>'chapters')::int, 1) then raise exception 'Ese capítulo todavía no está abierto'; end if;
  if not exists (select 1 from public.ruta_race_levels l where l.mission = mi.id and l.lv = ruta_race_start.nivel) then raise exception 'Nivel no válido'; end if;
  select x.id into prev from public.ruta_missions x where x.active and (x.chapter, x.n) < (mi.chapter, mi.n) order by x.chapter desc, x.n desc limit 1;
  if prev is not null and not exists (select 1 from public.ruta_progress p where p.user_id = uid and p.mission in (prev, mi.id)) then
    raise exception 'Primero termina la misión %', prev; end if;
  update public.ruta_race_runs r set status = 'left', ended_at = now() where r.user_id = uid and r.status = 'open';
  -- cofre del día: escondite al azar, solo si hoy no lo ha abierto en esta misión
  if coalesce((public.ruta_race_cfg()->'chest'->>'on')::boolean, true) and not exists (select 1 from public.ruta_chests k where k.user_id = uid and k.mission = mi.id and k.day = public.hn_today()) then
    select (a.k - 1)::int, a.v into cs, ca from public.ruta_race_spots s cross join lateral unnest(s.chest_at) with ordinality a(v, k) where s.mission = mi.id order by random() limit 1;
  end if;
  insert into public.ruta_race_runs (user_id, mission, lv, chest_spot) values (uid, mi.id, ruta_race_start.nivel, cs) returning id into rid;
  insert into public.game_profile (user_id) values (uid) on conflict do nothing;
  -- la única tirada de esta carrera; si falla, la carrera empieza igual, sin boleto dorado
  begin g := public.golden_roll(rid, 'ruta'); exception when others then raise warning 'ruta_race_start dorado: %', sqlerrm; g := '{"hit":false}'; end;
  return jsonb_build_object('run', rid, 'm', mi.id, 'nivel', ruta_race_start.nivel,
    'chest', case when cs is not null then jsonb_build_object('spot', cs, 'at', ca) end,
    'gold', case when (g->>'hit')::boolean then jsonb_build_object('spot', g->'cell', 'at', g->'at') end);
end $$;

-- Abrir el cofre del día (con la carrera abierta y pasado el tiempo mínimo de su escondite). El contenido lo decide el servidor.
create or replace function public.ruta_chest(run uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.ruta_race_cfg()->'chest'; r public.ruta_race_runs; mn int; u numeric; od jsonb; k text; tot numeric; it public.ruta_items; a int; b int; amt int; pz jsonb;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ruta' || uid::text));
  select * into r from public.ruta_race_runs x where x.id = ruta_chest.run and x.user_id = uid;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.chest_spot is null or exists (select 1 from public.ruta_chests z where z.user_id = uid and z.mission = r.mission and z.day = public.hn_today()) then raise exception 'Ya abriste el cofre de hoy en esta misión'; end if;
  select s.chest_at[r.chest_spot + 1] into mn from public.ruta_race_spots s where s.mission = r.mission;
  if r.status <> 'open' or now() - r.started_at < make_interval(secs => coalesce(mn, 10)) then raise exception 'El cofre solo se abre durante la carrera'; end if;
  od := coalesce(c->'odds', '{}'::jsonb);
  select sum(greatest(0, e.v::numeric)) into tot from jsonb_each_text(od) e(k, v);
  u := random() * coalesce(tot, 0);
  k := case when u < coalesce((od->>'pieza')::numeric, 0) then 'pieza' when u < coalesce((od->>'pieza')::numeric, 0) + coalesce((od->>'cacao')::numeric, 0) then 'cacao' else 'tokens' end;
  if k = 'pieza' then
    select * into it from public.ruta_items i where i.active and i.album is null and not exists (select 1 from public.ruta_items_got q where q.user_id = uid and q.item = i.id) order by random() limit 1;
    if it.id is null then k := 'tokens'; end if;       -- ya las tiene todas (o todavía no hay)
  end if;
  if k = 'pieza' then
    insert into public.ruta_items_got (user_id, item) values (uid, it.id) on conflict do nothing;
    pz := jsonb_build_object('type', 'pieza', 'item', jsonb_build_object('id', it.id, 'kind', it.kind, 'es', it.es, 'en', it.en));
  else
    a := greatest(1, least(50, (c->k->>0)::int)); b := greatest(a, least(50, (c->k->>1)::int)); amt := a + floor(random() * (b - a + 1))::int;
    pz := jsonb_build_object('type', k, 'amount', amt);
    if k = 'cacao' then insert into public.cacao_log (user_id, amount, kind, ref) values (uid, amt, 'ruta', 'Cofre ' || r.mission);
    else insert into public.fichas_log (user_id, amount, kind, ref) values (uid, amt, 'ruta', 'Cofre ' || r.mission); end if;
  end if;
  insert into public.ruta_chests (user_id, mission, day, run, prize) values (uid, r.mission, public.hn_today(), r.id, pz);
  return jsonb_build_object('ok', true, 'prize', pz, 'tokens', public.tokens_of(uid), 'cacao', public.cacao_of(uid));
end $$;

-- extra = {"goals":[ids de objetivos cumplidos],"cards":[ids de postales vistas]}
create or replace function public.ruta_race_end(run uuid, ms integer, style integer, disc integer, track jsonb default null, extra jsonb default '{}') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); v_ms int := ruta_race_end.ms; v_sty int := coalesce(ruta_race_end.style, 0); v_dis int := coalesce(ruta_race_end.disc, 0); v_tr jsonb := ruta_race_end.track;
  c jsonb := public.ruta_race_cfg(); rc jsonb := public.ruta_cfg(); r public.ruta_race_runs; l public.ruta_race_levels; mi public.ruta_missions; b public.ruta_race_best;
  el bigint; err text; bad text; tp int; dp int; sc int; md int := 0; i int; pay int; tk int := 0; ca int := 0; news int[] := '{}'; isfirst boolean; rec boolean := false; st int; passed jsonb := null;
  gl text[] := '{}'; cr text[] := '{}'; o record; g_new jsonb := '[]'; c_new jsonb := '[]'; i_new jsonb := '[]';
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ruta' || uid::text));
  select * into r from public.ruta_race_runs x where x.id = ruta_race_end.run and x.user_id = uid for update;
  if r.id is null then raise exception 'Partida no válida'; end if;
  if r.status <> 'open' then raise exception 'Esta partida ya terminó'; end if;
  select * into l from public.ruta_race_levels x where x.mission = r.mission and x.lv = r.lv;
  select * into mi from public.ruta_missions x where x.id = r.mission;
  el := least(floor(extract(epoch from now() - r.started_at) * 1000), 2000000000);
  err := case when v_ms is null or v_ms < l.min_ms then 'Tiempo imposible para esta misión' when v_ms > l.max_ms then 'La carrera duró demasiado'
    when v_ms > el + 3000 then 'El tiempo no coincide con el del servidor'
    when el > 3600000 then 'La partida estuvo abierta demasiado tiempo'
    when v_sty < 0 or v_sty > l.style_max then 'Puntos de estilo imposibles' when v_dis < 0 or v_dis > l.disc_max then 'Descubrimientos imposibles' end;
  if err is not null then
    update public.ruta_race_runs x set status = 'rejected', ended_at = now(), why = err, real_ms = el where x.id = r.id;
    return jsonb_build_object('ok', false, 'ranked', false, 'error', err, 'score', 0, 'medal', 0, 'tokens', 0, 'cacao', 0, 'state', public.ruta_state());
  end if;
  tp := least((c->>'time_cap')::numeric, floor((c->>'time_pts')::numeric * l.guazalo_ms / v_ms))::int; dp := v_dis * (c->>'disc_pts')::int; sc := tp + v_sty + dp;
  for i in 1..4 loop if sc >= l.medals[i] and (i < 4 or v_ms <= l.jade_ms) then md := i; end if; end loop;
  bad := public.ruta_race_track_bad(v_tr, v_ms, l.min_ms, (c->>'vmax')::numeric);
  select * into b from public.ruta_race_best x where x.user_id = uid and x.mission = r.mission and x.lv = r.lv for update;

  -- la historia avanza con cualquier nivel; el primer pago de la misión es el mismo de ruta_end y se hace una sola vez
  st := case when bad is not null or md < 2 then 1 when md = 2 then 2 else 3 end;
  isfirst := not exists (select 1 from public.ruta_progress p where p.user_id = uid and p.mission = r.mission);
  insert into public.ruta_progress as x (user_id, mission, stars) values (uid, r.mission, st)
    on conflict on constraint ruta_progress_pkey do update set stars = greatest(x.stars, excluded.stars), updated_at = now();
  if isfirst then tk := greatest(0, least(coalesce(mi.tokens, (rc->>'mission')::int, 0), 100)); end if;
  if not exists (select 1 from public.ruta_missions x where x.chapter = mi.chapter and x.active
                  and not exists (select 1 from public.ruta_progress q where q.user_id = uid and q.mission = x.id)) then
    ca := greatest(0, least(coalesce((rc->>'cacao')::int, 0), 200));
    insert into public.ruta_chapters (user_id, chapter, cacao) values (uid, mi.chapter, ca) on conflict do nothing;
    if not found then ca := 0;
    elsif ca > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (uid, ca, 'ruta', 'Ruta capítulo ' || mi.chapter); end if;
  end if;

  -- postales (no pagan) y objetivos (pago único, solo con carrera que cuadra)
  if jsonb_typeof(ruta_race_end.extra->'goals') = 'array' then select coalesce(array_agg(e.v), '{}') into gl from (select v from jsonb_array_elements_text(ruta_race_end.extra->'goals') v limit 30) e; end if;
  if jsonb_typeof(ruta_race_end.extra->'cards') = 'array' then select coalesce(array_agg(e.v), '{}') into cr from (select v from jsonb_array_elements_text(ruta_race_end.extra->'cards') v limit 30) e; end if;
  for o in select x.id from public.ruta_cards x where x.mission = r.mission and x.active and x.id = any(cr) order by x.n, x.id loop
    insert into public.ruta_cards_got (user_id, card) values (uid, o.id) on conflict do nothing;
    if found then c_new := c_new || to_jsonb(o.id); end if;
  end loop;
  if c_new <> '[]'::jsonb and not exists (select 1 from public.ruta_cards x where x.mission = r.mission and x.active and not exists (select 1 from public.ruta_cards_got q where q.user_id = uid and q.card = x.id)) then
    for o in select x.id, x.kind, x.es, x.en, x.active from public.ruta_items x where x.album = r.mission loop
      insert into public.ruta_items_got (user_id, item) values (uid, o.id) on conflict do nothing;
      if found and o.active then i_new := i_new || jsonb_build_object('id', o.id, 'kind', o.kind, 'es', o.es, 'en', o.en); end if;
    end loop;
  end if;
  if bad is null then
    for o in select x.id, x.es, x.en, x.secret, x.tokens from public.ruta_objectives x where x.mission = r.mission and x.active and x.id = any(gl) order by x.n, x.id loop
      insert into public.ruta_objectives_done (user_id, objective, tokens) values (uid, o.id, o.tokens) on conflict do nothing;
      if found then tk := tk + o.tokens; g_new := g_new || jsonb_build_object('id', o.id, 'es', o.es, 'en', o.en, 'secret', o.secret, 'tokens', o.tokens); end if;
    end loop;
    for i in 1..md loop       -- ganar oro cuenta también plata y bronce
      pay := greatest(0, least(coalesce((c->'tokens'->r.lv->>(i - 1))::int, 0), 50));
      insert into public.ruta_race_medals (user_id, mission, lv, medal, tokens) values (uid, r.mission, r.lv, i, pay) on conflict do nothing;
      if found then news := news || i; tk := tk + pay; end if;
    end loop;
    if b.user_id is null or (sc, -v_ms) > (b.score, -b.ms) then
      rec := b.user_id is not null;
      if not exists (select 1 from public.ruta_race_hidden h where h.user_id = uid) then
        select jsonb_build_object('n', count(*), 'nicks', coalesce((jsonb_agg(public.game_nick_of(z.user_id) order by z.pos) filter (where z.k <= 3)), '[]'::jsonb)) into passed
          from (select q.*, row_number() over (order by q.pos) k from public.ruta_race_list(r.mission, r.lv, 'all') q
            where q.user_id <> uid and (q.score, -q.ms) < (sc, -v_ms) and (q.score, -q.ms) > (coalesce(b.score, 0), -coalesce(b.ms, 2000000000))) z;
      end if;
      insert into public.ruta_race_best as x (user_id, mission, lv, score, ms, medal, run_id) values (uid, r.mission, r.lv, sc, v_ms, md, r.id)
        on conflict on constraint ruta_race_best_pkey do update set score = excluded.score, ms = excluded.ms, medal = greatest(x.medal, excluded.medal), run_id = excluded.run_id, at = now();
      insert into public.ruta_race_ghosts as x (user_id, mission, lv, dt, d)
        select uid, r.mission, r.lv, (v_tr->>'dt')::int, array_agg(e.v::int order by e.k) from jsonb_array_elements_text(v_tr->'d') with ordinality e(v, k)
        on conflict on constraint ruta_race_ghosts_pkey do update set dt = excluded.dt, d = excluded.d, at = now();
      -- tope de repeticiones por misión y nivel: se borran las más viejas (la marca se conserva)
      delete from public.ruta_race_ghosts g where g.mission = r.mission and g.lv = r.lv and g.user_id in (select w.user_id from public.ruta_race_ghosts w
        where w.mission = r.mission and w.lv = r.lv and w.user_id <> uid order by w.at desc offset greatest(1, least((c->>'ghost_max')::int, 1000)) - 1);
    elsif md > b.medal then
      update public.ruta_race_best x set medal = md where x.user_id = uid and x.mission = r.mission and x.lv = r.lv;
    end if;
  end if;
  if tk > 0 then insert into public.fichas_log (user_id, amount, kind, ref) values (uid, tk, 'ruta', 'Carrera ' || r.mission || ' ' || r.lv); end if;
  update public.ruta_race_runs x set status = 'ok', ended_at = now(), ranked = (bad is null), why = bad, real_ms = el, ms = v_ms, style = v_sty, disc = v_dis, score = sc, medal = md, tokens = tk where x.id = r.id;
  select * into b from public.ruta_race_best x where x.user_id = uid and x.mission = r.mission and x.lv = r.lv;
  return jsonb_build_object('ok', true, 'ranked', bad is null, 'why', bad, 'score', sc, 'parts', jsonb_build_object('time', tp, 'style', v_sty, 'disc', dp), 'ms', v_ms, 'medal', md,
    'medal_best', coalesce(b.medal, 0), 'medals_new', to_jsonb(news), 'beat_guazalo', v_ms < l.guazalo_ms, 'new_record', rec, 'best', b.score,
    'tokens', tk, 'cacao', ca, 'first', isfirst, 'goals_new', g_new, 'cards_new', c_new, 'items_new', i_new, 'passed', coalesce(passed, '{"n":0,"nicks":[]}'::jsonb),
    'rank', jsonb_build_object('week', public.ruta_race_pos(uid, r.mission, r.lv, 'week'), 'all', public.ruta_race_pos(uid, r.mission, r.lv, 'all')), 'state', public.ruta_state());
end $$;

create or replace function public.ruta_ghost(m text, nivel text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); l public.ruta_race_levels; b public.ruta_race_best; riv jsonb; mine jsonb;
begin
  select * into l from public.ruta_race_levels x where x.mission = ruta_ghost.m and x.lv = ruta_ghost.nivel;
  if l.mission is null then raise exception 'Misión o nivel no válido'; end if;
  if uid is not null then select * into b from public.ruta_race_best x where x.user_id = uid and x.mission = l.mission and x.lv = l.lv; end if;
  if b.user_id is not null then
    select jsonb_build_object('kind', 'player', 'nick', public.game_nick_of(o.user_id), 'av', public.game_av_of(o.user_id), 'score', o.score, 'ms', o.ms, 'track', jsonb_build_object('v', 1, 'dt', g.dt, 'd', to_jsonb(g.d))) into riv
      from public.ruta_race_best o join public.ruta_race_ghosts g on g.user_id = o.user_id and g.mission = o.mission and g.lv = o.lv
      where o.mission = l.mission and o.lv = l.lv and o.user_id <> uid and (o.score, -o.ms) > (b.score, -b.ms)
        and not exists (select 1 from public.ruta_race_hidden h where h.user_id = o.user_id)
      order by o.score, o.ms desc limit 1;
    select jsonb_build_object('score', b.score, 'ms', b.ms, 'track', (select jsonb_build_object('v', 1, 'dt', g.dt, 'd', to_jsonb(g.d)) from public.ruta_race_ghosts g
      where g.user_id = uid and g.mission = l.mission and g.lv = l.lv)) into mine;
  end if;
  return jsonb_build_object('rival', coalesce(riv, jsonb_build_object('kind', 'guazalo', 'ms', l.guazalo_ms)), 'mine', mine, 'guazalo_ms', l.guazalo_ms);
end $$;

create or replace function public.ruta_race_board(m text, nivel text, per text default 'week', n integer default 50) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); lim int := greatest(1, least(coalesce(ruta_race_board.n, 50), 50)); p text := case when ruta_race_board.per = 'all' then 'all' else 'week' end; top jsonb; me jsonb; tot bigint; pos jsonb;
begin
  if coalesce(m, '') !~ '^([1-9][0-9]?-[1-9][0-9]?|c[1-9][0-9]?)$' then raise exception 'Misión no válida'; end if;
  if nivel is null or not (nivel in ('explorador','aventurero','leyenda') or (nivel = 'todos' and m like 'c%')) then raise exception 'Nivel no válido'; end if;
  select coalesce(jsonb_agg(jsonb_build_object('pos', q.pos, 'nick', public.game_nick_of(q.user_id), 'av', public.game_av_of(q.user_id), 'score', q.score, 'ms', q.ms, 'me', q.user_id is not distinct from uid) order by q.pos)
      filter (where q.pos <= lim), '[]'::jsonb), count(*) into top, tot from public.ruta_race_list(m, nivel, p) q;
  if uid is not null then
    select jsonb_build_object('pos', q.pos, 'score', q.score, 'ms', q.ms) into me from public.ruta_race_list(m, nivel, p) q where q.user_id = uid;
    if me is not null then pos := public.ruta_race_pos(uid, m, nivel, p); end if;
  end if;
  return jsonb_build_object('m', m, 'nivel', nivel, 'per', p, 'total', tot, 'top', top, 'me', me, 'above', nullif(pos->'above', 'null'::jsonb));
end $$;

-- ===== Panel =====
create or replace function public.ruta_race_admin(m text default '1-1', nivel text default 'explorador', per text default 'week') returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare p text := case when ruta_race_admin.per = 'all' then 'all' else 'week' end;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('cfg', public.ruta_race_cfg(),
    'levels', (select coalesce(jsonb_agg(to_jsonb(l) order by l.mission, l.guazalo_ms desc), '[]'::jsonb) from public.ruta_race_levels l),
    'spots', (select coalesce(jsonb_agg(to_jsonb(s) order by s.mission), '[]'::jsonb) from public.ruta_race_spots s),
    'goals', (select coalesce(jsonb_agg(to_jsonb(o) || jsonb_build_object('done', (select count(*) from public.ruta_objectives_done q where q.objective = o.id)) order by o.mission, o.n), '[]'::jsonb) from public.ruta_objectives o),
    'items', (select coalesce(jsonb_agg(to_jsonb(i) || jsonb_build_object('got', (select count(*) from public.ruta_items_got q where q.item = i.id)) order by i.id), '[]'::jsonb) from public.ruta_items i),
    'stats', (select jsonb_build_object('runs', count(*) filter (where r.status = 'ok'), 'players', count(distinct r.user_id), 'unranked', count(*) filter (where r.status = 'ok' and not r.ranked), 'rejected', count(*) filter (where r.status = 'rejected'), 'tokens', coalesce(sum(r.tokens), 0)) from public.ruta_race_runs r)
      || jsonb_build_object('chests', (select count(*) from public.ruta_chests), 'gold', (select count(*) from public.golden_rolls x join public.ruta_race_runs y on y.id = x.run where x.claimed_at is not null)),
    'ghosts', (select count(*) from public.ruta_race_ghosts), 'ghosts_kb', (select coalesce(sum(pg_column_size(g.d)) / 1024, 0) from public.ruta_race_ghosts g),
    -- extra_s: segundos que la partida estuvo abierta de más (pausas, o un tiempo inventado)
    'top', (select coalesce(jsonb_agg(jsonb_build_object('user_id', q.user_id, 'pos', q.pos, 'nick', public.game_nick_of(q.user_id), 'score', q.score, 'ms', q.ms,
        'extra_s', (select round((r.real_ms - r.ms) / 1000.0) from public.ruta_race_best b join public.ruta_race_runs r on r.id = b.run_id where b.user_id = q.user_id and b.mission = m and b.lv = nivel),
        'bad', (select count(*) from public.ruta_race_runs r where r.user_id = q.user_id and (r.status = 'rejected' or (r.status = 'ok' and not r.ranked)))) order by q.pos), '[]'::jsonb)
      from public.ruta_race_list(m, nivel, p) q where q.pos <= 30),
    'hidden', (select coalesce(jsonb_agg(jsonb_build_object('user_id', h.user_id, 'nick', public.game_nick_of(h.user_id), 'why', h.why, 'at', h.at) order by h.at desc), '[]'::jsonb) from public.ruta_race_hidden h));
end $$;

create or replace function public.ruta_race_admin_hide(uid uuid, hide boolean, why text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if ruta_race_admin_hide.hide then
    insert into public.ruta_race_hidden (user_id, why, by_admin) values (ruta_race_admin_hide.uid, left(ruta_race_admin_hide.why, 200), auth.uid()) on conflict do nothing;
  else delete from public.ruta_race_hidden h where h.user_id = ruta_race_admin_hide.uid; end if;
  return jsonb_build_object('ok', true, 'hidden', coalesce(ruta_race_admin_hide.hide, false));
end $$;

-- cfg: valores generales · lv: [{mission, lv, guazalo_ms, …}] · spots: [{mission, gold_at, chest_at}] · items: [{id, active}] (lo que no venga se queda igual)
create or replace function public.ruta_race_admin_save(cfg jsonb default null, lv jsonb default null, spots jsonb default null, items jsonb default null) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c jsonb; k text; e jsonb; o public.ruta_race_levels; s public.ruta_race_spots; i int;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if ruta_race_admin_save.cfg is not null then
    select public.ruta_race_cfg() || coalesce(jsonb_object_agg(x.key, x.value), '{}'::jsonb) into c from jsonb_each(ruta_race_admin_save.cfg) x
      where x.key in ('time_pts','time_cap','disc_pts','vmax','ghost_max','tokens','chest') and x.value <> 'null'::jsonb;
    if (c->>'time_pts')::int not between 1 and 100000 or (c->>'time_cap')::int not between 1 and 200000 or (c->>'disc_pts')::int not between 0 and 10000
       or (c->>'vmax')::numeric not between 5 and 1000 or (c->>'ghost_max')::int not between 1 and 1000 then raise exception 'Valores de la carrera no válidos'; end if;
    foreach k in array array['explorador','aventurero','leyenda'] loop
      for i in 0..3 loop if coalesce((c->'tokens'->k->>i)::int, -1) not between 0 and 50 then raise exception 'Tokens por medalla de %: cuatro números de 0 a 50', k; end if; end loop;
    end loop;
    if jsonb_typeof(c->'chest'->'on') is distinct from 'boolean' or coalesce((c->'chest'->'tokens'->>0)::int, 0) < 1 or coalesce((c->'chest'->'tokens'->>1)::int, 99) > 50
       or coalesce((c->'chest'->'cacao'->>0)::int, 0) < 1 or coalesce((c->'chest'->'cacao'->>1)::int, 99) > 20 or exists (select 1 from unnest(array['tokens','cacao','pieza']) q where coalesce((c->'chest'->'odds'->>q)::numeric, -1) not between 0 and 1000)
      then raise exception 'Cofre no válido: tokens de 1 a 50, cacao de 1 a 20 y probabilidades desde 0'; end if;
    insert into public.settings (key, value) values ('ruta_carrera', c::text) on conflict (key) do update set value = excluded.value;
  end if;
  if ruta_race_admin_save.lv is not null then
    for e in select * from jsonb_array_elements(ruta_race_admin_save.lv) loop
      select * into o from public.ruta_race_levels x where x.mission = e->>'mission' and x.lv = e->>'lv';
      if o.mission is null then raise exception 'Misión o nivel no válido'; end if;
      o := jsonb_populate_record(o, e - 'mission' - 'lv');
      begin
        update public.ruta_race_levels x set guazalo_ms = o.guazalo_ms, min_ms = o.min_ms, max_ms = o.max_ms, style_max = o.style_max, disc_max = o.disc_max, medals = o.medals, jade_ms = o.jade_ms
          where x.mission = o.mission and x.lv = o.lv;
      exception when check_violation or not_null_violation then raise exception 'Revisa % %: mínimo < Don Guazalo ≤ máximo, y medallas de menor a mayor', o.mission, o.lv; end;
    end loop;
  end if;
  if ruta_race_admin_save.spots is not null then
    for e in select * from jsonb_array_elements(ruta_race_admin_save.spots) loop
      select * into s from public.ruta_race_spots x where x.mission = e->>'mission';
      if s.mission is null then raise exception 'Misión no válida'; end if;
      s := jsonb_populate_record(s, e - 'mission');
      if s.gold_at is null or s.chest_at is null or cardinality(s.gold_at) > 50 or cardinality(s.chest_at) > 50 or exists (select 1 from unnest(s.gold_at || s.chest_at) q where q is null or q not between 5 and 600) then raise exception 'Escondites: segundos de 5 a 600'; end if;
      update public.ruta_race_spots x set gold_at = s.gold_at, chest_at = s.chest_at where x.mission = s.mission;
    end loop;
  end if;
  if ruta_race_admin_save.items is not null then
    for e in select * from jsonb_array_elements(ruta_race_admin_save.items) loop
      update public.ruta_items x set active = (e->>'active')::boolean where x.id = e->>'id' and e->>'active' is not null;
    end loop;
  end if;
  return public.ruta_race_admin();
end $$;

-- ===== Permisos =====
revoke all on function public.ruta_race_cfg(), public.ruta_race_list(text, text, text), public.ruta_race_pos(uuid, text, text, text), public.ruta_race_track_bad(jsonb, int, int, numeric), public.ruta_race_gold_spot(uuid),
  public.ruta_race_state(), public.ruta_race_start(text, text), public.ruta_chest(uuid), public.ruta_race_end(uuid, integer, integer, integer, jsonb, jsonb), public.ruta_ghost(text, text), public.ruta_race_board(text, text, text, integer),
  public.ruta_race_admin(text, text, text), public.ruta_race_admin_hide(uuid, boolean, text), public.ruta_race_admin_save(jsonb, jsonb, jsonb, jsonb) from public, anon, authenticated;
grant execute on function public.ruta_race_state(), public.ruta_race_board(text, text, text, integer), public.ruta_ghost(text, text) to anon, authenticated;
grant execute on function public.ruta_race_start(text, text), public.ruta_chest(uuid), public.ruta_race_end(uuid, integer, integer, integer, jsonb, jsonb),
  public.ruta_race_admin(text, text, text), public.ruta_race_admin_hide(uuid, boolean, text), public.ruta_race_admin_save(jsonb, jsonb, jsonb, jsonb) to authenticated;
