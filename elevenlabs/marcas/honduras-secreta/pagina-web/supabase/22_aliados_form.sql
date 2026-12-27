-- Honduras Secreta · formulario público "Súmate como aliado" (aliados.html).
-- Solicitudes completas de negocios, fotos originales en un bucket PRIVADO y herramientas del panel.
-- Promo: 2 meses gratis para negocios que se unan hasta el 5 de enero de 2027. Planes: mensual USD 20 o anual USD 200.
-- Se puede correr más de una vez sin dañar nada.

create table if not exists public.ally_applications (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- negocio
  name text not null check (char_length(name) between 2 and 80),
  type text not null check (type in ('Hotel','Tour','Restaurante','Transporte','Tienda','Otro')),
  place_id text references public.places(id) on delete set null,
  place_other text check (char_length(place_other) <= 60),
  descr text not null check (char_length(descr) between 20 and 300),
  -- contacto público
  whatsapp text not null check (whatsapp ~ '^[0-9]{8,15}$'),
  phone text check (char_length(phone) <= 30),
  instagram text check (char_length(instagram) <= 60),
  website text check (char_length(website) <= 200),
  price int check (price between 1 and 3),
  -- extras
  promo text check (char_length(promo) <= 200),
  passport boolean not null default false,
  plan text not null check (plan in ('mensual','anual')),
  promo_free boolean not null default true,
  -- contacto interno (no se publica)
  contact_name text not null check (char_length(contact_name) between 2 and 80),
  contact_email text check (char_length(contact_email) <= 120),
  contact_phone text check (char_length(contact_phone) <= 30),
  accept_terms boolean not null check (accept_terms),
  accept_photos boolean not null check (accept_photos),
  lang text not null default 'es' check (lang in ('es','en')),
  -- fotos: [{path, size, mime, main}]
  photos jsonb not null default '[]',
  -- seguimiento
  status text not null default 'subiendo' check (status in ('subiendo','nuevo','revision','aprobado','publicado','rechazado')),
  admin_notes text check (char_length(admin_notes) <= 2000),
  mail_status text not null default 'pendiente' check (mail_status in ('pendiente','enviado','error')),
  mail_error text check (char_length(mail_error) <= 500),
  mail_sent_at timestamptz,
  published_at timestamptz,
  free_until date,
  operator_id bigint references public.operators(id) on delete set null,
  -- antispam (privado)
  ip text check (char_length(ip) <= 64),
  device text check (char_length(device) <= 64),
  constraint ally_contact_ck check (coalesce(contact_email, '') <> '' or coalesce(contact_phone, '') <> '')
);
create index if not exists ally_apps_created_idx on public.ally_applications (created_at desc);
create index if not exists ally_apps_ip_idx on public.ally_applications (ip, created_at);
create index if not exists ally_apps_dev_idx on public.ally_applications (device, created_at);

-- Nadie del público lee, cambia ni borra la tabla: se escribe solo con ally_apply() y se lee desde el panel.
alter table public.ally_applications enable row level security;
revoke all on public.ally_applications from anon, authenticated;
grant select, insert, update, delete on public.ally_applications to service_role; -- la Edge Function aliado-nuevo

-- ===== Envío público =====
create or replace function public.ally_apply(p jsonb)
returns uuid language plpgsql volatile security definer set search_path = '' as $$
declare
  h json := nullif(current_setting('request.headers', true), '')::json;
  ip_ text := left(split_part(coalesce(h->>'cf-connecting-ip', h->>'x-real-ip', h->>'x-forwarded-for', ''), ',', 1), 64);
  dev text := left(nullif(trim(p->>'device'), ''), 64);
  nm text := trim(coalesce(p->>'name', ''));
  ty text := coalesce(p->>'type', '');
  pl text := nullif(trim(coalesce(p->>'place_id', '')), '');
  plo text := nullif(trim(coalesce(p->>'place_other', '')), '');
  ds text := trim(coalesce(p->>'descr', ''));
  wa text := regexp_replace(coalesce(p->>'whatsapp', ''), '[^0-9]', '', 'g');
  ph text := nullif(trim(coalesce(p->>'phone', '')), '');
  ig text := nullif(ltrim(trim(coalesce(p->>'instagram', '')), '@'), '');
  ws text := nullif(trim(coalesce(p->>'website', '')), '');
  pr int := nullif(p->>'price', '')::int;
  promo text := nullif(trim(coalesce(p->>'promo', '')), '');
  pln text := coalesce(p->>'plan', '');
  cn text := trim(coalesce(p->>'contact_name', ''));
  ce text := nullif(lower(trim(coalesce(p->>'contact_email', ''))), '');
  cp text := nullif(trim(coalesce(p->>'contact_phone', '')), '');
  nid uuid;
begin
  -- campo trampa: los robots lo llenan; se responde como si todo saliera bien, sin guardar nada
  if coalesce(trim(p->>'hp'), '') <> '' then return gen_random_uuid(); end if;
  -- límite de envíos por IP o por dispositivo
  perform pg_advisory_xact_lock(hashtext('ally_apply:' || coalesce(ip_, '') || coalesce(dev, '')));
  if (select count(*) from public.ally_applications where created_at > now() - interval '1 hour'
      and ((ip_ <> '' and ip = ip_) or (dev is not null and device = dev))) >= 3
    or (select count(*) from public.ally_applications where created_at > now() - interval '1 day'
      and ((ip_ <> '' and ip = ip_) or (dev is not null and device = dev))) >= 8 then
    raise exception 'RATE: Demasiadas solicitudes seguidas. Inténtalo más tarde.';
  end if;
  -- validación de todos los campos
  if char_length(nm) not between 2 and 80 then raise exception 'FIELD:name'; end if;
  if ty not in ('Hotel','Tour','Restaurante','Transporte','Tienda','Otro') then raise exception 'FIELD:type'; end if;
  if pl is not null and not exists (select 1 from public.places where id = pl and active) then raise exception 'FIELD:place'; end if;
  if pl is null and (plo is null or char_length(plo) not between 2 and 60) then raise exception 'FIELD:place'; end if;
  if char_length(ds) not between 20 and 300 then raise exception 'FIELD:descr'; end if;
  if char_length(wa) not between 8 and 15 then raise exception 'FIELD:whatsapp'; end if;
  if char_length(wa) = 8 then wa := '504' || wa; end if;
  if ph is not null and (char_length(ph) > 30 or ph !~ '^[0-9+() .-]{6,30}$') then raise exception 'FIELD:phone'; end if;
  if ig is not null and ig !~ '^[A-Za-z0-9._]{1,60}$' then raise exception 'FIELD:instagram'; end if;
  if ws is not null and (char_length(ws) > 200 or ws !~* '^(https?://)?[a-z0-9.-]+\.[a-z]{2,}(/\S*)?$') then raise exception 'FIELD:website'; end if;
  if pr is not null and pr not between 1 and 3 then raise exception 'FIELD:price'; end if;
  if promo is not null and char_length(promo) > 200 then raise exception 'FIELD:promo'; end if;
  if pln not in ('mensual','anual') then raise exception 'FIELD:plan'; end if;
  if char_length(cn) not between 2 and 80 then raise exception 'FIELD:contact_name'; end if;
  if ce is not null and (char_length(ce) > 120 or ce !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$') then raise exception 'FIELD:contact_email'; end if;
  if cp is not null and (char_length(cp) > 30 or cp !~ '^[0-9+() .-]{8,30}$') then raise exception 'FIELD:contact_phone'; end if;
  if ce is null and cp is null then raise exception 'FIELD:contact_email'; end if;
  if coalesce((p->>'accept_terms')::boolean, false) is not true then raise exception 'FIELD:accept_terms'; end if;
  if coalesce((p->>'accept_photos')::boolean, false) is not true then raise exception 'FIELD:accept_photos'; end if;
  insert into public.ally_applications (name, type, place_id, place_other, descr, whatsapp, phone, instagram, website, price, promo, passport, plan,
    promo_free, contact_name, contact_email, contact_phone, accept_terms, accept_photos, lang, ip, device)
  values (nm, ty, pl, case when pl is null then plo end, ds, wa, ph, ig, ws, pr, promo, coalesce((p->>'passport')::boolean, false), pln,
    now() < timestamptz '2027-01-06 00:00:00-06', cn, ce, cp, true, true, case when p->>'lang' = 'en' then 'en' else 'es' end, nullif(ip_, ''), dev)
  returning id into nid;
  return nid;
end $$;
revoke all on function public.ally_apply(jsonb) from public;
grant execute on function public.ally_apply(jsonb) to anon, authenticated;

-- La carpeta de fotos solo se puede llenar mientras la solicitud está "subiendo" (3 horas como máximo)
create or replace function public.ally_upload_ok(folder text)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.ally_applications
    where id::text = folder and status = 'subiendo' and created_at > now() - interval '3 hours')
$$;
revoke all on function public.ally_upload_ok(text) from public;
grant execute on function public.ally_upload_ok(text) to anon, authenticated;

-- ===== Bucket PRIVADO "aliados": fotos originales, hasta 15 MB, JPG/PNG/HEIC/WebP =====
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('aliados', 'aliados', false, 15728640, array['image/jpeg','image/png','image/heic','image/heif','image/webp'])
on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

-- El público SOLO puede subir (nunca leer, listar, cambiar ni borrar): 1 principal + 4 adicionales por solicitud
drop policy if exists "aliado sube foto" on storage.objects;
create policy "aliado sube foto" on storage.objects for insert to anon, authenticated with check (
  bucket_id = 'aliados'
  and name ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/(main|extra[1-4])\.(jpg|jpeg|png|heic|heif|webp)$'
  and public.ally_upload_ok((storage.foldername(name))[1]));
drop policy if exists "admin ve fotos aliados" on storage.objects;
create policy "admin ve fotos aliados" on storage.objects for select to authenticated using (bucket_id = 'aliados' and (select public.is_admin()));
drop policy if exists "admin borra fotos aliados" on storage.objects;
create policy "admin borra fotos aliados" on storage.objects for delete to authenticated using (bucket_id = 'aliados' and (select public.is_admin()));

-- ===== Panel =====
create or replace function public.admin_ally_list()
returns setof public.ally_applications language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select * from public.ally_applications order by created_at desc limit 500;
end $$;

create or replace function public.admin_ally_update(aid uuid, st text, notes text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if st is not null and st not in ('nuevo','revision','aprobado','publicado','rechazado') then raise exception 'Estado no válido'; end if;
  update public.ally_applications set status = coalesce(st, status), admin_notes = left(notes, 2000), updated_at = now() where id = aid;
end $$;

-- Publicada como empresa: guarda el operador y la fecha (desde ahí corren los 2 meses gratis)
create or replace function public.admin_ally_publish(aid uuid, oid bigint)
returns date language plpgsql security definer set search_path = '' as $$
declare fu date;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if not exists (select 1 from public.operators where id = oid) then raise exception 'La empresa no existe'; end if;
  update public.ally_applications set status = 'publicado', operator_id = oid, published_at = coalesce(published_at, now()),
    free_until = case when promo_free then ((coalesce(published_at, now()) at time zone 'America/Tegucigalpa')::date + interval '2 months')::date end,
    updated_at = now()
  where id = aid returning free_until into fu;
  return fu;
end $$;

create or replace function public.admin_ally_delete(aid uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  delete from public.ally_applications where id = aid;
end $$;

do $$ declare f text; begin
  foreach f in array array['admin_ally_list()','admin_ally_update(uuid,text,text)','admin_ally_publish(uuid,bigint)','admin_ally_delete(uuid)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
