// Honduras Secreta · aliados.html: formulario por pasos para negocios que quieren estar en la app.
// Guarda la solicitud con la función ally_apply (valida todo en el servidor y limita envíos), sube las fotos
// originales SIN comprimir al bucket privado "aliados" y luego llama a la Edge Function aliado-nuevo (correo al admin).
(() => {
const U = 'https://aicwdhnqlcopllqkcmzk.supabase.co', K = 'sb_publishable_YLEBx7SyxL6ULxptWZMIFw_5khH62Vn';
const HS_WA = '50433467760', MAX = 15 * 1024 * 1024;
const $ = id => document.getElementById(id), F = $('fA'), E = F.elements;
const qa = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/* ---------- idioma ---------- */
const EN = {
 h1: 'Become a partner!', lead: 'Put your business in front of the travelers discovering Honduras with Colmillín.',
 promoB: '🎁 2 months FREE', promoS: 'for businesses that join by January 5, 2027', cta: 'I want to join! →',
 benT: 'What your business gets', b1: 'Your business in Tourism', b1s: 'With photos, WhatsApp and social media in your destination',
 b2: 'Colmillín recommends you', b2s: 'Our AI guide suggests your business', b3: 'Promos for users', b3s: 'Attract customers with discounts and coupons',
 b4: 'Secret Passport stamps', b4s: 'Travelers visit you to collect their stamp',
 planT: 'Choose your plan', pM: 'Monthly', pA: 'Yearly', perM: '/mo', perA: '/yr', save: 'Save USD 40', pfree: 'First 2 months free',
 planN: 'The first 2 months are free; your chosen plan is billed afterwards. We will contact you first to confirm.',
 s1: 'Business', s2: 'Contact', s3: 'Photos', s4: 'Extras', s5: 'You',
 s1T: 'Your business', fName: 'Business name', fType: 'Type of business', tHotel: 'Hotel', tTour: 'Tour', tRest: 'Restaurant', tTrans: 'Transport', tShop: 'Shop', tOther: 'Other',
 fPlace: 'Destination or city', choose: 'Choose…', other: 'Other', fPlaceO: 'Which destination or city?', fDescr: 'Description',
 phDescr: 'What you offer, what makes you special and who it is for.',
 s2T: 'Contact for travelers', s2H: 'This will be shown in the app.', fPhone: 'Phone (optional)', opt: '(optional)', fWeb: 'Website', fPrice: 'Price range',
 pr1: 'Budget', pr2: 'Mid', pr3: 'High',
 s3T: 'Photos', r1: 'Real photos of your business', r2: 'Landscape', r3: 'No text or logos', r4: 'No identifiable children', r5: 'You own the rights', r6: 'Original quality, up to 15 MB',
 phMain: 'Main photo *', phX: 'Additional', phH: 'JPG, PNG, HEIC or WebP. Sent as is, uncompressed. 1 main + up to 4 additional.',
 s4T: 'Extras', fPromo: 'Promotion for app users', phPromo: 'E.g. 10% off showing the app', fPass: 'Do you want to be a Secret Passport stop?', yes: 'Yes', no: 'No',
 passH: 'You put a QR code in your place: travelers scan it and earn tokens.', fPlan: 'Chosen plan',
 s5T: 'Who should we talk to?', s5H: '🔒 Only for the Honduras Secreta team. Not published.', fCName: 'Your name', fCMail: 'Email', fCPhone: 'or phone',
 cOne: '* Write at least your email or phone.',
 acc1: 'I accept the terms: 2 free months from the day my business is published; then the chosen plan. I can cancel at no cost before the free period ends.',
 acc2: 'I authorize Honduras Secreta to use my photos in the app and on its social media.',
 back: '← Back', next: 'Next →', send: 'Send request 🚀', busyT: 'Sending your photos…', busyH: 'Please don’t close this page.',
 okT: 'Request sent!', okP: 'Thank you. The Honduras Secreta team will review your details and contact you very soon.', okWa: 'Message us on WhatsApp', okApp: 'Go to the app'
};
const ES = {};
const M = {
 es: { req: 'Completa los campos marcados.', name: 'Escribe el nombre del negocio.', type: 'Elige el tipo de negocio.', place: 'Elige el destino o escribe tu ciudad.',
  descr: 'La descripción debe tener entre 20 y 300 caracteres.', whatsapp: 'Escribe un WhatsApp válido (8 a 15 dígitos con el código de país).', phone: 'Revisa el teléfono.',
  instagram: 'El usuario de Instagram solo lleva letras, números, punto y guion bajo.', website: 'Revisa el sitio web (ej. https://tunegocio.com).',
  main: 'Agrega la foto principal.', ftype: 'Formato no permitido. Usa JPG, PNG, HEIC o WebP.', fbig: 'La foto pesa más de 15 MB.', plan: 'Elige un plan.',
  contact_name: 'Escribe tu nombre.', contact_email: 'Escribe un correo válido o un teléfono.', contact_phone: 'Revisa el teléfono de contacto.',
  accept_terms: 'Debes aceptar las condiciones.', accept_photos: 'Debes autorizar el uso de las fotos.', rate: 'Ya recibimos varias solicitudes desde aquí. Inténtalo más tarde o escríbenos por WhatsApp.',
  net: 'No se pudo enviar. Revisa tu conexión e inténtalo otra vez.', upl: 'No se pudo subir una foto. Toca "Enviar" para reintentar.', vert: 'Vertical', up: (i, n) => `Foto ${i} de ${n}`,
  sum: { name: 'Negocio', type: 'Tipo', place: 'Destino', wa: 'WhatsApp', plan: 'Plan', photos: 'Fotos', free: 'Promo' }, planM: 'Mensual · USD 20/mes', planA: 'Anual · USD 200/año', freeY: '2 meses gratis 🎁',
  waTx: n => `Hola Honduras Secreta 👋 Acabo de enviar la solicitud de aliado de "${n}". ¿Me confirman, por favor?` },
 en: { req: 'Complete the highlighted fields.', name: 'Write the business name.', type: 'Choose the type of business.', place: 'Choose the destination or write your city.',
  descr: 'The description must be 20 to 300 characters long.', whatsapp: 'Write a valid WhatsApp number (8 to 15 digits with country code).', phone: 'Check the phone number.',
  instagram: 'Instagram usernames only use letters, numbers, dots and underscores.', website: 'Check the website (e.g. https://yourbusiness.com).',
  main: 'Add the main photo.', ftype: 'Format not allowed. Use JPG, PNG, HEIC or WebP.', fbig: 'The photo is larger than 15 MB.', plan: 'Choose a plan.',
  contact_name: 'Write your name.', contact_email: 'Write a valid email or a phone number.', contact_phone: 'Check the contact phone.',
  accept_terms: 'You must accept the terms.', accept_photos: 'You must authorize the use of the photos.', rate: 'We already received several requests from here. Try again later or message us on WhatsApp.',
  net: 'Could not send. Check your connection and try again.', upl: 'A photo could not be uploaded. Tap "Send" to retry.', vert: 'Portrait', up: (i, n) => `Photo ${i} of ${n}`,
  sum: { name: 'Business', type: 'Type', place: 'Destination', wa: 'WhatsApp', plan: 'Plan', photos: 'Photos', free: 'Promo' }, planM: 'Monthly · USD 20/mo', planA: 'Yearly · USD 200/yr', freeY: '2 months free 🎁',
  waTx: n => `Hi Honduras Secreta 👋 I just sent the partner request for "${n}". Could you confirm, please?` }
};
let LANG = (() => { const q = new URLSearchParams(location.search).get('lang'); if (q === 'en' || q === 'es') return q;
 try { const v = JSON.parse(localStorage.getItem('hs_lang')); if (v === 'en' || v === 'es') return v } catch (e) {}
 return (navigator.language || '').toLowerCase().startsWith('en') ? 'en' : 'es' })();
const t = k => M[LANG][k];
qa('[data-i]').forEach(el => { ES[el.dataset.i] = el.textContent });
qa('[data-ip]').forEach(el => { ES[el.dataset.ip] = el.placeholder });
function setLang(l) {
 LANG = l; document.documentElement.lang = l;
 qa('[data-i]').forEach(el => { const v = (l === 'en' ? EN : ES)[el.dataset.i]; if (v != null) el.textContent = v });
 qa('[data-ip]').forEach(el => { const v = (l === 'en' ? EN : ES)[el.dataset.ip]; if (v != null) el.placeholder = v });
 qa('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === l));
 const o = E.place_id.querySelector('option[value="__other"]'); if (o) o.textContent = l === 'en' ? '✨ Other' : '✨ Otro';
 qa('.ph .warn').forEach(w => w.textContent = '↕ ' + t('vert'));
 document.title = l === 'en' ? 'Become a partner · Honduras Secreta' : 'Súmate como aliado · Honduras Secreta';
 try { localStorage.setItem('hs_lang', JSON.stringify(l)) } catch (e) {}
 if (!$('err').hidden && $('err').dataset.k) $('err').textContent = t($('err').dataset.k) || '';
}
qa('.lang button').forEach(b => b.onclick = () => setLang(b.dataset.lang));

/* ---------- destinos ---------- */
fetch(`${U}/rest/v1/places?select=id,name&active=eq.true&order=sort`, { headers: { apikey: K } }).then(r => r.ok ? r.json() : []).catch(() => [])
 .then(pl => { E.place_id.insertAdjacentHTML('beforeend', pl.map(p => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('') + '<option value="__other">✨ Otro</option>');
  if (LANG === 'en') E.place_id.querySelector('option[value="__other"]').textContent = '✨ Other';
  restore(); });
E.place_id.onchange = () => { const o = E.place_id.value === '__other'; F.querySelector('.other').hidden = !o; if (o) E.place_other.focus(); };

/* ---------- opciones con botones ---------- */
function chips(id, name, cb) {
 const box = $(id); box.onclick = e => { const b = e.target.closest('button'); if (!b) return; pick(id, name, b.dataset.v); cb && cb(b.dataset.v); save(); };
}
function pick(id, name, v) { E[name].value = v; qa('button', $(id)).forEach(x => x.setAttribute('aria-checked', x.dataset.v === v)); $(id).classList.remove('bad'); }
chips('types', 'type'); chips('prices', 'price'); chips('pass', 'passport');
chips('planSel', 'plan', v => qa('.plan').forEach(p => p.setAttribute('aria-checked', p.dataset.plan === v)));
qa('.plan').forEach(p => p.onclick = () => { qa('.plan').forEach(x => x.setAttribute('aria-checked', x === p)); pick('planSel', 'plan', p.dataset.plan); save(); });

E.descr.oninput = () => { const n = E.descr.value.length; $('dCnt').textContent = n; $('dCnt').parentElement.classList.toggle('max', n >= 300) };

/* ---------- borrador (por si se cierra la página) ---------- */
const KEEP = ['name', 'type', 'place_id', 'place_other', 'descr', 'cc', 'wa', 'phone', 'instagram', 'website', 'price', 'promo', 'passport', 'plan', 'contact_name', 'contact_email', 'contact_phone'];
function save() { try { const d = {}; KEEP.forEach(k => d[k] = E[k].value); localStorage.setItem('hs_aliado_draft', JSON.stringify(d)) } catch (e) {} }
function restore() {
 let d = null; try { d = JSON.parse(localStorage.getItem('hs_aliado_draft')) } catch (e) {}
 if (!d) return;
 KEEP.forEach(k => { if (d[k] != null && E[k]) E[k].value = d[k] });
 if (d.type) pick('types', 'type', d.type); if (d.price) pick('prices', 'price', d.price); if (d.passport) pick('pass', 'passport', d.passport);
 if (d.plan) { pick('planSel', 'plan', d.plan); qa('.plan').forEach(p => p.setAttribute('aria-checked', p.dataset.plan === d.plan)) }
 E.place_id.onchange(); E.descr.oninput();
}
F.addEventListener('input', e => { e.target.classList.remove('bad'); if ($('err').dataset.k) hideErr(); const c = e.target.closest('.ck'); if (c) c.classList.remove('bad'); save() });

/* ---------- fotos ---------- */
const PH = {}; // main, extra1..4 -> File
const EXT = { jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', heic: 'image/heic', heif: 'image/heif', webp: 'image/webp' };
const extOf = f => { const m = /\.([a-z0-9]+)$/i.exec(f.name || ''); let x = m ? m[1].toLowerCase() : '';
 if (!EXT[x]) x = ({ 'image/jpeg': 'jpg', 'image/png': 'png', 'image/heic': 'heic', 'image/heif': 'heif', 'image/webp': 'webp' })[f.type] || ''; return x };
qa('.ph input').forEach(inp => inp.onchange = () => {
 const f = inp.files[0], k = inp.dataset.k, box = inp.closest('.ph'); inp.value = '';
 if (!f) return;
 const x = extOf(f);
 if (!EXT[x]) return showErr('ftype');
 if (f.size > MAX) return showErr('fbig');
 hideErr(); PH[k] = f; drawPh(box, f, x);
});
function drawPh(box, f, x) {
 const pv = box.querySelector('.pv'); box.classList.add('has'); box.classList.remove('bad', 'heic');
 qa('.x,.warn', box).forEach(n => n.remove());
 const lab = box.querySelector('.pl'); lab.dataset.o = lab.dataset.o || lab.innerHTML;
 lab.innerHTML = `<b>✓</b><span>${(f.size / 1048576).toFixed(1)} MB · ${x.toUpperCase()}</span>`;
 const del = document.createElement('button'); del.type = 'button'; del.className = 'x'; del.textContent = '✕'; del.setAttribute('aria-label', 'Quitar foto');
 del.onclick = e => { e.preventDefault(); e.stopPropagation(); delete PH[box.dataset.k]; box.classList.remove('has', 'heic'); pv.style.backgroundImage = ''; pv.textContent = ''; lab.innerHTML = lab.dataset.o; qa('.x,.warn', box).forEach(n => n.remove()) };
 box.appendChild(del);
 if (x === 'heic' || x === 'heif') { box.classList.add('heic'); pv.textContent = '📷'; }
 const url = URL.createObjectURL(f), im = new Image();
 im.onload = () => { pv.textContent = ''; box.classList.remove('heic'); pv.style.backgroundImage = `url("${url}")`;
  if (im.naturalHeight > im.naturalWidth) { const w = document.createElement('span'); w.className = 'warn'; w.textContent = '↕ ' + t('vert'); box.appendChild(w) } };
 im.src = url;
}

/* ---------- pasos ---------- */
let step = 1; const N = 5;
function go(s) {
 step = Math.max(1, Math.min(N, s));
 qa('.step').forEach(f => f.classList.toggle('on', +f.dataset.s === step));
 qa('#steps li').forEach((li, i) => { li.classList.toggle('on', i + 1 === step); li.classList.toggle('ok', i + 1 < step); li.querySelector('span').textContent = i + 1 < step ? '✓' : i + 1 });
 $('pBar').style.width = (step / N * 100) + '%';
 $('back').style.visibility = step === 1 ? 'hidden' : 'visible';
 $('next').hidden = step === N; $('send').hidden = step !== N;
 hideErr();
}
function showErr(k, el) { $('err').dataset.k = k; $('err').textContent = t(k) || k; $('err').hidden = false; if (el) { (el.classList ? el : el[0]).classList.add('bad'); (el.focus ? el : el[0]).scrollIntoView({ behavior: 'smooth', block: 'center' }) } return false }
function hideErr() { $('err').textContent = ''; $('err').dataset.k = ''; }
const digits = s => String(s || '').replace(/\D/g, '');
const waFull = () => { const cc = E.cc.value, n = digits(E.wa.value); return cc && !(cc === '504' && n.startsWith('504') && n.length === 11) ? cc + n : n };
function check(s) {
 if (s === 1) {
  if (E.name.value.trim().length < 2) return showErr('name', E.name);
  if (!E.type.value) return showErr('type', $('types'));
  if (!E.place_id.value) return showErr('place', E.place_id);
  if (E.place_id.value === '__other' && E.place_other.value.trim().length < 2) return showErr('place', E.place_other);
  const d = E.descr.value.trim().length; if (d < 20 || d > 300) return showErr('descr', E.descr);
 }
 if (s === 2) {
  const w = waFull(); if (w.length < 8 || w.length > 15) return showErr('whatsapp', E.wa);
  if (E.phone.value.trim() && !/^[0-9+() .-]{6,30}$/.test(E.phone.value.trim())) return showErr('phone', E.phone);
  const ig = E.instagram.value.trim().replace(/^@/, ''); if (ig && !/^[A-Za-z0-9._]{1,60}$/.test(ig)) return showErr('instagram', E.instagram);
  const ws = E.website.value.trim(); if (ws && !/^(https?:\/\/)?[a-z0-9.-]+\.[a-z]{2,}(\/\S*)?$/i.test(ws)) return showErr('website', E.website);
 }
 if (s === 3 && !PH.main) return showErr('main', F.querySelector('.ph.main'));
 if (s === 4 && !E.plan.value) return showErr('plan', $('planSel'));
 if (s === 5) {
  if (E.contact_name.value.trim().length < 2) return showErr('contact_name', E.contact_name);
  const em = E.contact_email.value.trim(), cp = E.contact_phone.value.trim();
  if (em && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(em)) return showErr('contact_email', E.contact_email);
  if (cp && !/^[0-9+() .-]{8,30}$/.test(cp)) return showErr('contact_phone', E.contact_phone);
  if (!em && !cp) return showErr('contact_email', E.contact_email);
  if (!E.accept_terms.checked) return showErr('accept_terms', E.accept_terms.closest('.ck'));
  if (!E.accept_photos.checked) return showErr('accept_photos', E.accept_photos.closest('.ck'));
 }
 return true;
}
$('next').onclick = () => { if (check(step)) { go(step + 1); $('form').scrollIntoView({ behavior: 'smooth', block: 'start' }) } };
$('back').onclick = () => go(step - 1);
qa('#steps li').forEach((li, i) => li.onclick = () => { if (i + 1 < step) go(i + 1) });
F.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.tagName === 'INPUT' && step < N) { e.preventDefault(); $('next').click() } });

/* ---------- envío ---------- */
const dev = (() => { try { let d = localStorage.getItem('hs_dev_ally'); if (!d) { d = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2)); localStorage.setItem('hs_dev_ally', d) } return d } catch (e) { return null } })();
let APP = null; const DONE = new Set();
const FIELD_STEP = { name: 1, type: 1, place: 1, descr: 1, whatsapp: 2, phone: 2, instagram: 2, website: 2, price: 2, promo: 4, plan: 4, contact_name: 5, contact_email: 5, contact_phone: 5, accept_terms: 5, accept_photos: 5 };
function put(path, file, type, onp) {
 return new Promise((ok, ko) => {
  const x = new XMLHttpRequest(); x.open('POST', `${U}/storage/v1/object/aliados/${path}`);
  x.setRequestHeader('apikey', K); x.setRequestHeader('Authorization', 'Bearer ' + K);
  x.setRequestHeader('Content-Type', type); x.setRequestHeader('x-upsert', 'false'); x.setRequestHeader('cache-control', 'max-age=3600');
  x.upload.onprogress = e => e.lengthComputable && onp(e.loaded);
  x.onload = () => { if (x.status < 300 || /Duplicate|already exists/i.test(x.responseText)) ok(); else ko(new Error(x.status + ' ' + x.responseText)) };
  x.onerror = () => ko(new Error('net')); x.send(file); // el archivo va tal cual: calidad original
 });
}
F.onsubmit = async e => {
 e.preventDefault();
 for (let s = 1; s <= N; s++) if (!check(s)) { go(s); check(s); return }
 if (E.hp.value) { finish(); return } // robot
 $('send').disabled = true; hideErr();
 try {
  if (!APP) {
   const p = { name: E.name.value.trim(), type: E.type.value, place_id: E.place_id.value === '__other' ? '' : E.place_id.value, place_other: E.place_id.value === '__other' ? E.place_other.value.trim() : '',
    descr: E.descr.value.trim(), whatsapp: waFull(), phone: E.phone.value.trim(), instagram: E.instagram.value.trim().replace(/^@/, ''), website: E.website.value.trim(), price: E.price.value,
    promo: E.promo.value.trim(), passport: E.passport.value === 'true', plan: E.plan.value, contact_name: E.contact_name.value.trim(), contact_email: E.contact_email.value.trim(),
    contact_phone: E.contact_phone.value.trim(), accept_terms: E.accept_terms.checked, accept_photos: E.accept_photos.checked, lang: LANG, device: dev, hp: E.hp.value };
   const r = await fetch(`${U}/rest/v1/rpc/ally_apply`, { method: 'POST', headers: { apikey: K, 'Content-Type': 'application/json' }, body: JSON.stringify({ p }) });
   const j = await r.json().catch(() => ({}));
   if (!r.ok) { const m = String(j.message || ''); const f = /^FIELD:(\w+)/.exec(m);
    if (/^RATE/.test(m)) throw Object.assign(new Error('rate'), { k: 'rate' });
    if (f) { go(FIELD_STEP[f[1]] || 1); const el = E[f[1] === 'place' ? 'place_id' : f[1] === 'whatsapp' ? 'wa' : f[1]]; showErr(f[1], el && el.classList ? el : null); $('send').disabled = false; return }
    throw new Error(m || 'net') }
   APP = j;
  }
  // fotos originales, una por una, con barra de progreso
  $('formBox').hidden = true; $('busy').hidden = false; $('form').scrollIntoView({ behavior: 'smooth', block: 'start' });
  const list = ['main', 'extra1', 'extra2', 'extra3', 'extra4'].filter(k => PH[k]);
  const total = list.reduce((a, k) => a + PH[k].size, 0); let sent = list.filter(k => DONE.has(k)).reduce((a, k) => a + PH[k].size, 0);
  for (let i = 0; i < list.length; i++) {
   const k = list[i], f = PH[k], x = extOf(f); if (DONE.has(k)) continue;
   $('upTx').textContent = t('up')(i + 1, list.length);
   await put(`${APP}/${k}.${x}`, f, EXT[x], b => { $('upBar').style.width = Math.min(100, (sent + b) / total * 100) + '%' });
   DONE.add(k); sent += f.size; $('upBar').style.width = (sent / total * 100) + '%';
  }
  // aviso al admin (correo con las fotos); si falla, la solicitud ya quedó guardada
  await fetch(`${U}/functions/v1/aliado-nuevo`, { method: 'POST', headers: { apikey: K, 'Content-Type': 'application/json' }, body: JSON.stringify({ id: APP }) }).catch(() => null);
  finish();
 } catch (x) {
  $('busy').hidden = true; $('formBox').hidden = false; $('send').disabled = false;
  showErr(x.k || (APP ? 'upl' : 'net'));
 }
};
function finish() {
 const nm = E.name.value.trim(), pl = E.place_id.value === '__other' ? E.place_other.value.trim() : (E.place_id.selectedOptions[0] || {}).textContent;
 const ty = (qa('#types button[aria-checked=true] span')[0] || {}).textContent || E.type.value, S = t('sum');
 const rows = [[S.name, nm], [S.type, ty], [S.place, pl], [S.wa, '+' + waFull()], [S.plan, E.plan.value === 'anual' ? t('planA') : t('planM')], [S.photos, Object.keys(PH).length], [S.free, t('freeY')]];
 $('sum').innerHTML = rows.map(r => `<div><span>${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join('');
 $('waBtn').href = `https://wa.me/${HS_WA}?text=${encodeURIComponent(t('waTx')(nm))}`;
 $('formBox').hidden = true; $('busy').hidden = true; $('done').hidden = false;
 try { localStorage.removeItem('hs_aliado_draft') } catch (e) {}
 $('form').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

go(1); setLang(LANG);
})();
