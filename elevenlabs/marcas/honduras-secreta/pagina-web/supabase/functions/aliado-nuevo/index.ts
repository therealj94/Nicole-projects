// Honduras Secreta · "aliado-nuevo": se llama cuando un negocio termina de subir sus fotos en aliados.html.
// 1) Revisa las fotos del bucket privado "aliados" (carpeta = id de la solicitud) y las guarda en la solicitud.
// 2) Pasa la solicitud de "subiendo" a "nuevo" (desde ahí el público ya no puede subir más fotos).
// 3) Manda un correo a hondurassecreta@gmail.com con todos los datos y las fotos originales como adjuntos
//    (las que no caben o que el proveedor no acepta van como enlaces de descarga firmados, válidos 7 días).
// El público solo puede llamarla para su solicitud en estado "subiendo" (una vez). El panel (sesión de administradora)
// puede llamarla con {resend:true} para reenviar el correo.
// El correo usa la API de Brevo. La clave se lee de los secretos de Supabase: BREVO_API_KEY (nunca está en el código).
// Si no existe, la solicitud se guarda igual y queda con el correo "pendiente".
import { createClient } from "npm:@supabase/supabase-js@2";
import { encodeBase64 } from "jsr:@std/encoding@1/base64";

const URL_ = Deno.env.get("SUPABASE_URL")!;
const SRV = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const ANON = Deno.env.get("SUPABASE_ANON_KEY")!;
const TO = "hondurassecreta@gmail.com";
const db = createClient(URL_, SRV, { auth: { persistSession: false } });
const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const out = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });
const esc = (s: unknown) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const ATTACH_MAX = 7 * 1024 * 1024; // bytes originales; en base64 quedan ~9,4 MB (Brevo acepta ~10 MB por correo)
const ATTACH_OK = /\.(jpe?g|png)$/i; // Brevo no acepta .heic ni .webp como adjunto: esas van como enlace
const PRICE = ["", "$", "$$", "$$$"];

type Photo = { path: string; size: number; mime: string; main: boolean };

async function photosOf(id: string): Promise<Photo[]> {
  const { data, error } = await db.storage.from("aliados").list(id, { limit: 20, sortBy: { column: "name", order: "asc" } });
  if (error) throw new Error("No se pudieron leer las fotos");
  return (data || []).filter((f) => f.id && /^(main|extra[1-4])\./.test(f.name)).map((f) => ({
    path: `${id}/${f.name}`, size: Number(f.metadata?.size || 0), mime: String(f.metadata?.mimetype || ""), main: f.name.startsWith("main."),
  })).sort((a, b) => Number(b.main) - Number(a.main) || a.path.localeCompare(b.path));
}

const mb = (n: number) => (n / 1048576).toFixed(1).replace(".", ",") + " MB";

async function sendMail(a: Record<string, any>, photos: Photo[], placeName: string) {
  const key = Deno.env.get("BREVO_API_KEY");
  if (!key) return { status: "pendiente", error: "Falta el secreto BREVO_API_KEY en Supabase" };
  const from = Deno.env.get("MAIL_FROM") || TO;
  // enlaces firmados (7 días) para todas las fotos, y adjuntos mientras quepan
  const links: { name: string; url: string; size: number; attached: boolean }[] = [];
  const attachment: { name: string; content: string }[] = [];
  let used = 0;
  for (const p of photos) {
    const fname = `${a.name.replace(/[^\p{L}\p{N}]+/gu, "_").slice(0, 40)}_${p.path.split("/")[1]}`;
    const { data: s } = await db.storage.from("aliados").createSignedUrl(p.path, 7 * 86400, { download: fname });
    let attached = false;
    if (ATTACH_OK.test(p.path) && used + p.size <= ATTACH_MAX) {
      const { data: blob } = await db.storage.from("aliados").download(p.path);
      if (blob) { attachment.push({ name: fname, content: encodeBase64(new Uint8Array(await blob.arrayBuffer())) }); used += p.size; attached = true; }
    }
    links.push({ name: fname, url: s?.signedUrl || "", size: p.size, attached });
  }
  const row = (k: string, v: unknown) => v === null || v === undefined || v === "" ? "" :
    `<tr><td style="padding:6px 10px;color:#5b6583;font-weight:bold;vertical-align:top;white-space:nowrap">${esc(k)}</td><td style="padding:6px 10px">${esc(v)}</td></tr>`;
  const plan = a.plan === "anual" ? "Anual · USD 200/año" : "Mensual · USD 20/mes";
  const html = `<div style="font-family:Arial,sans-serif;color:#14204a;max-width:640px">
<h2 style="color:#cb194e;margin:0 0 6px">Nueva solicitud de aliado: ${esc(a.name)}</h2>
<p style="margin:0 0 14px">${a.promo_free ? "🎁 Entra en la promo de 2 meses gratis (se une antes del 5 de enero de 2027)." : "Fuera del periodo de la promo de 2 meses gratis."}</p>
<table style="border-collapse:collapse;font-size:14px;width:100%">
${row("Negocio", a.name)}${row("Tipo", a.type)}${row("Destino", placeName)}${row("Descripción", a.descr)}
${row("WhatsApp", "+" + a.whatsapp)}${row("Teléfono", a.phone)}${row("Instagram", a.instagram ? "@" + a.instagram : "")}${row("Sitio web", a.website)}
${row("Precios", PRICE[a.price || 0])}${row("Promo para usuarios", a.promo)}${row("Parada del Pasaporte Secreto", a.passport ? "Sí" : "No")}
${row("Plan elegido", plan)}${row("Persona de contacto", a.contact_name)}${row("Correo", a.contact_email)}${row("Teléfono de contacto", a.contact_phone)}
${row("Idioma", a.lang === "en" ? "Inglés" : "Español")}${row("Enviado", new Date(a.created_at).toLocaleString("es-HN", { timeZone: "America/Tegucigalpa" }))}
</table>
<h3 style="margin:18px 0 6px">Fotos en calidad original (${photos.length})</h3>
<ul style="padding-left:18px;font-size:14px">${links.map((l) => `<li>${esc(l.name)} · ${mb(l.size)} · ${l.attached ? "adjunta · " : ""}<a href="${esc(l.url)}">descargar</a></li>`).join("")}</ul>
<p style="font-size:12px;color:#5b6583">Los enlaces de descarga vencen en 7 días. La solicitud completa está en el panel admin → Solicitudes de aliados.</p></div>`;
  const body: Record<string, unknown> = {
    sender: { name: "Honduras Secreta", email: from }, to: [{ email: TO, name: "Honduras Secreta" }],
    subject: `🤝 Nuevo aliado: ${a.name} (${a.type}, ${placeName})`, htmlContent: html,
  };
  if (a.contact_email) body.replyTo = { email: a.contact_email, name: a.contact_name };
  if (attachment.length) body.attachment = attachment;
  let r = await fetch("https://api.brevo.com/v3/smtp/email", { method: "POST", headers: { "api-key": key, "Content-Type": "application/json", accept: "application/json" }, body: JSON.stringify(body) });
  if (!r.ok && attachment.length) { // si el proveedor rechaza los adjuntos, se manda solo con enlaces
    delete body.attachment;
    body.htmlContent = html.replace(/adjunta · /g, "");
    r = await fetch("https://api.brevo.com/v3/smtp/email", { method: "POST", headers: { "api-key": key, "Content-Type": "application/json", accept: "application/json" }, body: JSON.stringify(body) });
  }
  if (!r.ok) return { status: "error", error: `Brevo ${r.status}: ${(await r.text()).slice(0, 300)}` };
  return { status: "enviado", error: null };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return out({ ok: true });
  if (req.method !== "POST") return out({ error: "Método no permitido" }, 405);
  let b: { id?: string; resend?: boolean } = {};
  try { b = await req.json(); } catch { return out({ error: "Datos no válidos" }, 400); }
  const id = String(b.id || "").toLowerCase();
  if (!UUID.test(id)) return out({ error: "Solicitud no válida" }, 400);

  // ¿lo pide una administradora desde el panel?
  let admin = false;
  const auth = req.headers.get("Authorization") || "";
  if (b.resend && /^Bearer\s+ey/.test(auth)) {
    const me = createClient(URL_, ANON, { global: { headers: { Authorization: auth } }, auth: { persistSession: false } });
    const { data } = await me.rpc("is_admin");
    admin = data === true;
    if (!admin) return out({ error: "Solo administradores" }, 403);
  }

  const { data: a } = await db.from("ally_applications").select("*").eq("id", id).maybeSingle();
  if (!a) return out({ error: "Solicitud no encontrada" }, 404);
  if (!admin && a.status !== "subiendo") return out({ error: "Esta solicitud ya fue enviada" }, 409);

  const photos = await photosOf(id);
  if (!photos.some((p) => p.main)) {
    if (!admin) return out({ error: "Falta la foto principal" }, 400);
  }
  const upd: Record<string, unknown> = { photos, updated_at: new Date().toISOString() };
  if (a.status === "subiendo") upd.status = "nuevo";
  // se marca primero como "nuevo" para que dos llamadas seguidas del público no manden dos correos
  if (!admin) {
    const { data: mine } = await db.from("ally_applications").update(upd).eq("id", id).eq("status", "subiendo").select("id");
    if (!mine || !mine.length) return out({ error: "Esta solicitud ya fue enviada" }, 409);
  } else await db.from("ally_applications").update(upd).eq("id", id);

  let placeName = a.place_other || "";
  if (a.place_id) { const { data: pl } = await db.from("places").select("name").eq("id", a.place_id).maybeSingle(); placeName = pl?.name || a.place_id; }

  let mail: { status: string; error: string | null };
  try { mail = await sendMail(a, photos, placeName); } catch (e) { mail = { status: "error", error: String((e as Error).message || e).slice(0, 300) }; }
  await db.from("ally_applications").update({ mail_status: mail.status, mail_error: mail.error, mail_sent_at: mail.status === "enviado" ? new Date().toISOString() : a.mail_sent_at }).eq("id", id);
  return out({ ok: true, photos: photos.length, mail: mail.status, ...(admin ? { mail_error: mail.error } : {}) });
});
