import { createClient } from "jsr:@supabase/supabase-js@2";
import { CALS, CORS, enviar } from "../_shared/correo.ts";

// La página avisa en silencio la primera vez que se abre cada puertita.
// Solo guarda el calendario y el número del día: nada del teléfono ni de dónde está.
// La llave primaria (calendario, dia) hace que el correo salga una sola vez por puertita.
Deno.serve(async (req) => {
  const ok = () => new Response(JSON.stringify({ ok: true }), { headers: { ...CORS, "Content-Type": "application/json" } });
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return ok();

  let cal = "", dia = 0;
  try { const b = await req.json(); cal = String(b.cal ?? ""); dia = Number(b.dia) || 0; } catch { /* cuerpo inválido */ }
  const c = CALS[cal];
  if (!c || dia < 1 || dia > 25) return ok();

  const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const { error } = await db.from("aperturas").insert({ calendario: cal, dia });
  if (error) return ok(); // ya se había abierto: no se avisa dos veces

  const yo = Deno.env.get(c.gmail + "_USER") ?? Deno.env.get("GMAIL_USER")!;
  const rd = new Date(Date.now() - 4 * 3600_000);
  const hora = `${String(rd.getUTCDate()).padStart(2, "0")}/${String(rd.getUTCMonth() + 1).padStart(2, "0")} a las ${String(rd.getUTCHours()).padStart(2, "0")}:${String(rd.getUTCMinutes()).padStart(2, "0")}`;
  const t = c.tema;
  try {
    await enviar(c, yo, {
      asunto: `${c.corazon} ${c.nombre} abrió la puertita ${dia}`,
      texto: `${c.nombre} abrió la puertita ${dia}.\nEl ${hora} (hora de RD).`,
      html: `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:${t.bg};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="${t.bg}" style="background:${t.bg};"><tr><td align="center" style="padding:28px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:420px;">
<tr><td bgcolor="${t.card}" style="background:${t.card};border-radius:20px;border:2px solid ${t.borde};padding:28px 24px;" align="center">
  <div style="font:36px/1 Arial,sans-serif;">👀</div>
  <div style="color:${t.acc};font:italic 18px/1.3 Georgia,serif;margin:10px 0 0;">${c.nombre} acaba de abrir</div>
  <div style="color:${t.num};font:bold 72px/1 Georgia,serif;margin:4px 0 2px;">${dia}</div>
  <div style="color:${t.suave};font:14px/1 Arial,sans-serif;letter-spacing:2px;">LA PUERTITA</div>
  <p style="color:#ffffff;font:16px/1.5 Georgia,serif;margin:18px 0 0;">El ${hora}, hora de RD ${c.corazon}</p>
</td></tr></table></td></tr></table></body></html>`,
    });
  } catch (e) { console.error("aviso", e); }
  return ok();
});
