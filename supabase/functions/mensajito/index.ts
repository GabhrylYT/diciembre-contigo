import { createClient } from "jsr:@supabase/supabase-js@2";
import { CALS, CORS, enviar } from "../_shared/correo.ts";

const LARGO = 400;        // un mensajito, no una carta
const MAX_POR_DIA = 20;   // es un regalo, no un buzón público: evita abuso

const esc = (t: string) =>
  t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

// La ranura de los días 6 y 12: ella escribe algo y le llega por correo a quien firma.
Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });
  if (req.method !== "POST") return json({ error: "Método no permitido" }, 405);

  let cal = "", dia = 0, texto = "";
  try {
    const b = await req.json();
    cal = String(b.cal ?? "");
    dia = Number(b.dia) || 0;
    texto = String(b.texto ?? "").trim().slice(0, LARGO);
  } catch { /* cuerpo inválido */ }

  const c = CALS[cal];
  if (!c || dia < 1 || dia > 25) return json({ error: "Calendario no encontrado" }, 400);
  if (texto.length < 2) return json({ error: "Escríbeme algo primero" }, 400);

  const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const desde = new Date(Date.now() - 24 * 3600_000).toISOString();
  const { count } = await db.from("mensajes").select("*", { count: "exact", head: true }).eq("calendario", cal).gte("creado", desde);
  if ((count ?? 0) >= MAX_POR_DIA) return json({ error: "Ya mandaste bastantes por hoy 😅" }, 429);

  const { error } = await db.from("mensajes").insert({ calendario: cal, dia, texto });
  if (error) return json({ error: "No se pudo guardar" }, 500);

  const yo = Deno.env.get(c.gmail + "_USER") ?? Deno.env.get("GMAIL_USER")!;
  const rd = new Date(Date.now() - 4 * 3600_000);
  const p = (n: number) => String(n).padStart(2, "0");
  const hora = `${p(rd.getUTCDate())}/${p(rd.getUTCMonth() + 1)} a las ${p(rd.getUTCHours())}:${p(rd.getUTCMinutes())}`;
  const t = c.tema;
  try {
    await enviar(c, yo, {
      asunto: `💌 ${c.nombre} te mandó un mensajito (puertita ${dia})`,
      texto: `${c.nombre} te escribió desde la puertita ${dia}:\n\n${texto}\n\nEl ${hora} (hora de RD).`,
      html: `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:${t.bg};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="${t.bg}" style="background:${t.bg};"><tr><td align="center" style="padding:28px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:460px;">
<tr><td bgcolor="${t.card}" style="background:${t.card};border-radius:20px;border:2px solid ${t.borde};padding:28px 24px;" align="center">
  <div style="font:36px/1 Arial,sans-serif;">💌</div>
  <div style="color:${t.acc};font:italic 19px/1.3 Georgia,serif;margin:10px 0 0;">${c.nombre} te mandó un mensajito</div>
  <div style="color:${t.suave};font:13px/1 Arial,sans-serif;letter-spacing:2px;margin:8px 0 0;">DESDE LA PUERTITA ${dia}</div>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:20px 0 0;"><tr>
    <td bgcolor="${t.pillBg}" style="background:${t.pillBg};border-radius:16px;padding:18px 20px;color:${t.pillTx};font:19px/1.5 Georgia,serif;" align="left">${esc(texto).replace(/\n/g, "<br>")}</td>
  </tr></table>
  <p style="color:${t.suave};font:13px/1.4 Arial,sans-serif;margin:16px 0 0;">El ${hora}, hora de RD ${c.corazon}</p>
</td></tr></table></td></tr></table></body></html>`,
    });
  } catch (e) { console.error("mensajito", e); }

  return json({ ok: true });
});
