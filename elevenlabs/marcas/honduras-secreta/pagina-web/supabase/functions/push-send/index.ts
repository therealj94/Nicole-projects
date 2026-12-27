// Honduras Secreta · envía los avisos push de "Mi Colmillín".
// - mode "auto": lo llama el horario (pg_cron) con la cabecera x-cron-key. Solo avisa a quien de verdad le falta algo.
// - mode "queue": lo llama la base de datos (push_flush) al momento, con la misma cabecera x-cron-key. Manda los avisos
//   guardados en push_queue (boleto ganado por referidos, recordatorio de un amigo). El modo "auto" también vacía la cola.
// - mode "manual": lo llama el panel con la sesión de una administradora; manda un aviso a todos los suscritos.
// Las claves VAPID y la llave del horario se leen de Supabase Vault con la llave de servicio (nunca están en el código).
import webpush from "npm:web-push@3.6.7";
import { createClient } from "npm:@supabase/supabase-js@2";

const URL_ = Deno.env.get("SUPABASE_URL")!;
const SRV = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const ANON = Deno.env.get("SUPABASE_ANON_KEY")!;
const db = createClient(URL_, SRV, { auth: { persistSession: false } });
const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-cron-key", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const out = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });

const MSG: Record<string, { es: [string, string]; en: [string, string] }> = {
  hambre: { es: ["Colmillín tiene hambre 🍽️", "¿Me das una baleada? Mi pancita hace ruidos…"], en: ["Colmillín is hungry 🍽️", "Can I have a baleada? My tummy is rumbling…"] },
  bano: { es: ["¡Hora del baño! 🛁", "Tengo las plumas despeinadas. ¿Me ayudas con burbujas?"], en: ["Bath time! 🛁", "My feathers are a mess. Can you help me with bubbles?"] },
  extrano: { es: ["Te extraño… 🥺", "Guardé un abrazo solo para ti. ¿Vienes a verme?"], en: ["I miss you… 🥺", "I saved a hug just for you. Will you come see me?"] },
  jugar: { es: ["Colmillín está aburrido 🎾", "¿Jugamos un ratito? ¡Prometo no hacer trampa!"], en: ["Colmillín is bored 🎾", "Shall we play for a bit? I promise not to cheat!"] },
  misiones: { es: ["¡Te faltan {n} misiones hoy! 📋", "Cúmplelas antes de dormir y abre el cofre del día."], en: ["You have {n} missions left today! 📋", "Finish them before bedtime and open the daily chest."] },
  record: { es: ["¡Alguien superó tu récord! 😱", "Te sacaron del top 10 de Vuelo de Colmillín. ¿Lo recuperas?"], en: ["Someone beat your record! 😱", "You were pushed out of the Colmillín Flight top 10. Win it back?"] },
  caja: { es: ["Tu caja misteriosa está lista 🎁", "Por cuidarme tantos días seguidos tienes una caja gratis."], en: ["Your mystery box is ready 🎁", "For taking care of me so many days in a row, you get a free box."] },
};

let keysReady = false;
let cronKey = "";
async function keys() {
  if (keysReady) return;
  const { data, error } = await db.rpc("push_keys");
  if (error || !data) throw new Error("Sin claves VAPID");
  webpush.setVapidDetails("mailto:hola@hondurassecreta.online", data.public, data.private);
  cronKey = data.cron; keysReady = true;
}

async function send(sub: { id: number; endpoint: string; p256dh: string; auth: string }, payload: unknown) {
  try {
    await webpush.sendNotification({ endpoint: sub.endpoint, keys: { p256dh: sub.p256dh, auth: sub.auth } }, JSON.stringify(payload), { TTL: 6 * 3600, urgency: "normal" });
    return true;
  } catch (e) {
    const code = (e as { statusCode?: number }).statusCode;
    if (code === 404 || code === 410) await db.from("push_subs").delete().eq("id", sub.id); // suscripción vencida
    return false;
  }
}

// Avisos en cola (push_queue): cada fila va a todas las suscripciones activas de esa persona, en su idioma
async function flushQueue() {
  const { data: q } = await db.from("push_queue").select("id,user_id,kind,t_es,b_es,t_en,b_en,url")
    .is("sent_at", null).gte("created_at", new Date(Date.now() - 2 * 864e5).toISOString()).order("created_at").limit(200);
  let ok = 0;
  for (const m of q || []) {
    // se marca primero para que dos llamadas seguidas no manden el mismo aviso dos veces
    const { data: mine } = await db.from("push_queue").update({ sent_at: new Date().toISOString() }).eq("id", m.id).is("sent_at", null).select("id");
    if (!mine || !mine.length) continue;
    const { data: subs } = await db.from("push_subs").select("id,endpoint,p256dh,auth,lang").eq("user_id", m.user_id).eq("enabled", true).limit(10);
    let sent = false;
    for (const s of subs || []) {
      const en = s.lang === "en";
      if (await send(s, { title: en ? m.t_en : m.t_es, body: (en ? m.b_en : m.b_es) || "", url: /^(\.\/|#)/.test(m.url || "") ? m.url : "./#juegos", tag: "hs-" + m.kind + "-" + m.id })) sent = true;
    }
    await db.from("push_queue").update({ ok: sent }).eq("id", m.id);
    await db.from("push_log").insert({ user_id: m.user_id, kind: m.kind, title: m.t_es, ok: sent });
    if (sent) ok++;
  }
  return ok;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return out({ ok: true });
  if (req.method !== "POST") return out({ error: "POST" }, 405);
  try {
    await keys();
    const body = await req.json().catch(() => ({}));
    if (body.mode === "queue") {
      if (!cronKey || req.headers.get("x-cron-key") !== cronKey) return out({ error: "no autorizado" }, 401);
      return out({ ok: true, queued: await flushQueue() });
    }
    if (body.mode === "auto") {
      if (!cronKey || req.headers.get("x-cron-key") !== cronKey) return out({ error: "no autorizado" }, 401);
      const queued = await flushQueue().catch(() => 0);
      const { data: list, error } = await db.rpc("push_candidates");
      if (error) throw error;
      const done = new Set<string>(); let ok = 0;
      for (const c of list || []) {
        const m = MSG[c.kind]; if (!m) continue;
        const [t0, text] = m[c.lang === "en" ? "en" : "es"];
        const nn = Number(c.n) || 0, title = nn === 1 ? t0.replace("{n} misiones", "1 misión").replace("{n} missions", "1 mission") : t0.replace("{n}", String(nn));
        const sent = await send({ id: c.sub_id, endpoint: c.endpoint, p256dh: c.p256dh, auth: c.auth }, { title, body: text, url: c.kind === "record" ? "./#juegos" : "./#colmillin", tag: "pet-" + c.kind });
        if (sent) ok++;
        if (!done.has(c.user_id)) { done.add(c.user_id); await db.from("push_log").insert({ user_id: c.user_id, kind: c.kind, title, ok: sent }); }
      }
      return out({ ok: true, sent: ok, users: done.size, queued });
    }
    if (body.mode === "manual") {
      const auth = req.headers.get("authorization") || "";
      const me = createClient(URL_, ANON, { global: { headers: { Authorization: auth } }, auth: { persistSession: false } });
      const { data: adm } = await me.rpc("is_admin");
      if (adm !== true) return out({ error: "Solo administradores" }, 403);
      const title = String(body.title || "").slice(0, 80).trim(), text = String(body.body || "").slice(0, 160).trim();
      if (!title) return out({ error: "Falta el título" }, 400);
      const url = /^(\.\/|#|https:\/\/hondurassecreta\.online)/.test(body.url || "") ? body.url : "./#colmillin";
      const { data: subs } = await db.from("push_subs").select("id,user_id,endpoint,p256dh,auth").eq("enabled", true).limit(5000);
      let ok = 0; const users = new Set<string>();
      for (const s of subs || []) { if (await send(s, { title, body: text, url, tag: "hs-manual" })) ok++; users.add(s.user_id); }
      await db.from("push_log").insert({ user_id: null, kind: "manual", title, ok: ok > 0 });
      return out({ ok: true, sent: ok, users: users.size });
    }
    return out({ error: "modo no válido" }, 400);
  } catch (e) {
    return out({ error: String((e as Error).message || e) }, 500);
  }
});
