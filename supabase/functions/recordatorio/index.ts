import { createClient } from "jsr:@supabase/supabase-js@2";
import { CALS, correoDelDia, correoBienvenida, enviar } from "../_shared/correo.ts";

// Lo llama pg_cron a las 03:50 UTC = 11:50 PM en República Dominicana (UTC-4, sin horario de verano).
// Idempotente: la tabla "envios" evita mandar dos veces el mismo día al mismo correo.
// Prueba: POST {"prueba": 5, "cal": "valerie"} manda el correo del día 5 solo al Gmail que lo envía.
//         POST {"prueba": "bienvenida", "cal": "breanyelys"} manda el de bienvenida.
Deno.serve(async (req) => {
  const body = await req.json().catch(() => ({}));

  if (body?.prueba !== undefined) {
    const c = CALS[body.cal] ?? CALS.valerie;
    const yo = Deno.env.get(c.gmail + "_USER") ?? Deno.env.get("GMAIL_USER")!;
    const d = body.prueba === "bienvenida" ? 0 : Math.min(25, Math.max(1, Number(body.prueba) || 1));
    await enviar(c, yo, d === 0 ? correoBienvenida(c) : correoDelDia(c, d));
    return Response.json({ ok: true, prueba: d, a: yo });
  }

  const rd = new Date(Date.now() - 4 * 3600_000); // hora de RD
  const dia = rd.getUTCDate();
  if (rd.getUTCMonth() !== 11 || dia > 25) return Response.json({ ok: true, nada: "fuera de temporada" });

  const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const { data: subs } = await db.from("suscriptores").select("email, calendario");
  let enviados = 0;
  for (const { email, calendario } of subs ?? []) {
    const c = CALS[calendario];
    if (!c) continue;
    const { error } = await db.from("envios").insert({ dia, email, calendario });
    if (error) continue; // ya se le mandó hoy
    try { await enviar(c, email, correoDelDia(c, dia)); enviados++; }
    catch (e) { console.error("envio", email, e); await db.from("envios").delete().match({ dia, email, calendario }); }
  }
  return Response.json({ ok: true, dia, enviados });
});
