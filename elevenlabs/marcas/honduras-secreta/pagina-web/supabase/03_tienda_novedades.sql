-- Honduras Secreta · tienda, novedades (campanita) y ajustes. Se puede correr más de una vez.

create table if not exists public.products (
  id bigint generated always as identity primary key,
  name text not null check (char_length(name) <= 80),
  descr text check (char_length(descr) <= 300),
  price numeric(10,2) check (price >= 0),
  img text check (char_length(img) <= 400),
  status text not null default 'venta' check (status in ('venta','pronto','agotado')),
  sort int not null default 100,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.news (
  id bigint generated always as identity primary key,
  kind text not null default 'aviso' check (kind in ('video','aliado','producto','aviso')),
  title text not null check (char_length(title) <= 90),
  body text check (char_length(body) <= 300),
  url text check (char_length(url) <= 300),
  img text check (char_length(img) <= 400),
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.settings (
  key text primary key check (key in ('whatsapp','instagram','tiktok','facebook','youtube','email')),
  value text check (char_length(value) <= 200)
);

alter table public.products enable row level security;
alter table public.news enable row level security;
alter table public.settings enable row level security;
drop policy if exists "productos visibles" on public.products;
create policy "productos visibles" on public.products for select using (active);
drop policy if exists "novedades visibles" on public.news;
create policy "novedades visibles" on public.news for select using (active);
drop policy if exists "ajustes visibles" on public.settings;
create policy "ajustes visibles" on public.settings for select using (true);
revoke insert, update, delete on public.products, public.news, public.settings from anon, authenticated;

create or replace function public.admin_products()
returns setof public.products language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select * from public.products order by sort, id; end $$;

create or replace function public.admin_news()
returns setof public.news language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return query select * from public.news order by created_at desc limit 200; end $$;

create or replace function public.admin_save_product(p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare pid bigint := nullif(p->>'id', '')::bigint;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'name'), '') = '' then raise exception 'Falta el nombre'; end if;
  if pid is null then
    insert into public.products (name, descr, price, img, status, sort, active)
    values (trim(p->>'name'), nullif(p->>'descr', ''), nullif(p->>'price', '')::numeric, nullif(p->>'img', ''),
      coalesce(nullif(p->>'status', ''), 'venta'), coalesce(nullif(p->>'sort', '')::int, 100), coalesce((p->>'active')::boolean, true))
    returning id into pid;
  else
    update public.products set name = trim(p->>'name'), descr = nullif(p->>'descr', ''), price = nullif(p->>'price', '')::numeric,
      img = nullif(p->>'img', ''), status = coalesce(nullif(p->>'status', ''), 'venta'), sort = coalesce(nullif(p->>'sort', '')::int, 100),
      active = coalesce((p->>'active')::boolean, true) where id = pid;
  end if;
  return pid;
end $$;

create or replace function public.admin_save_news(p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare nid bigint := nullif(p->>'id', '')::bigint;
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'title'), '') = '' then raise exception 'Falta el título'; end if;
  if nid is null then
    insert into public.news (kind, title, body, url, img, active)
    values (coalesce(nullif(p->>'kind', ''), 'aviso'), trim(p->>'title'), nullif(p->>'body', ''), nullif(p->>'url', ''), nullif(p->>'img', ''), coalesce((p->>'active')::boolean, true))
    returning id into nid;
  else
    update public.news set kind = coalesce(nullif(p->>'kind', ''), 'aviso'), title = trim(p->>'title'), body = nullif(p->>'body', ''),
      url = nullif(p->>'url', ''), img = nullif(p->>'img', ''), active = coalesce((p->>'active')::boolean, true) where id = nid;
  end if;
  return nid;
end $$;

create or replace function public.admin_set_setting(k text, v text)
returns void language plpgsql security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Solo administradores'; end if;
  insert into public.settings (key, value) values (k, nullif(trim(v), '')) on conflict (key) do update set value = excluded.value; end $$;

create or replace function public.admin_delete2(kind text, key bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if kind = 'product' then delete from public.products where id = key;
  elsif kind = 'news' then delete from public.news where id = key;
  else raise exception 'Tipo no válido'; end if;
end $$;

do $$ declare f text; begin
  foreach f in array array['admin_products()','admin_news()','admin_save_product(jsonb)','admin_save_news(jsonb)','admin_set_setting(text,text)','admin_delete2(text,bigint)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;

-- Productos "próximamente" de arranque (sin precio). Edítalos o bórralos desde el panel.
insert into public.products (name, descr, img, status, sort)
select * from (values
  ('Peluche de Colmillín', 'La guacamaya guía de Honduras Secreta.', 'hero', 'pronto', 1),
  ('Libro para colorear', 'Colorea los lugares y personajes de la serie.', 'p_kevin', 'pronto', 2),
  ('Stickers de los personajes', 'Paquete de stickers de Colmillín y sus amigos.', 'p_dulce', 'pronto', 3),
  ('Camiseta Honduras Secreta', 'Camiseta con el logo de la serie.', 'p_camila', 'pronto', 4)) v(name, descr, img, status, sort)
where not exists (select 1 from public.products);
