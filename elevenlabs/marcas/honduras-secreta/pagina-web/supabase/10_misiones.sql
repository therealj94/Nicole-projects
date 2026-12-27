-- Honduras Secreta · Más misiones para "Mi Colmillín" (redes sociales con captura, fotos, automáticas,
-- pregunta del día, racha, invitar amigos, cofre diario y aviso de las 7 p. m.). Se puede correr más de una vez.
-- Todo lo que da monedas pasa por funciones del servidor con tope. Las de foto o captura solo pagan al aprobarlas.
-- Las monedas de misión (kind 'mission' en points_log) se convierten en XP con el disparador de 09_niveles.sql.

-- ===== Ajustes (editables en el panel) =====
insert into public.settings (key, value) values
  ('ref_coins_friend', '10'),   -- monedas para el amigo que entra con un código (quien invita gana lo que diga la misión "invita")
  ('ref_max_month', '5'),       -- amigos que se pueden invitar por mes
  ('ref_max_total', '20'),      -- amigos que se pueden invitar en total
  ('ref_days', '7'),            -- el código solo se puede usar en los primeros N días de la cuenta nueva
  ('mission_photo_day', '5'),   -- fotos o capturas por día
  ('push_missions_on', 'false') -- aviso de la noche "Te faltan N misiones hoy" (encender después de desplegar push-send con el mensaje 'misiones')
on conflict (key) do nothing;
-- Enlaces de redes (si alguno queda vacío, su misión no se muestra). Solo se llenan si estaban vacíos.
insert into public.settings (key, value) values
  ('instagram', 'https://www.instagram.com/honduras.secreta'),
  ('tiktok', 'https://www.tiktok.com/@honduras.secreta'),
  ('facebook', 'https://www.facebook.com/share/1Jg2KBajSd/'),
  ('youtube', 'https://www.youtube.com/@HondurasSecreta-o6m')
on conflict (key) do update set value = excluded.value where coalesce(trim(public.settings.value), '') = '';

-- ===== Misiones: nuevos tipos y período "una vez" =====
alter table public.missions drop constraint if exists missions_kind_check;
alter table public.missions add constraint missions_kind_check check (kind in
  ('photo','episode','minutes','stamp','care','box','feed','social','streak','profile','install','push','trivia','chest','ref'));
alter table public.missions drop constraint if exists missions_period_check;
alter table public.missions add constraint missions_period_check check (period in ('daily','weekly','once'));
alter table public.missions add column if not exists net text check (net in ('instagram','tiktok','facebook','youtube'));

insert into public.missions (id, kind, period, title, title_en, descr, descr_en, icon, target, points, always, sort, tickets, net) values
 -- Redes sociales (captura de pantalla, la revisa el equipo)
 ('sg_instagram','social','once','Sigue a Honduras Secreta en Instagram','Follow Honduras Secreta on Instagram','Síguenos y sube una captura donde se vea que ya nos sigues.','Follow us and upload a screenshot showing you follow us.','📷',1,15,true,40,0,'instagram'),
 ('sg_tiktok','social','once','Sigue a Honduras Secreta en TikTok','Follow Honduras Secreta on TikTok','Síguenos y sube una captura donde se vea que ya nos sigues.','Follow us and upload a screenshot showing you follow us.','🎵',1,15,true,41,0,'tiktok'),
 ('sg_facebook','social','once','Sigue a Honduras Secreta en Facebook','Follow Honduras Secreta on Facebook','Dale "Seguir" a la página y sube una captura.','Follow the page and upload a screenshot.','👍',1,15,true,42,0,'facebook'),
 ('sg_youtube','social','once','Suscríbete en YouTube','Subscribe on YouTube','Suscríbete al canal y sube una captura.','Subscribe to the channel and upload a screenshot.','▶️',1,15,true,43,0,'youtube'),
 ('sg_campana','social','once','Activa la campanita en YouTube','Turn on the YouTube bell','Toca la campanita 🔔 del canal para enterarte de cada episodio y sube una captura.','Tap the channel bell 🔔 to hear about every episode and upload a screenshot.','🔔',1,10,true,44,0,'youtube'),
 ('sg_comparte','social','weekly','Comparte un episodio en tus historias','Share an episode in your stories','Comparte un episodio o video en tus historias y sube una captura.','Share an episode or video in your stories and upload a screenshot.','📣',1,10,true,30,0,null),
 ('sg_comenta','social','weekly','Comenta un video','Comment on a video','Déjanos un comentario bonito en un video y sube una captura.','Leave us a nice comment on a video and upload a screenshot.','💬',1,6,true,31,0,null),
 -- Fotos (sin personas)
 ('ph_guara','photo','weekly','Foto de una guara','Photo of a macaw','Fotografía una guacamaya en libertad o en un parque, sin tocarla ni molestarla.','Photograph a macaw in the wild or in a park, without touching or bothering it.','🦜',1,15,true,32,0,null),
 ('ph_destino','photo','weekly','Foto en un destino de Honduras','Photo at a Honduran destination','Copán, Roatán, el Lago de Yojoa, Talgua… fotografía el lugar.','Copán, Roatán, Lake Yojoa, Talgua… photograph the place.','🗺️',1,15,true,33,0,null),
 ('ph_plato','photo','weekly','Foto de un plato típico','Photo of a typical dish','Baleada, plato típico, sopa de caracol, tapado… solo la comida.','Baleada, typical platter, conch soup, tapado… just the food.','🍛',1,10,true,34,0,null),
 ('ph_aliado','photo','weekly','Foto del aliado de tu sello','Photo of your stamp partner','Fotografía el negocio aliado donde escaneaste tu sello del Pasaporte Secreto.','Photograph the partner business where you scanned your Secret Passport stamp.','🏪',1,12,true,35,0,null),
 ('ph_dibujo','photo','weekly','Foto de tu dibujo de Colmillín','Photo of your Colmillín drawing','Dibuja a Colmillín como tú quieras y tómale una foto al dibujo.','Draw Colmillín any way you like and take a photo of the drawing.','🖍️',1,12,true,36,0,null),
 -- Automáticas
 ('trivia_day','trivia','daily','Pregunta del día','Question of the day','Responde una pregunta sobre Honduras. Tienes un intento.','Answer a question about Honduras. You get one try.','❓',1,3,true,0,0,null),
 ('cofre','chest','daily','Cofre del día','Daily chest','Completa todas las misiones automáticas de hoy y abre el cofre.','Complete all of today''s automatic missions and open the chest.','🧰',1,8,true,99,0,null),
 ('invita','ref','once','Invita a un amigo','Invite a friend','Comparte tu código. Cuando tu amigo crea su cuenta, los dos ganan.','Share your code. When your friend creates an account, you both win.','🤝',1,20,true,50,0,null),
 ('racha_3','streak','once','Racha de 3 días','3-day streak','Cuida a Colmillín 3 días seguidos.','Take care of Colmillín 3 days in a row.','🔥',3,5,true,51,0,null),
 ('racha_7','streak','once','Racha de 7 días','7-day streak','Cuida a Colmillín 7 días seguidos.','Take care of Colmillín 7 days in a row.','🔥',7,15,true,52,0,null),
 ('racha_14','streak','once','Racha de 14 días','14-day streak','Cuida a Colmillín 14 días seguidos.','Take care of Colmillín 14 days in a row.','🔥',14,30,true,53,1,null),
 ('racha_30','streak','once','Racha de 30 días','30-day streak','Cuida a Colmillín 30 días seguidos.','Take care of Colmillín 30 days in a row.','🏆',30,60,true,54,2,null),
 ('perfil','profile','once','Completa tu perfil','Complete your profile','Ponle nombre, foto (puede ser un avatar) y país a tu cuenta.','Add a name, picture (an avatar is fine) and country to your account.','🪪',1,10,true,55,0,null),
 ('app_inicio','install','once','Instala la app en tu pantalla de inicio','Install the app on your home screen','Agrégala a tu pantalla de inicio y ábrela desde ahí.','Add it to your home screen and open it from there.','📲',1,15,true,56,0,null),
 ('avisos_on','push','once','Activa los avisos de Colmillín','Turn on Colmillín alerts','Así te aviso cuando tenga hambre o haya cajas.','So I can tell you when I''m hungry or there are boxes.','🔔',1,10,true,57,0,null)
on conflict (id) do nothing;
update public.missions set always = true where id = 'ep_w3' and not always; -- "Mira 3 episodios esta semana" siempre visible

create or replace function public.mission_key(per text)
returns text language sql stable set search_path = '' as $$
  select case when per = 'once' then 'once' when per = 'weekly' then to_char(public.hn_today(), 'IYYY-"W"IW') else to_char(public.hn_today(), 'YYYY-MM-DD') end $$;

-- Las de redes solo aparecen si su enlace está configurado
create or replace function public.missions_current()
returns setof public.missions language sql stable security definer set search_path = '' as $$
  select * from (
  (select * from public.missions where active and always)
  union all
  (select * from public.missions where active and not always and period = 'daily'
     order by md5(id || public.mission_key('daily')) limit 3)
  union all
  (select * from public.missions where active and not always and period = 'weekly'
     order by md5(id || public.mission_key('weekly')) limit 2)) x
  where x.net is null or coalesce((select trim(value) from public.settings s where s.key = x.net), '') ~ '^https?://'
$$;
revoke all on function public.missions_current() from anon, authenticated, public;

-- Marcas que no se pueden ver desde el servidor (la app instalada)
create table if not exists public.user_flags (
  user_id uuid not null references public.profiles(id) on delete cascade,
  flag text not null check (flag in ('standalone')),
  at timestamptz not null default now(),
  primary key (user_id, flag)
);
alter table public.user_flags enable row level security;
revoke all on public.user_flags from anon, authenticated;
grant all on public.user_flags to service_role;

-- ===== Invitar amigos (tablas) =====
create table if not exists public.ref_codes (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  code text not null unique check (code ~ '^[A-Z2-9]{6}$'),
  created_at timestamptz not null default now()
);
create table if not exists public.referrals (
  id bigint generated always as identity primary key,
  inviter uuid not null references public.profiles(id) on delete cascade,
  friend uuid not null unique references public.profiles(id) on delete cascade,
  coins_inviter int not null default 0, coins_friend int not null default 0,
  created_at timestamptz not null default now()
);
create index if not exists referrals_inviter_idx on public.referrals (inviter, created_at desc);
alter table public.ref_codes enable row level security;
alter table public.referrals enable row level security;
revoke all on public.ref_codes, public.referrals from anon, authenticated;
grant all on public.ref_codes, public.referrals to service_role;

-- Misiones automáticas de hoy que cuentan para el cofre: [hechas, total]
create or replace function public.chest_state(uid uuid)
returns int[] language sql stable security definer set search_path = '' as $$
  select array[count(*) filter (where exists (select 1 from public.mission_claims c where c.user_id = uid and c.mission_id = m.id and c.period_key = public.mission_key('daily'))), count(*)]::int[]
  from public.missions_current() m where m.period = 'daily' and m.kind in ('episode','minutes','stamp','care','feed','box','trivia')
$$;
revoke all on function public.chest_state(uuid) from anon, authenticated, public;

create or replace function public.mission_progress(uid uuid, m public.missions)
returns int language plpgsql stable security definer set search_path = '' as $$
declare since date; d date := public.hn_today(); cs int[];
begin
  since := case when m.period = 'weekly' then date_trunc('week', d)::date else d end;
  if m.kind = 'chest' then cs := public.chest_state(uid); return case when cs[2] > 0 and cs[1] >= cs[2] then 1 else 0 end; end if;
  return coalesce(case m.kind
    when 'episode' then (select count(*) from public.watch where user_id = uid and completed_at is not null and (completed_at at time zone 'America/Tegucigalpa')::date >= since)
    when 'minutes' then (select coalesce(sum(amount), 0) from public.points_log where user_id = uid and kind = 'min' and (created_at at time zone 'America/Tegucigalpa')::date >= since)
    when 'stamp' then (select count(*) from public.stamps where user_id = uid and (created_at at time zone 'America/Tegucigalpa')::date >= since)
    when 'care' then (select count(*) from public.pet_care where user_id = uid and day >= since)
    when 'feed' then (select coalesce((act_counts->>'feed')::int, 0) from public.pets where user_id = uid and act_day = d)
    when 'box' then (select count(*) from public.pet_spend where user_id = uid and kind = 'box' and (created_at at time zone 'America/Tegucigalpa')::date >= since)
    when 'streak' then (select case when streak_day >= d - 1 then streak else 0 end from public.pets where user_id = uid)
    when 'profile' then (select (coalesce(trim(name), '') <> '' and coalesce(avatar, '') <> '' and coalesce(country, '') <> '')::int from public.profiles where id = uid)
    when 'push' then (select least(1, count(*)) from public.push_subs where user_id = uid and enabled)
    when 'install' then (select count(*) from public.user_flags where user_id = uid and flag = 'standalone')
    when 'ref' then (select count(*) from public.referrals where inviter = uid)
    else 0 end, 0);
end $$;
revoke all on function public.mission_progress(uuid, public.missions) from anon, authenticated, public;

-- ===== Invitar amigos (funciones) =====
create or replace function public.ref_my()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); c text; i int := 0;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  select code into c from public.ref_codes where user_id = uid;
  while c is null and i < 20 loop
    c := (select string_agg(substr('ABCDEFGHJKMNPQRSTUVWXYZ23456789', 1 + floor(random() * 31)::int, 1), '') from generate_series(1, 6));
    begin insert into public.ref_codes (user_id, code) values (uid, c); exception when unique_violation then c := null; end;
    i := i + 1;
  end loop;
  return jsonb_build_object('code', c, 'count', (select count(*) from public.referrals where inviter = uid),
    'month', (select count(*) from public.referrals where inviter = uid and created_at > date_trunc('month', now())),
    'max_month', public.setting_int('ref_max_month', 5), 'max_total', public.setting_int('ref_max_total', 20),
    'coins', coalesce((select points from public.missions where id = 'invita' and active), 0), 'coins_friend', public.setting_int('ref_coins_friend', 10),
    'used', exists (select 1 from public.referrals where friend = uid),
    'can_use', not exists (select 1 from public.referrals where friend = uid) and (select created_at from public.profiles where id = uid) > now() - make_interval(days => public.setting_int('ref_days', 7)));
end $$;

-- El amigo (cuenta nueva, correo confirmado) usa el código; los dos ganan. Con límites contra abuso.
create or replace function public.ref_redeem(code text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); inv uuid; ci int; cf int; tot int; mon int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext('ref'));
  select r.user_id into inv from public.ref_codes r where r.code = upper(trim(ref_redeem.code));
  if inv is null then raise exception 'Ese código no existe'; end if;
  if inv = uid then raise exception 'No puedes usar tu propio código'; end if;
  if exists (select 1 from public.referrals where friend = uid) then raise exception 'Ya usaste un código de amigo'; end if;
  if exists (select 1 from public.referrals where friend = inv and inviter = uid) then raise exception 'Ese amigo ya entró con tu código'; end if;
  if (select created_at from public.profiles where id = uid) < now() - make_interval(days => public.setting_int('ref_days', 7)) then raise exception 'El código es solo para cuentas nuevas'; end if;
  if (select email_confirmed_at from auth.users where id = uid) is null then raise exception 'Primero confirma tu correo'; end if;
  if (select created_at from public.profiles where id = inv) > (select created_at from public.profiles where id = uid) then raise exception 'Ese código no es válido para tu cuenta'; end if;
  select count(*), count(*) filter (where created_at > date_trunc('month', now())) into tot, mon from public.referrals where inviter = inv;
  ci := case when tot >= public.setting_int('ref_max_total', 20) or mon >= public.setting_int('ref_max_month', 5) then 0
    else coalesce((select points from public.missions where id = 'invita' and active), 0) end;
  cf := greatest(0, least(100, public.setting_int('ref_coins_friend', 10)));
  ci := greatest(0, least(200, ci));
  insert into public.referrals (inviter, friend, coins_inviter, coins_friend) values (inv, uid, ci, cf);
  if ci > 0 then insert into public.points_log (user_id, amount, kind, note) values (inv, ci, 'mission', 'invita'); end if;
  if cf > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, cf, 'mission', 'ref_amigo'); end if;
  return jsonb_build_object('added', cf, 'points', public.points_of(uid), 'inviter_paid', ci > 0);
end $$;

create or replace function public.admin_referrals()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return coalesce((select jsonb_agg(x order by x->>'at' desc) from (select jsonb_build_object('id', r.id, 'at', r.created_at, 'inviter', a.name, 'inviter_id', r.inviter,
      'friend', b.name, 'friend_id', r.friend, 'coins_inviter', r.coins_inviter, 'coins_friend', r.coins_friend,
      'inviter_total', (select count(*) from public.referrals z where z.inviter = r.inviter)) x
    from public.referrals r join public.profiles a on a.id = r.inviter join public.profiles b on b.id = r.friend order by r.created_at desc limit 300) q), '[]'::jsonb);
end $$;

-- ===== Pregunta del día (datos de pagina-web/colmillin-ia, ya revisados) =====
create table if not exists public.trivia_q (
  id int primary key,
  q text not null check (char_length(q) <= 200), q_en text check (char_length(q_en) <= 200),
  opts text[] not null, opts_en text[],
  ans int not null check (ans between 0 and 3),
  fact text check (char_length(fact) <= 300), fact_en text check (char_length(fact_en) <= 300),
  active boolean not null default true
);
alter table public.trivia_q enable row level security;
revoke all on public.trivia_q from anon, authenticated; -- nadie lee la respuesta directo
grant all on public.trivia_q to service_role;
insert into public.trivia_q (id, q, q_en, opts, opts_en, ans, fact, fact_en) values
 (1,'¿Cuál es el ave nacional de Honduras?','What is the national bird of Honduras?','{"La guara roja","El tucán","El quetzal","El colibrí"}','{"The scarlet macaw","The toucan","The quetzal","The hummingbird"}',0,'¡La guara roja (guacamaya roja), como yo! 🦜','The scarlet macaw, just like me! 🦜'),
 (2,'¿Cuál es la capital de Honduras?','What is the capital of Honduras?','{"San Pedro Sula","Tegucigalpa","La Ceiba","Comayagua"}','{"San Pedro Sula","Tegucigalpa","La Ceiba","Comayagua"}',1,'Tegucigalpa, que con Comayagüela forma el Distrito Central.','Tegucigalpa, which together with Comayagüela forms the Central District.'),
 (3,'¿Cuántos departamentos tiene Honduras?','How many departments does Honduras have?','{"12","15","18","22"}','{"12","15","18","22"}',2,'Honduras tiene 18 departamentos, de Atlántida a Yoro.','Honduras has 18 departments, from Atlántida to Yoro.'),
 (4,'¿Cómo se llama la moneda de Honduras?','What is the currency of Honduras called?','{"El colón","El quetzal","El lempira","El córdoba"}','{"The colón","The quetzal","The lempira","The córdoba"}',2,'El lempira, nombrado por el cacique lenca Lempira.','The lempira, named after the Lenca chief Lempira.'),
 (5,'¿Qué día se celebra la independencia de Honduras?','When is Honduras'' independence day?','{"15 de septiembre","4 de julio","12 de octubre","1 de enero"}','{"September 15","July 4","October 12","January 1"}',0,'El 15 de septiembre de 1821, junto con Centroamérica.','September 15, 1821, together with Central America.'),
 (6,'¿Qué representan las cinco estrellas de la bandera?','What do the five stars on the flag represent?','{"Cinco ríos","Los cinco países de la antigua Federación Centroamericana","Cinco volcanes","Cinco islas"}','{"Five rivers","The five countries of the old Central American Federation","Five volcanoes","Five islands"}',1,'Son los cinco países de la antigua Federación Centroamericana.','They are the five countries of the old Central American Federation.'),
 (7,'¿Cuál es el mamífero nacional de Honduras?','What is the national mammal of Honduras?','{"El jaguar","El mono aullador","El venado cola blanca","El tapir"}','{"The jaguar","The howler monkey","The white-tailed deer","The tapir"}',2,'El venado cola blanca.','The white-tailed deer.'),
 (8,'¿Cuál es el árbol nacional de Honduras?','What is the national tree of Honduras?','{"La ceiba","El pino","La caoba","El roble"}','{"The ceiba","The pine","The mahogany","The oak"}',1,'El pino es el árbol nacional.','The pine is the national tree.'),
 (9,'¿Desde qué año el sitio maya de Copán es Patrimonio de la Humanidad?','Since what year has the Maya site of Copán been a World Heritage Site?','{"1960","1980","2001","2015"}','{"1960","1980","2001","2015"}',1,'Copán Ruinas es Patrimonio de la Humanidad de la UNESCO desde 1980.','Copán Ruinas has been a UNESCO World Heritage Site since 1980.'),
 (10,'¿Cuál es el lago natural más grande de Honduras?','What is the largest natural lake in Honduras?','{"Lago de Yojoa","Laguna de Caratasca","Lago de Nicaragua","Laguna de Guaimoreto"}','{"Lake Yojoa","Caratasca Lagoon","Lake Nicaragua","Guaimoreto Lagoon"}',0,'El Lago de Yojoa. Cerca están las cataratas de Pulhapanzak.','Lake Yojoa. The Pulhapanzak falls are nearby.'),
 (11,'¿En qué isla es famoso ver al tiburón ballena?','On which island is whale shark watching famous?','{"Guanaja","Utila","Isla del Tigre","Cayos Cochinos"}','{"Guanaja","Utila","Tiger Island","Cayos Cochinos"}',1,'Utila, según la temporada y siempre con operadores responsables.','Utila, depending on the season and always with responsible operators.'),
 (12,'¿Cuál es la montaña más alta de Honduras?','What is the highest mountain in Honduras?','{"Pico Bonito","Cerro Las Minas","El Picacho","Volcán Amapala"}','{"Pico Bonito","Cerro Las Minas","El Picacho","Amapala Volcano"}',1,'El Cerro Las Minas, en Celaque, con más de 2,800 metros.','Cerro Las Minas, in Celaque, at over 2,800 meters.'),
 (13,'¿Qué lleva una baleada sencilla?','What goes in a simple baleada?','{"Tortilla de harina, frijoles y queso o mantequilla","Pan, jamón y queso","Tortilla de maíz y pescado","Arroz y pollo"}','{"Flour tortilla, beans and cheese or cream","Bread, ham and cheese","Corn tortilla and fish","Rice and chicken"}',0,'Tortilla de harina con frijoles fritos, queso o mantequilla rala. ¡Mi favorita!','A flour tortilla with refried beans, cheese or Honduran cream. My favorite!'),
 (14,'¿Qué significa "cipote"?','What does "cipote" mean?','{"Amigo","Niño","Dinero","Bonito"}','{"Friend","Kid","Money","Pretty"}',1,'Cipote quiere decir niño.','Cipote means kid.'),
 (15,'¿Qué significa "pisto"?','What does "pisto" mean?','{"Comida","Fiesta","Dinero","Playa"}','{"Food","Party","Money","Beach"}',2,'Pisto es dinero.','Pisto means money.'),
 (16,'¿En qué mes es el Gran Carnaval de La Ceiba?','In which month is the Great Carnival of La Ceiba?','{"Febrero","Mayo","Septiembre","Diciembre"}','{"February","May","September","December"}',1,'El Gran Carnaval de La Ceiba es en mayo.','The Great Carnival of La Ceiba is in May.'),
 (17,'¿Dónde se hacen famosas alfombras de aserrín en Semana Santa?','Where are famous sawdust carpets made during Holy Week?','{"Comayagua","Roatán","Choluteca","Puerto Lempira"}','{"Comayagua","Roatán","Choluteca","Puerto Lempira"}',0,'En Comayagua, la antigua capital.','In Comayagua, the old capital.'),
 (18,'¿Cómo se llaman las cuevas de Catacamas con "calaveras brillantes"?','What are the caves in Catacamas with "glowing skulls" called?','{"Cuevas de Talgua","Cuevas de Taulabé","Cuevas de Copán","Cuevas del Tigre"}','{"Talgua Caves","Taulabé Caves","Copán Caves","Tiger Caves"}',0,'Las Cuevas de Talgua: los huesos antiguos brillan cubiertos de calcita.','The Talgua Caves: the ancient bones glow because they are covered in calcite.'),
 (19,'¿Qué reserva de La Mosquitia es Patrimonio de la Humanidad desde 1982?','Which Mosquitia reserve has been a World Heritage Site since 1982?','{"Pico Bonito","Río Plátano","Celaque","Lancetilla"}','{"Pico Bonito","Río Plátano","Celaque","Lancetilla"}',1,'La Reserva de la Biosfera del Río Plátano.','The Río Plátano Biosphere Reserve.'),
 (20,'¿Qué pueblo está en la Isla del Tigre, en el Golfo de Fonseca?','Which town is on Tiger Island, in the Gulf of Fonseca?','{"Tela","Amapala","Trujillo","Gracias"}','{"Tela","Amapala","Trujillo","Gracias"}',1,'Amapala. ¡La isla entera es un volcán extinto!','Amapala. The whole island is an extinct volcano!'),
 (21,'¿Qué ritmo tradicional garífuna se baila con tambores?','Which traditional Garifuna rhythm is danced to drums?','{"La punta","El merengue","La cumbia","El tango"}','{"Punta","Merengue","Cumbia","Tango"}',0,'La punta, de donde salió la punta rock.','Punta, which gave rise to punta rock.'),
 (22,'¿Qué se recuerda el 12 de abril en Honduras?','What is remembered on April 12 in Honduras?','{"La llegada garífuna","La independencia","El Día del Niño","La Feria Juniana"}','{"The Garifuna arrival","Independence","Children''s Day","The June Fair"}',0,'La llegada de los garífunas a Roatán en 1797.','The arrival of the Garifuna people in Roatán in 1797.'),
 (23,'¿Qué fiesta se celebra en junio en San Pedro Sula?','Which festival is celebrated in June in San Pedro Sula?','{"El Carnaval","La Feria Juniana","La Semana Morazánica","La Feria de la Chicha"}','{"The Carnival","The June Fair (Feria Juniana)","Morazán Week","The Chicha Fair"}',1,'La Feria Juniana de San Pedro Sula.','The Feria Juniana of San Pedro Sula.'),
 (24,'¿Cuál es el código telefónico de Honduras?','What is the phone country code of Honduras?','{"+502","+503","+504","+505"}','{"+502","+503","+504","+505"}',2,'+504. Y el número de emergencias es el 911.','+504. And the emergency number is 911.'),
 (25,'¿Qué jardín botánico famoso está cerca de Tela?','Which famous botanical garden is near Tela?','{"Lancetilla","El Picacho","Chiminike","Los Naranjos"}','{"Lancetilla","El Picacho","Chiminike","Los Naranjos"}',0,'El Jardín Botánico Lancetilla.','The Lancetilla Botanical Garden.'),
 (26,'¿Qué río de La Ceiba es famoso por el rafting?','Which river near La Ceiba is famous for rafting?','{"Río Choluteca","Río Cangrejal","Río Ulúa","Río Plátano"}','{"Choluteca River","Cangrejal River","Ulúa River","Plátano River"}',1,'El río Cangrejal, junto al Parque Nacional Pico Bonito.','The Cangrejal River, next to Pico Bonito National Park.'),
 (27,'¿Qué significa "catracho"?','What does "catracho" mean?','{"Hondureño","Turista","Pescador","Comida típica"}','{"Honduran","Tourist","Fisherman","Typical food"}',0,'¡Catracho quiere decir hondureño!','Catracho means Honduran!'),
 (28,'¿Qué río separa Tegucigalpa y Comayagüela?','Which river separates Tegucigalpa and Comayagüela?','{"Río Choluteca","Río Ulúa","Río Aguán","Río Patuca"}','{"Choluteca River","Ulúa River","Aguán River","Patuca River"}',0,'El río Choluteca.','The Choluteca River.'),
 (29,'¿Quién fue Lempira?','Who was Lempira?','{"Un pirata inglés","Un líder lenca que resistió a los españoles","Un presidente","Un pintor"}','{"An English pirate","A Lenca leader who resisted the Spanish","A president","A painter"}',1,'Un líder lenca que en la década de 1530 resistió desde el Peñol de Cerquín.','A Lenca leader who resisted in the 1530s from the Peñol de Cerquín.'),
 (30,'¿Qué museo para niños está en Tegucigalpa?','Which children''s museum is in Tegucigalpa?','{"Chiminike","Lancetilla","Los Naranjos","Pulhapanzak"}','{"Chiminike","Lancetilla","Los Naranjos","Pulhapanzak"}',0,'Chiminike, el museo del niño.','Chiminike, the children''s museum.')
on conflict (id) do nothing;

create or replace function public.trivia_pick()
returns public.trivia_q language sql stable security definer set search_path = '' as $$
  select * from public.trivia_q where active order by md5(id::text || public.mission_key('daily')) limit 1 $$;
revoke all on function public.trivia_pick() from anon, authenticated, public;

create or replace function public.trivia_today()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); t public.trivia_q; c public.mission_claims;
begin
  t := public.trivia_pick();
  if t.id is null then return null; end if;
  select * into c from public.mission_claims where user_id = uid and mission_id = 'trivia_day' and period_key = public.mission_key('daily');
  return jsonb_build_object('id', t.id, 'q', t.q, 'q_en', t.q_en, 'opts', to_jsonb(t.opts), 'opts_en', to_jsonb(t.opts_en), 'answered', c.id is not null,
    'correct', case when c.id is null then null else c.note like 'ok%' end,
    'ans', case when c.id is null then null else t.ans end, 'pick', case when c.id is null then null else nullif(split_part(c.note, ':', 2), '')::int end,
    'fact', case when c.id is null then null else t.fact end, 'fact_en', case when c.id is null then null else t.fact_en end);
end $$;

create or replace function public.trivia_answer(choice int)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); t public.trivia_q; m public.missions; ok boolean; pts int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into m from public.missions_current() x where x.id = 'trivia_day';
  if m.id is null then raise exception 'La pregunta del día no está activa'; end if;
  if exists (select 1 from public.mission_claims where user_id = uid and mission_id = m.id and period_key = public.mission_key('daily')) then raise exception 'Ya respondiste hoy'; end if;
  t := public.trivia_pick();
  if t.id is null or choice is null or choice < 0 or choice >= coalesce(array_length(t.opts, 1), 0) then raise exception 'Respuesta no válida'; end if;
  ok := choice = t.ans; pts := case when ok then m.points else 0 end;
  insert into public.mission_claims (user_id, mission_id, period_key, status, points, note)
  values (uid, m.id, public.mission_key('daily'), 'done', pts, (case when ok then 'ok' else 'no' end) || ':' || choice);
  if pts > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, pts, 'mission', m.id); end if;
  return jsonb_build_object('correct', ok, 'ans', t.ans, 'fact', t.fact, 'fact_en', t.fact_en, 'added', pts, 'points', public.points_of(uid));
end $$;

-- ===== Misiones de hoy (con enlace de la red, boletos y progreso del cofre) =====
create or replace function public.missions_today()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := auth.uid(); cs int[];
begin
  cs := case when uid is null then array[0,0] else public.chest_state(uid) end;
  return coalesce((select jsonb_agg(jsonb_build_object('id', m.id, 'kind', m.kind, 'period', m.period, 'title', m.title, 'title_en', m.title_en,
      'descr', m.descr, 'descr_en', m.descr_en, 'icon', m.icon, 'points', m.points, 'tickets', m.tickets, 'net', m.net,
      'url', case when m.net is not null then (select trim(value) from public.settings s where s.key = m.net) end,
      'target', case when m.kind = 'chest' then greatest(1, cs[2]) else m.target end,
      'progress', case when uid is null or m.kind in ('photo','social','trivia') then 0 when m.kind = 'chest' then cs[1]
                       when m.kind = 'ref' then public.mission_progress(uid, m) else least(m.target, public.mission_progress(uid, m)) end,
      'status', (select c.status from public.mission_claims c where c.user_id = uid and c.mission_id = m.id and c.period_key = public.mission_key(m.period)),
      'note', (select c.note from public.mission_claims c where c.user_id = uid and c.mission_id = m.id and c.period_key = public.mission_key(m.period)))
    order by m.period, m.sort) from public.missions_current() m), '[]'::jsonb);
end $$;

-- Cobrar una misión automática. ctx = 'standalone' cuando la app está abierta desde la pantalla de inicio.
drop function if exists public.mission_claim(text);
create or replace function public.mission_claim(mid text, ctx text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); m public.missions;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into m from public.missions_current() x where x.id = mid;
  if m.id is null then raise exception 'Esa misión no está activa hoy'; end if;
  if m.kind in ('photo','social') then raise exception 'Esta misión necesita una foto'; end if;
  if m.kind in ('trivia','ref') then raise exception 'Esta misión se cumple sola'; end if;
  if exists (select 1 from public.mission_claims where user_id = uid and mission_id = m.id and period_key = public.mission_key(m.period)) then raise exception 'Ya la cobraste'; end if;
  if m.kind = 'install' and ctx = 'standalone' then insert into public.user_flags (user_id, flag) values (uid, 'standalone') on conflict do nothing; end if;
  if public.mission_progress(uid, m) < m.target then raise exception 'Todavía no la completas'; end if;
  insert into public.mission_claims (user_id, mission_id, period_key, status, points) values (uid, m.id, public.mission_key(m.period), 'done', m.points);
  if m.points > 0 then insert into public.points_log (user_id, amount, kind, note) values (uid, m.points, 'mission', m.id); end if;
  return jsonb_build_object('added', m.points, 'tickets', m.tickets, 'points', public.points_of(uid));
end $$;

-- Enviar la foto o captura: queda "en revisión" hasta que la administradora la apruebe
create or replace function public.mission_submit(mid text, path text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); m public.missions; k text; n int;
begin
  if uid is null then raise exception 'Necesitas iniciar sesión'; end if;
  perform pg_advisory_xact_lock(hashtext(uid::text));
  select * into m from public.missions_current() x where x.id = mid;
  if m.id is null or m.kind not in ('photo','social') then raise exception 'Esa misión no está activa hoy'; end if;
  k := public.mission_key(m.period);
  if path is null or path !~ ('^' || uid::text || '/[0-9]{4}-[0-9]{2}-[0-9]{2}_[a-z0-9_]{2,30}\.jpg$') then raise exception 'Foto no válida'; end if;
  if not exists (select 1 from storage.objects where bucket_id = 'misiones' and name = path) then raise exception 'Primero sube la foto'; end if;
  select count(*) into n from public.mission_claims where user_id = uid and photo_path is not null and (created_at at time zone 'America/Tegucigalpa')::date = public.hn_today();
  if n >= public.setting_int('mission_photo_day', 5) then raise exception 'Máximo % fotos por día', public.setting_int('mission_photo_day', 5); end if;
  insert into public.mission_claims (user_id, mission_id, period_key, status, photo_path) values (uid, m.id, k, 'pending', path)
  on conflict (user_id, mission_id, period_key) do update set status = 'pending', photo_path = excluded.photo_path, created_at = now(), note = null
    where public.mission_claims.status = 'rejected';
  if not found then raise exception 'Ya enviaste esta misión'; end if;
  return jsonb_build_object('ok', true);
end $$;

-- Panel: cola de fotos y capturas, ahora con el tipo y la red
create or replace function public.admin_mission_queue(st text default 'pending')
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  return coalesce((select jsonb_agg(x order by x->>'at' desc) from (select jsonb_build_object('id', c.id, 'at', c.created_at, 'status', c.status,
      'mission', m.title, 'kind', m.kind, 'net', m.net, 'period', m.period, 'points', m.points, 'tickets', m.tickets, 'path', c.photo_path, 'note', c.note,
      'user', p.name, 'user_id', c.user_id, 'reviewed', c.reviewed_at) x
    from public.mission_claims c join public.missions m on m.id = c.mission_id join public.profiles p on p.id = c.user_id
    where c.photo_path is not null and (st = 'all' or c.status = st) order by c.created_at desc limit 200) q), '[]'::jsonb);
end $$;

-- Panel: el editor de misiones acepta los tipos nuevos, la red y "una vez"
create or replace function public.admin_save_mission(p jsonb)
returns text language plpgsql security definer set search_path = '' as $$
declare mid text := lower(nullif(trim(p->>'id'), ''));
begin
  if not public.is_admin() then raise exception 'Solo administradores'; end if;
  if coalesce(trim(p->>'title'), '') = '' then raise exception 'Falta el título'; end if;
  if mid is null then mid := 'm' || substr(md5(gen_random_uuid()::text), 1, 7); end if;
  insert into public.missions (id, kind, period, title, title_en, descr, descr_en, icon, target, points, always, sort, active, net)
  values (mid, coalesce(nullif(p->>'kind', ''), 'photo'), coalesce(nullif(p->>'period', ''), 'daily'), left(trim(p->>'title'), 80), left(nullif(trim(p->>'title_en'), ''), 80),
    left(nullif(trim(p->>'descr'), ''), 200), left(nullif(trim(p->>'descr_en'), ''), 200), left(nullif(trim(p->>'icon'), ''), 8),
    greatest(1, least(600, coalesce(nullif(p->>'target', '')::int, 1))), greatest(0, least(200, coalesce(nullif(p->>'points', '')::int, 5))),
    coalesce((p->>'always')::boolean, false), coalesce(nullif(p->>'sort', '')::int, 100), coalesce((p->>'active')::boolean, true), nullif(p->>'net', ''))
  on conflict (id) do update set kind = excluded.kind, period = excluded.period, title = excluded.title, title_en = excluded.title_en, descr = excluded.descr,
    descr_en = excluded.descr_en, icon = excluded.icon, target = excluded.target, points = excluded.points, always = excluded.always, sort = excluded.sort,
    active = excluded.active, net = excluded.net;
  return mid;
end $$;

-- (El motivo 'record' de 11_juegos.sql se agrega encima de esta versión: se conserva la línea "select st.user_id, case".)
-- ===== Aviso de la noche: "¡Te faltan N misiones hoy!" (dentro del mismo tope diario de avisos, máximo 3) =====
do $do$ begin
  -- solo si todavía no tiene el motivo 'misiones' (así no se borra el motivo 'record' de 11_juegos.sql al repetir este archivo)
  if exists (select 1 from pg_proc where oid = to_regprocedure('public.push_candidates()') and pg_get_functiondef(oid) ~ 'push_missions_on') then return; end if;
  drop function if exists public.push_candidates();
  execute $fn$
create or replace function public.push_candidates()
returns table (sub_id bigint, user_id uuid, endpoint text, p256dh text, auth text, lang text, kind text, name text, n int)
language plpgsql stable security definer set search_path = '' as $$
declare mx int := least(3, public.setting_int('push_max_day', 2)); d date := public.hn_today();
  night boolean := extract(hour from (now() at time zone 'America/Tegucigalpa')) >= 18
    and coalesce((select value from public.settings where key = 'push_missions_on'), 'true') = 'true';
begin
  if coalesce((select value from public.settings where key = 'push_on'), 'true') <> 'true' then return; end if;
  return query
  with dm as (select m.id from public.missions_current() m where m.period = 'daily' and m.kind in ('episode','minutes','stamp','care','feed','box','trivia')),
  st as (
    select p.user_id, public.pet_now(p) s, p.asleep, p.streak, p.streak_day, p.free_box_day, p.login_day,
      case when night then (select count(*) from dm where not exists (select 1 from public.mission_claims c where c.user_id = p.user_id and c.mission_id = dm.id and c.period_key = public.mission_key('daily'))) else 0 end::int lft
    from public.pets p),
  need as (
    select st.user_id, case
      when (st.s->>'hunger')::real < 35 and not st.asleep then 'hambre'
      when (st.s->>'clean')::real < 30 then 'bano'
      when night and st.lft > 0 and st.login_day >= d - 7 then 'misiones'
      when st.login_day < d - 1 then 'extrano'
      when (st.s->>'fun')::real < 30 and not st.asleep then 'jugar'
      when (case when st.streak_day >= d - 1 then st.streak else 0 end) >= public.setting_int('box_free_streak', 3) and coalesce(st.free_box_day, d - 1) < d then 'caja'
      else null end k, st.lft
    from st)
  select s.id, s.user_id, s.endpoint, s.p256dh, s.auth, s.lang, n.k, pr.name, n.lft
  from need n join public.push_subs s on s.user_id = n.user_id and s.enabled join public.profiles pr on pr.id = n.user_id
  where n.k is not null
    and (select count(*) from public.push_log l where l.user_id = n.user_id and l.kind <> 'manual' and (l.sent_at at time zone 'America/Tegucigalpa')::date = d) < mx
    and not exists (select 1 from public.push_log l where l.user_id = n.user_id and l.sent_at > now() - interval '3 hours');
end $$
  $fn$;
end $do$;
revoke all on function public.push_candidates() from anon, authenticated, public;
grant execute on function public.push_candidates() to service_role;

-- ===== Permisos =====
do $$ declare f text; begin
  foreach f in array array['missions_today()','mission_claim(text,text)','mission_submit(text,text)','admin_mission_queue(text)','admin_save_mission(jsonb)',
    'ref_my()','ref_redeem(text)','admin_referrals()','trivia_today()','trivia_answer(int)'] loop
    execute format('revoke all on function public.%s from anon, public', f);
    execute format('grant execute on function public.%s to authenticated, service_role', f);
  end loop;
end $$;
grant execute on function public.mission_key(text) to authenticated, service_role;
