-- golden_roll: arregla la limpieza (columna ambigua) y limita a 40 intentos al día por persona
CREATE OR REPLACE FUNCTION public.golden_roll(run uuid, g text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); gr public.game_runs; fr public.fichas_runs; r public.golden_rolls; hit boolean; at numeric; cl int; qid int; q public.trivia_q;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if g not in ('vuelo','atrapa','memoria','trivia','cruza','ruta') then raise exception 'Juego no válido'; end if;
  perform pg_advisory_xact_lock(hashtext('gold:' || uid::text));
  select * into r from public.golden_rolls where golden_rolls.run = golden_roll.run;
  if r.id is not null then
    if r.user_id <> uid or r.kind <> g then raise exception 'Partida no válida'; end if;
  else
    if g = 'cruza' then
      select * into fr from public.fichas_runs f where f.id = golden_roll.run and f.user_id = uid and f.kind = 'cruza';
      if fr.id is null or fr.status <> 'open' or fr.step <> 0 or fr.started_at < now() - interval '5 minutes' then raise exception 'Partida no válida'; end if;
    elsif g = 'ruta' and exists (select 1 from public.ruta_race_runs x where x.id = golden_roll.run) then
      if not exists (select 1 from public.ruta_race_runs x where x.id = golden_roll.run and x.user_id = uid and x.status = 'open' and x.started_at >= now() - interval '3 minutes') then raise exception 'Partida no válida'; end if;
    else
      select * into gr from public.game_runs x where x.id = golden_roll.run and x.user_id = uid and x.game = g;
      if gr.id is null or gr.status <> 'open' or gr.started_at < now() - interval '3 minutes' then raise exception 'Partida no válida'; end if;
    end if;
    hit := public.gold_ok(uid)
      and (select count(*) from public.golden_rolls x where x.user_id = uid and x.kind <> 'caja' and x.created_at >= (public.hn_today()::timestamp at time zone 'America/Tegucigalpa')) < 40   -- 40 intentos al día
      and public.bol_rand() < 1.0 / greatest(1, coalesce((public.gold_cfg()->>'game_n')::int, 120));
    if hit then
      if g in ('vuelo','atrapa','ruta') then at := 4 + floor(public.bol_rand() * 12); end if;           -- aparece entre los 4 y 15 s
      if g = 'ruta' and exists (select 1 from public.ruta_race_runs x where x.id = golden_roll.run) then   -- escondite de la carrera
        select k.i, k.at into cl, at from public.ruta_race_gold_spot(golden_roll.run) k; hit := cl is not null;
      end if;
      if g = 'cruza' then cl := 1 + floor(public.bol_rand() * least(5, greatest(1, fr.n)))::int; end if;  -- casilla 1..5, al azar e independiente del peligro
      if g = 'trivia' then select x.id into qid from public.trivia_q x where x.active order by public.bol_rand() limit 1; end if;
    end if;
    insert into public.golden_rolls (user_id, kind, run, hit, at_s, cell, q_id) values (uid, g, golden_roll.run, hit, at, cl, qid) returning * into r;
    if public.bol_rand() < 0.02 then delete from public.golden_rolls x where not x.hit and x.created_at < now() - interval '2 days'; end if;
  end if;
  if not r.hit or r.claimed_at is not null then return jsonb_build_object('hit', false); end if;
  if r.q_id is not null then select * into q from public.trivia_q where id = r.q_id; end if;
  return jsonb_build_object('hit', true, 'at', r.at_s, 'cell', r.cell,
    'q', case when q.id is not null then jsonb_build_object('q', q.q, 'q_en', q.q_en, 'opts', to_jsonb(q.opts), 'opts_en', to_jsonb(q.opts_en)) end);
end $function$;
