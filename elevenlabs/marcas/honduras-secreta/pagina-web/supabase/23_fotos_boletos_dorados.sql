-- 23 · Dos formas nuevas de ganar boletos para el sorteo del viaje a Roatán. Se puede correr más de una vez
--      (después de 17_referidos_boletos.sql, 18_tokens_cacao.sql y 21_invitar.sql).
--
-- 1) 📸 HONDURAS EN FOTOS. La persona sube una foto de comida hondureña o de un lugar de Honduras (bucket PRIVADO "fotos").
--    La admin la revisa en admin.html → "📸 Fotos de usuarios". Cada foto aprobada = 1 sello 📸 + un poco de cacao.
--    Cada 5 sellos = 1 boleto que entra DIRECTO al Giveaway. Por defecto: máximo 4 boletos por fotos y 3 fotos por día.
--    Nadie ve las fotos de otros; ninguna foto es pública. La casilla "permiso para mostrar" solo se guarda (no hay galería).
-- 2) 🎟️ BOLETO DORADO. En Vuelo, Atrapa, Memoria, Trivia (también en Modo Reto) y ¡Cruzá! el SERVIDOR decide al empezar la
--    partida si aparece un boleto dorado (golden_roll, una sola tirada por partida) y lo valida al reclamarlo (golden_claim):
--    la partida tiene que estar validada por el servidor (Vuelo, Atrapa, Memoria), la respuesta de la pregunta bonus dorada
--    tiene que ser correcta (Trivia, revisada en el servidor) o se tiene que haber pasado la casilla del boleto (¡Cruzá!). En la caja
--    misteriosa es una rareza aparte (pet_box). Por defecto: 1 de cada 120 partidas, 1 de cada 150 cajas, máximo 1 al día
--    y 5 en total por persona. Entra DIRECTO al Giveaway.
-- Los boletos de fotos y dorados van aparte del máximo de 20 (nivel, misiones, juegos y cacao), igual que los 6 de referidos:
-- máximo total por persona 20 + 6 + 4 + 5 = 35. Solo hasta el cierre del Giveaway (setting giveaway_end).
-- Todos los valores se cambian en admin.html → "📸 Fotos de usuarios" (bol_admin_save).

-- ===== Ajustes =====
insert into public.settings (key, value) values ('fotos_cfg', '{"on":true,"per":5,"max":4,"day":3,"cacao":20}') on conflict (key) do nothing;
insert into public.settings (key, value) values ('dorado_cfg', '{"on":true,"game_n":120,"box_n":150,"day":1,"max":5}') on conflict (key) do nothing;

do $$ begin
  alter table public.ticket_nums drop constraint if exists ticket_nums_src_check;
  alter table public.ticket_nums add constraint ticket_nums_src_check check (src in ('nivel','misiones','juegos','cacao','referidos','fotos','dorado','otro'));
  alter table public.cacao_log drop constraint if exists cacao_log_kind_check;
  alter table public.cacao_log add constraint cacao_log_kind_check check (kind in ('daily','streak','episode','mission','pet_level','record','game_level','medal','weekly','reto','cruza','redeem','refund','admin','cambio','cupon','foto'));
end $$;
alter table public.prize_entries add column if not exists bonus_tickets int not null default 0;   -- boletos de fotos + dorados (directo al Giveaway)
do $$ begin
  alter table public.prize_entries add constraint prize_entries_bonus_ck check (bonus_tickets >= 0 and ref_tickets + bonus_tickets <= tickets);
exception when duplicate_object then null; end $$;

create or replace function public.ticket_src(reason text) returns text language sql immutable set search_path = '' as $$
  select case when reason ilike 'Nivel%' then 'nivel' when reason ilike 'Canje de cacao%' then 'cacao' when reason ilike 'Referidos%' then 'referidos'
    when reason ilike 'Fotos%' then 'fotos' when reason ilike 'Boleto dorado%' then 'dorado'
    when reason ilike 'Misión%' then 'misiones' when reason ilike 'Juego%' or reason ilike 'Ruleta%' or reason ilike 'Ranking%' then 'juegos' else 'otro' end $$;

-- ===== Comunes =====
create or replace function public.fotos_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select '{"on":true,"per":5,"max":4,"day":3,"cacao":20}'::jsonb || coalesce(public.setting_json('fotos_cfg', null), '{}'::jsonb) $$;
create or replace function public.gold_cfg() returns jsonb language sql stable security definer set search_path = '' as $$
  select '{"on":true,"game_n":120,"box_n":150,"day":1,"max":5}'::jsonb || coalesce(public.setting_json('dorado_cfg', null), '{}'::jsonb) $$;
-- número al azar seguro en [0,1)
create or replace function public.bol_rand() returns float language sql volatile security definer set search_path = '' as $$
  select ('x' || encode(extensions.gen_random_bytes(6), 'hex'))::bit(48)::bigint / 281474976710656.0 $$;
create or replace function public.bol_end() returns timestamptz language plpgsql stable security definer set search_path = '' as $$
declare e timestamptz;
begin
  begin e := (select value from public.settings where key = 'giveaway_end')::timestamptz; exception when others then e := null; end;
  return coalesce(e, '2027-01-30T05:59:59Z');
end $$;
create or replace function public.bol_open() returns boolean language sql stable security definer set search_path = '' as $$
  select now() <= public.bol_end() and coalesce((select status in ('proximamente','abierto') from public.prizes where id = coalesce((public.ref_cfg()->>'tk_prize')::int, 1)), false) $$;

-- entrega 1 boleto directo al Giveaway (fotos o dorado). Devuelve el número, o null si el Giveaway ya cerró.
create or replace function public.bol_give(uid uuid, src text, why text) returns text language plpgsql security definer set search_path = '' as $$
declare pid bigint := coalesce((public.ref_cfg()->>'tk_prize')::int, 1); s text;
begin
  if uid is null or src not in ('fotos','dorado') or not public.bol_open() then return null; end if;
  s := public.ticket_num_new();
  insert into public.ticket_nums (num, user_id, src, reason, prize_id, entered_at) values (s, uid, src, left(why, 80), pid, now());
  insert into public.prize_entries (prize_id, user_id, tickets, bonus_tickets) values (pid, uid, 1, 1)
    on conflict (prize_id, user_id) do update set tickets = public.prize_entries.tickets + 1, bonus_tickets = public.prize_entries.bonus_tickets + 1, updated_at = now();
  insert into public.ticket_log (user_id, amount, reason) values (uid, 1, left(why || ' (directo al Giveaway)', 80));
  return s;
end $$;

-- ===== 1) Honduras en fotos =====
create table if not exists public.photo_subs (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  path text not null unique,
  cat text not null check (cat in ('comida','lugar')),
  title text check (char_length(title) <= 60),
  city text check (char_length(city) <= 40),
  idea text check (char_length(idea) <= 30),            -- reto sugerido que eligió (baleada, catarata…)
  share_ok boolean not null default false,              -- aceptó que se muestre en una galería futura (no existe todavía)
  status text not null default 'pending' check (status in ('pending','approved','rejected')),
  note text check (char_length(note) <= 200),
  cacao int not null default 0,
  seen boolean not null default true,                   -- false = la persona todavía no vio que la revisaron
  created_at timestamptz not null default now(),
  reviewed_at timestamptz,
  deleted_at timestamptz                                -- la foto se borró del almacenamiento (rechazada)
);
create index if not exists photo_subs_user_idx on public.photo_subs (user_id, created_at desc);
create index if not exists photo_subs_status_idx on public.photo_subs (status, created_at) where deleted_at is null;
alter table public.photo_subs enable row level security;
revoke all on public.photo_subs from anon, authenticated;

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types) values ('fotos', 'fotos', false, 3145728, array['image/jpeg'])
  on conflict (id) do update set public = false, file_size_limit = 3145728, allowed_mime_types = array['image/jpeg'];

-- subir: solo a tu carpeta, con la fecha de hoy y como mucho el doble del máximo diario (las que no se envían también cuentan)
create or replace function public.foto_upload_ok(nm text) returns boolean language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); d text := to_char(public.hn_today(), 'YYYY-MM-DD');
begin
  if uid is null or nm is null then return false; end if;
  if coalesce((public.fotos_cfg()->>'on')::boolean, true) is not true then return false; end if;
  if nm !~ ('^' || uid::text || '/' || d || '_[a-z0-9]{8,20}\.jpg$') then return false; end if;
  return (select count(*) from storage.objects where bucket_id = 'fotos' and name like uid::text || '/' || d || '\_%')
         < 2 * greatest(1, coalesce((public.fotos_cfg()->>'day')::int, 3));
end $$;
revoke all on function public.foto_upload_ok(text) from public, anon;
grant execute on function public.foto_upload_ok(text) to authenticated;

drop policy if exists "foto sube" on storage.objects;
drop policy if exists "foto ve" on storage.objects;
drop policy if exists "foto borra admin" on storage.objects;
create policy "foto sube" on storage.objects for insert to authenticated with check (bucket_id = 'fotos' and public.foto_upload_ok(name));
create policy "foto ve" on storage.objects for select to authenticated using (bucket_id = 'fotos' and ((storage.foldername(name))[1] = (select auth.uid())::text or (select public.is_admin())));
create policy "foto borra admin" on storage.objects for delete to authenticated using (bucket_id = 'fotos' and (select public.is_admin()));

-- boletos por fotos: cada "per" sellos aprobados = 1 boleto, hasta "max". Devuelve los números nuevos.
create or replace function public.foto_award(uid uuid) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c jsonb := public.fotos_cfg(); per int := greatest(1, coalesce((c->>'per')::int, 5)); mx int := greatest(0, coalesce((c->>'max')::int, 4));
  sel int; have int; target int; s text; got jsonb := '[]'::jsonb;
begin
  if uid is null then return got; end if;
  perform pg_advisory_xact_lock(hashtext('bolfoto:' || uid::text));
  select count(*) into sel from public.photo_subs where user_id = uid and status = 'approved';
  select count(*) into have from public.ticket_nums where user_id = uid and src = 'fotos' and void_at is null;
  target := least(mx, sel / per);
  while have < target loop
    s := public.bol_give(uid, 'fotos', 'Fotos: ' || ((have + 1) * per) || ' sellos');
    exit when s is null;
    have := have + 1; got := got || to_jsonb(s);
    insert into public.push_queue (user_id, kind, t_es, b_es, t_en, b_en, url) values (uid, 'foto_ticket',
      '🎟️ ¡Ganaste un boleto para Roatán!', left('Juntaste ' || (have * per) || ' sellos 📸. Tu boleto ' || s || ' ya está en el sorteo.', 160),
      '🎟️ You won a Roatán ticket!', left('You collected ' || (have * per) || ' 📸 stamps. Your ticket ' || s || ' is in the draw.', 160), './#fotos');
  end loop;
  return got;
end $$;

create or replace function public.foto_info(uid uuid) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare c jsonb := public.fotos_cfg(); per int := greatest(1, coalesce((c->>'per')::int, 5)); mx int := greatest(0, coalesce((c->>'max')::int, 4)); sel int; tk int; td int;
begin
  select count(*) into sel from public.photo_subs where user_id = uid and status = 'approved';
  select count(*) into tk from public.ticket_nums where user_id = uid and src = 'fotos' and void_at is null;
  select count(*) into td from public.photo_subs where user_id = uid and (created_at at time zone 'America/Tegucigalpa')::date = public.hn_today();
  return jsonb_build_object('on', coalesce((c->>'on')::boolean, true), 'per', per, 'max', mx, 'day', greatest(1, coalesce((c->>'day')::int, 3)), 'cacao', greatest(0, coalesce((c->>'cacao')::int, 20)),
    'sellos', sel, 'n', tk, 'today', td, 'prog', case when tk >= mx then per else least(per, sel - tk * per) end,
    'pending', (select count(*) from public.photo_subs where user_id = uid and status = 'pending'));
end $$;

-- texto libre corto: sin correos, sin teléfonos, sin enlaces
create or replace function public.foto_txt(t text, n int) returns text language sql immutable set search_path = '' as $$
  select case when t is null or trim(t) = '' then null
    when t ~* '(@|https?:|www\.|[0-9][0-9 -]{6,})' then null
    else left(regexp_replace(trim(t), '\s+', ' ', 'g'), n) end $$;

create or replace function public.photo_submit(path text, cat text, title text default null, city text default null, idea text default null, share boolean default false)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c jsonb := public.fotos_cfg(); td int; dmax int := greatest(1, coalesce((c->>'day')::int, 3));
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if coalesce((c->>'on')::boolean, true) is not true then raise exception 'Las fotos están cerradas por ahora'; end if;
  if cat not in ('comida','lugar') then raise exception 'Elige comida o lugar'; end if;
  perform pg_advisory_xact_lock(hashtext('bolfoto:' || uid::text));
  if path is null or path !~ ('^' || uid::text || '/[0-9]{4}-[0-9]{2}-[0-9]{2}_[a-z0-9]{8,20}\.jpg$') then raise exception 'Foto no válida'; end if;
  if substring(path from char_length(uid::text) + 2 for 10) not in (to_char(public.hn_today(), 'YYYY-MM-DD'), to_char(public.hn_today() - 1, 'YYYY-MM-DD')) then raise exception 'Foto no válida'; end if;
  if not exists (select 1 from storage.objects o where o.bucket_id = 'fotos' and o.name = photo_submit.path) then raise exception 'Primero sube la foto'; end if;
  if exists (select 1 from public.photo_subs s where s.path = photo_submit.path) then raise exception 'Ya enviaste esta foto'; end if;
  select count(*) into td from public.photo_subs where user_id = uid and (created_at at time zone 'America/Tegucigalpa')::date = public.hn_today();
  if td >= dmax then raise exception 'Máximo % fotos por día', dmax; end if;
  insert into public.photo_subs (user_id, path, cat, title, city, idea, share_ok)
    values (uid, photo_submit.path, photo_submit.cat, public.foto_txt(photo_submit.title, 60), public.foto_txt(photo_submit.city, 40), public.foto_txt(photo_submit.idea, 30), coalesce(share, false));
  return public.photo_state();
end $$;

-- Mis fotos (solo las mías) + sellos + avisos nuevos (aprobada / rechazada), que se marcan como vistos
create or replace function public.photo_state() returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); news jsonb; got jsonb;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  got := public.foto_award(uid);   -- por si la admin subió el máximo
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'status', status, 'note', note, 'cacao', cacao, 'title', title, 'cat', cat) order by reviewed_at), '[]'::jsonb) into news
    from public.photo_subs where user_id = uid and not seen;
  update public.photo_subs set seen = true where user_id = uid and not seen;
  return jsonb_build_object('info', public.foto_info(uid), 'news', news, 'new_tickets', got, 'open', public.bol_open(), 'ends', public.bol_end(),
    'list', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'path', case when deleted_at is null then path end, 'cat', cat, 'title', title, 'city', city, 'idea', idea,
        'status', status, 'note', note, 'at', created_at) order by created_at desc) from (select * from public.photo_subs where user_id = uid order by created_at desc limit 60) x), '[]'::jsonb));
end $$;

-- decisión (núcleo, sin comprobar admin: solo lo llaman admin_photo_decide y el servidor)
create or replace function public.photo_decide_core(pid bigint, ok boolean, why text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p public.photo_subs; ca int := 0; got jsonb := '[]'::jsonb; inf jsonb;
begin
  select * into p from public.photo_subs where id = pid for update;
  if p.id is null then raise exception 'No encontrada'; end if;
  if p.status <> 'pending' then raise exception 'Ya fue revisada'; end if;
  if ok then
    ca := greatest(0, least(1000, coalesce((public.fotos_cfg()->>'cacao')::int, 20)));
    update public.photo_subs set status = 'approved', reviewed_at = now(), cacao = ca, note = null, seen = false where id = pid;
    if ca > 0 then insert into public.cacao_log (user_id, amount, kind, ref) values (p.user_id, ca, 'foto', 'foto ' || pid); end if;
    got := public.foto_award(p.user_id);
    inf := public.foto_info(p.user_id);
    if jsonb_array_length(got) = 0 then
      insert into public.push_queue (user_id, kind, t_es, b_es, t_en, b_en, url) values (p.user_id, 'foto_ok',
        '📸 ¡Tu foto fue aprobada! +1 sello', left(case when (inf->>'n')::int >= (inf->>'max')::int then 'Gracias por mostrar Honduras. +' || ca || ' cacao.'
          else 'Vas ' || (inf->>'prog') || '/' || (inf->>'per') || ' para tu próximo boleto para Roatán. +' || ca || ' cacao.' end, 160),
        '📸 Your photo was approved! +1 stamp', left(case when (inf->>'n')::int >= (inf->>'max')::int then 'Thanks for showing Honduras. +' || ca || ' cacao.'
          else 'You are at ' || (inf->>'prog') || '/' || (inf->>'per') || ' for your next Roatán ticket. +' || ca || ' cacao.' end, 160), './#fotos');
    end if;
  else
    update public.photo_subs set status = 'rejected', reviewed_at = now(), note = left(nullif(trim(why), ''), 200), seen = false where id = pid;
  end if;
  begin perform public.push_flush(); exception when others then null; end;
  return jsonb_build_object('ok', true, 'status', case when ok then 'approved' else 'rejected' end, 'cacao', ca, 'tickets', got, 'info', public.foto_info(p.user_id));
end $$;

create or replace function public.admin_photo_decide(pid bigint, ok boolean, why text default null) returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if not ok and coalesce(trim(why), '') = '' then raise exception 'Escribe el motivo del rechazo'; end if;
  return public.photo_decide_core(pid, ok, why);
end $$;

-- borrar una foto rechazada: marca la fila y devuelve la ruta para que el panel la quite del almacenamiento
create or replace function public.admin_photo_delete(pid bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare p public.photo_subs;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  select * into p from public.photo_subs where id = pid for update;
  if p.id is null then raise exception 'No encontrada'; end if;
  if p.status <> 'rejected' then raise exception 'Solo se borran fotos rechazadas'; end if;
  update public.photo_subs set deleted_at = now() where id = pid;
  return jsonb_build_object('path', p.path);
end $$;

create or replace function public.admin_photos(st text default 'pending') returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return coalesce((select jsonb_agg(x order by x.at) from (
    select s.id, s.path, s.cat, s.title, s.city, s.idea, s.share_ok, s.status, s.note, s.cacao, s.created_at at, s.reviewed_at, s.deleted_at is not null deleted,
      s.user_id uid, p.name, u.email::text email, public.game_nick_of(s.user_id) nick, coalesce((select level from public.pet_xp where user_id = s.user_id), 1) lvl,
      (select count(*) from public.photo_subs z where z.user_id = s.user_id and z.status = 'approved') sellos,
      (select count(*) from public.photo_subs z where z.user_id = s.user_id and z.status = 'rejected') rech,
      (select count(*) from public.ticket_nums z where z.user_id = s.user_id and z.src = 'fotos' and z.void_at is null) tk
    from public.photo_subs s join public.profiles p on p.id = s.user_id join auth.users u on u.id = s.user_id
    where s.status = coalesce(nullif(st, ''), 'pending') and (st <> 'rejected' or s.deleted_at is null)
    order by s.created_at limit 200) x), '[]'::jsonb);
end $$;

-- ===== 2) Boleto dorado =====
create table if not exists public.golden_rolls (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  kind text not null check (kind in ('vuelo','atrapa','memoria','trivia','cruza','caja')),
  run uuid unique,                 -- partida (game_runs.id o fichas_runs.id en ¡Cruzá!); una sola tirada por partida
  hit boolean not null,            -- el servidor decidió que aparece
  at_s numeric,                    -- segundos de partida en que aparece (Vuelo, Atrapa)
  cell int,                        -- casilla de ¡Cruzá! (no depende de dónde está el peligro)
  q_id int,                        -- pregunta bonus dorada de Trivia
  created_at timestamptz not null default now(),
  claimed_at timestamptz,
  num text
);
create index if not exists golden_rolls_user_idx on public.golden_rolls (user_id, claimed_at) where claimed_at is not null;
create index if not exists golden_rolls_miss_idx on public.golden_rolls (created_at) where not hit;
alter table public.golden_rolls enable row level security;
revoke all on public.golden_rolls from anon, authenticated;

create or replace function public.gold_info(uid uuid) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare c jsonb := public.gold_cfg(); mx int := greatest(0, coalesce((c->>'max')::int, 5)); dy int := greatest(0, coalesce((c->>'day')::int, 1)); n int; td int;
begin
  select count(*) into n from public.golden_rolls where user_id = uid and claimed_at is not null;
  select count(*) into td from public.golden_rolls where user_id = uid and claimed_at is not null and (claimed_at at time zone 'America/Tegucigalpa')::date = public.hn_today();
  return jsonb_build_object('on', coalesce((c->>'on')::boolean, true), 'n', n, 'max', mx, 'today', td, 'day', dy);
end $$;
create or replace function public.gold_ok(uid uuid) returns boolean language plpgsql stable security definer set search_path = '' as $$
declare i jsonb;
begin
  if uid is null or not public.bol_open() then return false; end if;
  i := public.gold_info(uid);
  return (i->>'on')::boolean and (i->>'n')::int < (i->>'max')::int and (i->>'today')::int < (i->>'day')::int;
end $$;

-- al empezar una partida: ¿aparece un boleto dorado? Una sola tirada por partida (repetir devuelve lo mismo).
create or replace function public.golden_roll(run uuid, g text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); gr public.game_runs; fr public.fichas_runs; r public.golden_rolls; hit boolean; at numeric; cl int; qid int; q public.trivia_q;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  if g not in ('vuelo','atrapa','memoria','trivia','cruza') then raise exception 'Juego no válido'; end if;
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
      if g in ('vuelo','atrapa') then at := 4 + floor(public.bol_rand() * 12); end if;           -- aparece entre los 4 y 15 s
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
end $$;

-- reclamar: la partida debe estar validada por el servidor (o, en ¡Cruzá!, haber pasado la casilla del boleto)
create or replace function public.golden_claim(run uuid, ans int default null) returns jsonb language plpgsql security definer set search_path = '' as $$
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
end $$;

-- ===== Resumen para la app: todas las formas de ganar boletos =====
create or replace function public.bol_state() returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); pid bigint := coalesce((public.ref_cfg()->>'tk_prize')::int, 1); rc jsonb := public.ref_cfg(); base int; refn int; news jsonb := '[]'::jsonb;
begin
  if uid is null then
    return jsonb_build_object('guest', true, 'open', public.bol_open(), 'ends', public.bol_end(), 'fotos', public.fotos_cfg(), 'gold', public.gold_cfg() - 'game_n' - 'box_n');
  end if;
  perform public.foto_award(uid);
  base := coalesce((select tickets from public.pet_xp where user_id = uid), 0)
        + coalesce((select tickets - ref_tickets - bonus_tickets from public.prize_entries where user_id = uid and prize_id = pid), 0);
  refn := (select count(*) from public.ref_tickets where user_id = uid);
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'status', status, 'note', note, 'cacao', cacao, 'title', title, 'cat', cat) order by reviewed_at), '[]'::jsonb) into news
    from public.photo_subs where user_id = uid and not seen;
  update public.photo_subs set seen = true where user_id = uid and not seen;
  return jsonb_build_object('open', public.bol_open(), 'ends', public.bol_end(),
    'base', jsonb_build_object('n', base, 'max', 20),
    'ref', jsonb_build_object('n', refn, 'max', least(6, coalesce((rc->>'tk_max')::int, 6)), 'per', greatest(1, coalesce((rc->>'tk_per')::int, 10)),
       'valid', public.ref_valid_count(uid)),
    'fotos', public.foto_info(uid), 'gold', public.gold_info(uid), 'news', news,
    'in_giveaway', (select count(*) from public.ticket_nums where user_id = uid and prize_id = pid and void_at is null));
end $$;

-- ===== Panel =====
create or replace function public.bol_admin() returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return jsonb_build_object('fotos', public.fotos_cfg(), 'gold', public.gold_cfg(),
    'photos', (select jsonb_build_object('pending', count(*) filter (where status = 'pending'), 'approved', count(*) filter (where status = 'approved'),
        'rejected', count(*) filter (where status = 'rejected' and deleted_at is null), 'people', count(distinct user_id)) from public.photo_subs),
    'tickets', (select jsonb_build_object('fotos', count(*) filter (where src = 'fotos'), 'dorado', count(*) filter (where src = 'dorado')) from public.ticket_nums where void_at is null),
    'gold_today', (select count(*) from public.golden_rolls where claimed_at is not null and (claimed_at at time zone 'America/Tegucigalpa')::date = public.hn_today()),
    'gold_by', (select coalesce(jsonb_object_agg(kind, c), '{}'::jsonb) from (select kind, count(*) c from public.golden_rolls where claimed_at is not null group by kind) z));
end $$;

create or replace function public.bol_admin_save(fotos jsonb, gold jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare a int; b int; c int; d int; e int; f int; g int; h int;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  begin
    a := (fotos->>'per')::int; b := (fotos->>'max')::int; c := (fotos->>'day')::int; d := (fotos->>'cacao')::int;
    e := (gold->>'game_n')::int; f := (gold->>'box_n')::int; g := (gold->>'day')::int; h := (gold->>'max')::int;
  exception when others then raise exception 'Escribe números enteros'; end;
  if a is null or a not between 1 and 50 then raise exception 'Sellos por boleto: de 1 a 50'; end if;
  if b is null or b not between 0 and 20 then raise exception 'Máximo de boletos por fotos: de 0 a 20'; end if;
  if c is null or c not between 1 and 20 then raise exception 'Fotos por día: de 1 a 20'; end if;
  if d is null or d not between 0 and 500 then raise exception 'Cacao por foto: de 0 a 500'; end if;
  if e is null or e not between 1 and 100000 then raise exception 'Partidas por boleto dorado: de 1 a 100000'; end if;
  if f is null or f not between 1 and 100000 then raise exception 'Cajas por boleto dorado: de 1 a 100000'; end if;
  if g is null or g not between 0 and 10 then raise exception 'Boletos dorados por día: de 0 a 10'; end if;
  if h is null or h not between 0 and 20 then raise exception 'Máximo de boletos dorados: de 0 a 20'; end if;
  insert into public.settings (key, value) values ('fotos_cfg', jsonb_build_object('on', coalesce((fotos->>'on')::boolean, true), 'per', a, 'max', b, 'day', c, 'cacao', d)::text)
    on conflict (key) do update set value = excluded.value;
  insert into public.settings (key, value) values ('dorado_cfg', jsonb_build_object('on', coalesce((gold->>'on')::boolean, true), 'game_n', e, 'box_n', f, 'day', g, 'max', h)::text)
    on conflict (key) do update set value = excluded.value;
  return public.bol_admin();
end $$;

-- ===== Mis boletos: también los de fotos y dorados =====
create or replace function public.ticket_nums_mine() returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); pid bigint := coalesce((public.ref_cfg()->>'tk_prize')::int, 1);
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  return jsonb_build_object('giveaway', pid,
    'list', coalesce((select jsonb_agg(jsonb_build_object('num', n.num, 'src', n.src, 'reason', n.reason, 'prize', n.prize_id, 'at', n.created_at,
        'title', p.title, 'title_en', p.title_en) order by n.prize_id nulls first, n.created_at desc)
      from public.ticket_nums n left join public.prizes p on p.id = n.prize_id where n.user_id = uid and n.void_at is null), '[]'::jsonb),
    'ref', coalesce((select ref_tickets from public.prize_entries where prize_id = pid and user_id = uid), 0),
    'bonus', coalesce((select bonus_tickets from public.prize_entries where prize_id = pid and user_id = uid), 0),
    'in_giveaway', coalesce((select count(*) from public.ticket_nums where user_id = uid and prize_id = pid and void_at is null), 0));
end $$;

-- cacao_redeem: el máximo de 20 no cuenta los boletos de fotos ni los dorados (van aparte, como los de referidos)
CREATE OR REPLACE FUNCTION public.cacao_redeem(rid text, adult text, phone text, addr text, accept boolean)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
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
        + coalesce((select tickets - ref_tickets - bonus_tickets from public.prize_entries where user_id = uid and prize_id = coalesce((public.ref_cfg()->>'tk_prize')::int, 1)), 0);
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
end $function$

;

-- prize_enter: igual
CREATE OR REPLACE FUNCTION public.prize_enter(pid bigint, n integer DEFAULT 1)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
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
  mine := coalesce((select tickets - ref_tickets - bonus_tickets from public.prize_entries where prize_id = pid and user_id = uid), 0);
  if mine + n > p.max_tickets then raise exception 'Máximo % boletos por persona en este premio', p.max_tickets; end if;
  update public.pet_xp set tickets = tickets - n where user_id = uid;
  insert into public.ticket_log (user_id, amount, reason) values (uid, -n, 'Premio ' || pid);
  insert into public.prize_entries (prize_id, user_id, tickets) values (pid, uid, n)
    on conflict (prize_id, user_id) do update set tickets = public.prize_entries.tickets + n, updated_at = now();
  return public.lvl_state();
end $function$

;

-- ticket_nums_apply: los de fotos y dorados se numeran al entregarlos
CREATE OR REPLACE FUNCTION public.ticket_nums_apply(uid uuid, amt integer, why text, lid bigint)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare k int; pid bigint;
begin
  if uid is null or coalesce(amt, 0) = 0 then return; end if;
  if amt > 0 then
    if why ilike 'Referidos%' or why ilike 'Fotos%' or why ilike 'Boleto dorado%' then return; end if;   -- estos los numera quien los entrega (entran directo al Giveaway)   -- los de referidos los numera ref_tk_award (entran directo al Giveaway)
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
end $function$

;

-- pet_box: la caja misteriosa puede dar un Boleto dorado
CREATE OR REPLACE FUNCTION public.pet_box(free boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare uid uuid := auth.uid(); p public.pets; d date := public.hn_today(); cap int := public.setting_int('box_daily_max', 3);
  cost int := public.setting_int('box_cost', 40); odds jsonb := public.setting_json('box_odds', '{"comun":70,"raro":22,"epico":7,"legendario":1}');
  dup jsonb := public.setting_json('box_dup', '{"comun":3,"raro":8,"epico":20,"legendario":60}');
  used int; gnum text; r float; acc float := 0; tot float; rar text := 'comun'; k text; it public.pet_items; coins int := 0; streak int; isdup boolean := false;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  p := public.pet_row(uid);
  used := case when p.box_day = d then p.boxes_today else 0 end;
  if used >= cap then raise exception 'Ya abriste todas las cajas de hoy'; end if;
  streak := case when p.streak_day >= d - 1 then p.streak else 0 end;
  if free then
    if streak < public.setting_int('box_free_streak', 3) or coalesce(p.free_box_day, d - 1) >= d then raise exception 'La caja gratis no está lista'; end if;
    cost := 0;
  elsif public.points_of(uid) < cost then raise exception 'No tienes puntos suficientes';
  end if;
  -- 🎟️ Boleto dorado (23_fotos_boletos_dorados.sql): rareza aparte, muy poco común. Lo decide el servidor.
  if public.gold_ok(uid) and public.bol_rand() < 1.0 / greatest(1, coalesce((public.gold_cfg()->>'box_n')::int, 150)) then
    gnum := public.bol_give(uid, 'dorado', 'Boleto dorado: caja misteriosa');
    if gnum is not null then
      insert into public.golden_rolls (user_id, kind, hit, claimed_at, num) values (uid, 'caja', true, now(), gnum);
      insert into public.pet_spend (user_id, item_id, kind, cost, prize, rarity) values (uid, null, 'box', cost, 'boleto_dorado', 'dorado');
      update public.pets set box_day = d, boxes_today = used + 1, free_box_day = case when free then d else free_box_day end where user_id = uid;
      return public.pet_json(uid) || jsonb_build_object('prize', jsonb_build_object('id', 'boleto_dorado', 'kind', 'golden', 'name', 'Boleto dorado', 'name_en', 'Golden ticket', 'img', null, 'rarity', 'dorado'),
        'dup', false, 'coins', 0, 'paid', cost, 'golden', public.gold_info(uid) || jsonb_build_object('num', gnum, 'kind', 'caja'));
    end if;
  end if;
  -- elegir rareza según probabilidades
  select sum(greatest(0, (value)::text::float)) into tot from jsonb_each(odds);
  r := random() * coalesce(nullif(tot, 0), 100);
  foreach k in array array['comun','raro','epico','legendario'] loop
    acc := acc + greatest(0, coalesce((odds->>k)::float, 0));
    if r < acc then rar := k; exit; end if;
  end loop;
  select * into it from public.pet_items where active and in_box and rarity = rar order by random() limit 1;
  if it.id is null then select * into it from public.pet_items where active and in_box order by random() limit 1; end if;
  if it.id is null then raise exception 'La caja está vacía'; end if;
  rar := it.rarity;
  if it.kind <> 'food' and exists (select 1 from public.pet_inv where user_id = uid and item_id = it.id and qty > 0) then
    isdup := true; coins := least(500, greatest(1, coalesce((dup->>rar)::int, 3)));
    insert into public.points_log (user_id, amount, kind, note) values (uid, coins, 'box', 'repetido ' || it.id);
  else
    insert into public.pet_inv (user_id, item_id, qty) values (uid, it.id, 1)
      on conflict (user_id, item_id) do update set qty = least(999, public.pet_inv.qty + 1);
  end if;
  insert into public.pet_spend (user_id, item_id, kind, cost, prize, rarity) values (uid, it.id, 'box', cost, it.id, rar);
  update public.pets set box_day = d, boxes_today = used + 1, free_box_day = case when free then d else free_box_day end where user_id = uid;
  return public.pet_json(uid) || jsonb_build_object('prize', jsonb_build_object('id', it.id, 'kind', it.kind, 'name', it.name, 'name_en', it.name_en, 'img', it.img, 'rarity', rar), 'dup', isdup, 'coins', coins, 'paid', cost);
end $function$

;

-- ===== Permisos =====
revoke all on function public.fotos_cfg(), public.gold_cfg(), public.bol_rand(), public.bol_end(), public.bol_open(), public.bol_give(uuid, text, text),
  public.foto_award(uuid), public.foto_info(uuid), public.foto_txt(text, int), public.photo_decide_core(bigint, boolean, text),
  public.gold_info(uuid), public.gold_ok(uuid) from public, anon, authenticated;
revoke all on function public.photo_submit(text, text, text, text, text, boolean), public.photo_state(), public.admin_photo_decide(bigint, boolean, text),
  public.admin_photo_delete(bigint), public.admin_photos(text), public.golden_roll(uuid, text), public.golden_claim(uuid, int),
  public.bol_state(), public.bol_admin(), public.bol_admin_save(jsonb, jsonb), public.ticket_nums_mine() from public, anon;
grant execute on function public.photo_submit(text, text, text, text, text, boolean), public.photo_state(), public.admin_photo_decide(bigint, boolean, text),
  public.admin_photo_delete(bigint), public.admin_photos(text), public.golden_roll(uuid, text), public.golden_claim(uuid, int),
  public.bol_admin(), public.bol_admin_save(jsonb, jsonb), public.ticket_nums_mine(), public.bol_state() to authenticated;
grant execute on function public.bol_state() to anon;
