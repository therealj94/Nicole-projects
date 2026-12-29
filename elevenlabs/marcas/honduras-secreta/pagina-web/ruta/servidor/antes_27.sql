-- golden_roll y golden_claim ANTES de 27_ruta_carrera.sql (correr este archivo para volver atrás).

CREATE OR REPLACE FUNCTION public.golden_claim(run uuid, ans integer DEFAULT NULL::integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); r public.golden_rolls; gr public.game_runs; fr public.fichas_runs; s text; good int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('gold:' || uid::text));
  select * into r from public.golden_rolls x where x.run = golden_claim.run and x.user_id = uid for update;
  if r.id is null or not r.hit then raise exception 'No hay boleto dorado en esta partida'; end if;
  if r.claimed_at is not null then raise exception 'Ya reclamaste este boleto dorado'; end if;
  if r.created_at < now() - interval '45 minutes' then raise exception 'Este boleto dorado ya venció'; end if;
  if r.kind = 'cruza' then
    select * into fr from public.fichas_runs f where f.id = r.run and f.user_id = uid;
    if fr.id is null or fr.step < r.cell or r.cell > fr.crash then raise exception 'Todavía no llegas a la casilla del boleto dorado'; end if;
  else
    select * into gr from public.game_runs x where x.id = r.run and x.user_id = uid;
    -- Trivia: la pregunta bonus se reclama al contestarla (partida abierta o validada, nunca rechazada); los demás, al terminar validados
    if gr.id is null or not (gr.status = 'ok' or (r.kind = 'trivia' and gr.status = 'open')) then raise exception 'La partida no fue validada'; end if;
    if r.at_s is not null and extract(epoch from gr.ended_at - gr.started_at) < r.at_s then raise exception 'La partida no fue validada'; end if;
    if r.kind = 'trivia' then
      select x.ans into good from public.trivia_q x where x.id = r.q_id;
      if ans is null or good is null or ans <> good then
        -- una sola oportunidad: la respuesta equivocada quema el boleto dorado de esta partida
        update public.golden_rolls set hit = false where id = r.id;
        return jsonb_build_object('ok', false, 'error', 'Respuesta incorrecta');
      end if;
    end if;
  end if;
  if not public.gold_ok(uid) then
    if not public.bol_open() then raise exception 'El Giveaway ya cerró'; end if;
    raise exception 'Ya llegaste al máximo de boletos dorados por hoy o en total';
  end if;
  s := public.bol_give(uid, 'dorado', 'Boleto dorado: ' || r.kind);
  if s is null then raise exception 'El Giveaway ya cerró'; end if;
  update public.golden_rolls set claimed_at = now(), num = s where id = r.id;
  return public.gold_info(uid) || jsonb_build_object('ok', true, 'num', s, 'kind', r.kind);
end $function$;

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
    else
      select * into gr from public.game_runs x where x.id = golden_roll.run and x.user_id = uid and x.game = g;
      if gr.id is null or gr.status <> 'open' or gr.started_at < now() - interval '3 minutes' then raise exception 'Partida no válida'; end if;
    end if;
    hit := public.gold_ok(uid) and public.bol_rand() < 1.0 / greatest(1, coalesce((public.gold_cfg()->>'game_n')::int, 120));
    if hit then
      if g in ('vuelo','atrapa','ruta') then at := 4 + floor(public.bol_rand() * 12); end if;           -- aparece entre los 4 y 15 s
      if g = 'cruza' then cl := 1 + floor(public.bol_rand() * least(5, greatest(1, fr.n)))::int; end if;  -- casilla 1..5, al azar e independiente del peligro
      if g = 'trivia' then select x.id into qid from public.trivia_q x where x.active order by public.bol_rand() limit 1; end if;
    end if;
    insert into public.golden_rolls (user_id, kind, run, hit, at_s, cell, q_id) values (uid, g, golden_roll.run, hit, at, cl, qid) returning * into r;
    if public.bol_rand() < 0.02 then delete from public.golden_rolls where not hit and created_at < now() - interval '2 days'; end if;
  end if;
  if not r.hit or r.claimed_at is not null then return jsonb_build_object('hit', false); end if;
  if r.q_id is not null then select * into q from public.trivia_q where id = r.q_id; end if;
  return jsonb_build_object('hit', true, 'at', r.at_s, 'cell', r.cell,
    'q', case when q.id is not null then jsonb_build_object('q', q.q, 'q_en', q.q_en, 'opts', to_jsonb(q.opts), 'opts_en', to_jsonb(q.opts_en)) end);
end $function$;

