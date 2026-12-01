import { createClient } from "jsr:@supabase/supabase-js@2";
import { CALS, CORS, correoBienvenida, enviar } from "../_shared/correo.ts";

const MAX_POR_CALENDARIO = 3; // es un regalo, no un newsletter: evita abuso

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });
  if (req.method !== "POST") return json({ error: "Método no permitido" }, 405);

  let email = "", cal = "";
  try { const b = await req.json(); email = String(b.email ?? "").trim().toLowerCase(); cal = String(b.cal ?? ""); } catch { /* cuerpo inválido */ }
  const c = CALS[cal];
  if (!c) return json({ error: "Calendario no encontrado" }, 400);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.length > 200) return json({ error: "Ese correo no se ve bien" }, 400);

  const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const { data: ya } = await db.from("suscriptores").select("email").match({ email, calendario: cal }).maybeSingle();
  if (ya) return json({ ok: true, ya: true });

  const { count } = await db.from("suscriptores").select("*", { count: "exact", head: true }).eq("calendario", cal);
  if ((count ?? 0) >= MAX_POR_CALENDARIO) return json({ error: "Ya no se aceptan más correos" }, 403);

  const { error } = await db.from("suscriptores").insert({ email, calendario: cal });
  if (error) return json({ error: "No se pudo guardar" }, 500);

  try { await enviar(c, email, correoBienvenida(c)); } catch (e) { console.error("bienvenida", e); }
  return json({ ok: true });
});
