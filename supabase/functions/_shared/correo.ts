type Tema = { bg: string; card: string; borde: string; acc: string; num: string; pillBg: string; pillTx: string; btn: string; btnTx: string; suave: string; pie: string };
type Cal = { nombre: string; firma: string; corazon: string; pagina: string; gmail: string; credito?: boolean; tema: Tema; cambios?: Record<number, string>; especiales?: Record<number, { asunto: string; frase: string }> };

// Cada calendario: quién lo firma, su página, su color y de qué Gmail sale.
// gmail = prefijo de los secretos: <PREFIJO>_USER y <PREFIJO>_APP_PASSWORD.
// Si no existen los de Fraylin, sale desde el Gmail de Gabhryl.
export const CALS: Record<string, Cal> = {
  valerie: {
    nombre: "Valerie", firma: "Gabhryl", corazon: "💙", gmail: "GMAIL",
    pagina: "https://valerie-contigo.netlify.app/",
    tema: { bg: "#0a1633", card: "#16357a", borde: "#7cc4ff", acc: "#9fd4ff", num: "#ffffff", pillBg: "#eaf4ff", pillTx: "#16357a", btn: "#7cc4ff", btnTx: "#0a1633", suave: "#c3d4f2", pie: "#8aa3cc" },
  },
  breanyelys: {
    nombre: "Breanyelys", firma: "Fraylin", corazon: "💜", gmail: "GMAIL_FRAYLIN", credito: false, cambios: { 12: "razon" },
    especiales: { 16: { asunto: "🎂 ¡Feliz cumpleaños, mi amor! Tu puertita 16 es especial 💜", frase: "Hoy es tu cumple 🥳 y tu puertita de hoy es la más especial del mes. Ábrela ya 🎂🎈" } },
    pagina: "https://para-breanyelys.netlify.app/",
    tema: { bg: "#170b26", card: "#5b2386", borde: "#d9a6ff", acc: "#f0c3ff", num: "#ffffff", pillBg: "#f6ecff", pillTx: "#5b2386", btn: "#d9a6ff", btnTx: "#170b26", suave: "#dccbef", pie: "#a98fc4" },
  },
};

const ADELANTO: Record<string, { tag: string; frase: string }> = {
  carta:   { tag: "Una cartita 💌",   frase: "Hoy te escribí algo con todo mi corazoncito. Léelo despacito 🥹" },
  razon:   { tag: "Una razón 🥰",     frase: "Hoy hay una razón más por la que estoy loquito por ti 😍" },
  cupon:   { tag: "Un boleto 🎟️",    frase: "Hoy te toca un boleto de amor. Descárgalo y mándamelo pa' canjearlo 😘" },
  cancion: { tag: "Una canción 🎶",   frase: "Hoy te dejé una canción. Ponte los audífonos y piensa en mí 🎧" },
  foto:    { tag: "Un recuerdo 📸",   frase: "Hoy hay una fotito esperándote 🥺📸" },
  trivia:  { tag: "Una pregunta 🧐",  frase: "Hoy te toca contestar algo… y más te vale acertar 😏" },
  reto:    { tag: "Un reto 💪",       frase: "Hoy te tengo un retito bien cursi. ¿Te atreves? 😜" },
  pista:   { tag: "Una pista 🕵️‍♀️", frase: "Hoy hay una pista de tu regalo de Navidad 👀🎁" },
};
const TIPOS = ["carta","razon","cupon","cancion","trivia","foto","reto","razon","cupon","carta","pista","cancion",
               "reto","trivia","cupon","foto","razon","pista","cupon","carta","cancion","reto","pista","carta","cupon"];
const tipoDelDia = (c: Cal, d: number) => ADELANTO[c.cambios?.[d] ?? TIPOS[d - 1]] ?? ADELANTO.carta;

function marco(c: Cal, contenido: string, preheader: string) {
  const t = c.tema;
  return `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark light"></head>
<body style="margin:0;padding:0;background:${t.bg};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0">${preheader}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="${t.bg}" style="background:${t.bg};">
<tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;">
<tr><td align="center" style="font:20px/1 Arial,sans-serif;letter-spacing:4px;padding-bottom:4px;">
  <span style="color:#ff6b6b">●</span><span style="color:#ffd77a">●</span><span style="color:${t.borde}">●</span><span style="color:#7be0a5">●</span><span style="color:#ff6b6b">●</span><span style="color:#ffd77a">●</span><span style="color:${t.borde}">●</span><span style="color:#7be0a5">●</span><span style="color:#ff6b6b">●</span>
</td></tr>
<tr><td align="center" style="color:${t.suave};font:14px/1 Georgia,serif;letter-spacing:8px;padding:6px 0 14px;">❄ ✦ 🎄 ✦ ❄</td></tr>
${contenido}
<tr><td align="center" style="color:${t.pie};font:13px/1.5 Arial,sans-serif;padding-top:20px;">${c.credito === false ? "Diciembre contigo" : `Hecho con cariño por ${c.firma} · Diciembre contigo`}</td></tr>
</table></td></tr></table></body></html>`;
}

const boton = (c: Cal, txt: string) => `<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 auto;"><tr>
    <td bgcolor="${c.tema.btn}" style="background:${c.tema.btn};border-radius:14px;">
      <a href="${c.pagina}" style="display:inline-block;padding:16px 30px;color:${c.tema.btnTx};font:bold 17px/1 Arial,sans-serif;text-decoration:none;">${txt}</a>
    </td></tr></table>`;

// ---------- utilidades de correo (MIME a mano: denomailer armaba mal las cabeceras) ----------
const ENC = new TextEncoder();
const DEC = new TextDecoder();
function b64(txt: string) {
  const bytes = ENC.encode(txt);
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin);
}
const trozos = (txt: string) => (b64(txt).match(/.{1,76}/g) ?? [""]).join("\r\n");
const cabecera = (txt: string) => /^[ -~]*$/.test(txt) ? txt : `=?UTF-8?B?${b64(txt)}?=`;

export function correoDelDia(c: Cal, dia: number) {
  const esp = c.especiales?.[dia], a = esp ? { tag: "Tu cumpleaños 🎂", frase: esp.frase } : tipoDelDia(c, dia), t = c.tema, nochebuena = dia === 24, navidad = dia === 25;
  const html = marco(c, `
<tr><td bgcolor="${t.card}" style="background:${t.card};border-radius:22px;border:2px solid ${t.borde};padding:30px 26px;" align="center">
  <div style="color:${t.acc};font:italic 20px/1.2 Georgia,serif;">${c.nombre}, tu puertita de hoy ${c.corazon}</div>
  <div style="color:${t.num};font:bold 96px/1 Georgia,serif;margin:10px 0 2px;">${dia}</div>
  <div style="color:${t.suave};font:15px/1 Arial,sans-serif;letter-spacing:2px;">DE DICIEMBRE</div>
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin:22px auto 0;"><tr>
    <td bgcolor="${t.pillBg}" style="background:${t.pillBg};border-radius:99px;padding:6px 16px;color:${t.pillTx};font:bold 14px/1 Arial,sans-serif;">${a.tag}</td>
  </tr></table>
  <p style="color:#ffffff;font:19px/1.45 Georgia,serif;margin:18px 0 26px;">${navidad ? `¡Feliz Navidad, mi amor! 🎄 Llegó la última puertita y es la más especial de todas ${c.corazon}✨` : nochebuena ? `¡Feliz Nochebuena! 🎄 Hoy te toca abrir tu regalito… y mañana queda la última puertita 👀${c.corazon}` : a.frase}</p>
  ${boton(c, "🎁 &nbsp;Abrir mi puertita")}
  <p style="color:${t.acc};font:italic 16px/1.4 Georgia,serif;margin:26px 0 0;">Ábrela antes de dormir y sueña conmigo 😴💭<br>Te quiero muchísimo ${c.corazon} — ${c.firma}</p>
</td></tr>`, `${a.tag} te espera en la puertita ${dia} 🎁`);
  const asunto = esp ? esp.asunto : navidad ? `🎄 ¡Feliz Navidad! Tu última puertita te espera ${c.corazon}` : nochebuena ? `🎄 Puertita 24: feliz Nochebuena, mi amor ${c.corazon}` : `🎁 Puertita ${dia}: ${a.tag.toLowerCase()} te espera ${c.corazon}`;
  const texto = `${c.nombre}, tu puertita ${dia} de diciembre te espera. ${a.frase}\nÁbrela aquí: ${c.pagina}\n— ${c.firma}`;
  return { asunto, html, texto };
}

export function correoBienvenida(c: Cal) {
  const t = c.tema;
  const html = marco(c, `
<tr><td bgcolor="${t.card}" style="background:${t.card};border-radius:22px;border:2px solid ${t.borde};padding:32px 26px;" align="center">
  <div style="font:44px/1 Arial,sans-serif;">💌</div>
  <div style="color:#ffffff;font:bold 30px/1.15 Georgia,serif;margin:14px 0 10px;">¡Listo, ${c.nombre}! ${c.corazon}</div>
  <p style="color:#ffffff;font:18px/1.5 Georgia,serif;margin:0 0 24px;">Desde ahora, cada noche a las <b style="color:${t.acc};">11:50 PM</b> te va a llegar un correíto mío pa' que no se te pase ninguna puertita 🥰<br>Del 1 al 25 de diciembre. Ni un día menos, porque ni un día dejo de pensar en ti ✨</p>
  ${boton(c, "Ver mi calendario")}
  <p style="color:${t.acc};font:italic 16px/1.4 Georgia,serif;margin:24px 0 0;">Con todo mi amor ${c.corazon} — ${c.firma}</p>
</td></tr>`, "Cada noche a las 11:50 PM te aviso cuando tu puertita esté lista");
  return { asunto: `💌 ¡Listo, mi amor! Tus avisos están activados ${c.corazon}`, html,
           texto: `¡Listo, ${c.nombre}! Cada noche a las 11:50 PM te llegará un aviso de tu puertita. ${c.pagina}\n— ${c.firma}` };
}

export async function enviar(c: Cal, para: string, m: { asunto: string; html: string; texto: string }) {
  const user = Deno.env.get(c.gmail + "_USER") ?? Deno.env.get("GMAIL_USER")!;
  const pass = Deno.env.get(c.gmail + "_APP_PASSWORD") ?? Deno.env.get("GMAIL_APP_PASSWORD")!;
  const lim = "dic" + crypto.randomUUID().replace(/-/g, "");
  const mensaje = [
    `From: ${cabecera(c.firma + " ❤️")} <${user}>`,
    `To: <${para}>`,
    `Subject: ${cabecera(m.asunto)}`,
    `Date: ${new Date().toUTCString()}`,
    `Message-ID: <${crypto.randomUUID()}@${user.split("@")[1] ?? "gmail.com"}>`,
    "MIME-Version: 1.0",
    `Content-Type: multipart/alternative; boundary="${lim}"`,
    "",
    `--${lim}`,
    'Content-Type: text/plain; charset="utf-8"',
    "Content-Transfer-Encoding: base64",
    "",
    trozos(m.texto),
    `--${lim}`,
    'Content-Type: text/html; charset="utf-8"',
    "Content-Transfer-Encoding: base64",
    "",
    trozos(m.html),
    `--${lim}--`,
  ].join("\r\n");
  await porSmtp(user, pass, para, mensaje);
}

// Cliente SMTP mínimo sobre TLS: Gmail en el puerto 465.
async function porSmtp(user: string, pass: string, para: string, mensaje: string) {
  const conn = await Deno.connectTls({ hostname: "smtp.gmail.com", port: 465 });
  const buf = new Uint8Array(65536);
  let resto = "";
  const leer = async () => {
    for (;;) {
      const m = resto.match(/^(?:\d{3}-[^\n]*\n)*(\d{3}) [^\n]*\n/);
      if (m) { resto = resto.slice(m[0].length); return { codigo: Number(m[1]), texto: m[0].trim() }; }
      const n = await conn.read(buf);
      if (n === null) throw new Error("SMTP: la conexión se cerró");
      resto += DEC.decode(buf.subarray(0, n));
    }
  };
  const decir = async (linea: string, esperado: number, etiqueta = linea.split(" ")[0]) => {
    await conn.write(ENC.encode(linea + "\r\n"));
    const r = await leer();
    if (r.codigo !== esperado) throw new Error(`SMTP ${etiqueta}: ${r.texto}`);
    return r;
  };
  try {
    const saludo = await leer();
    if (saludo.codigo !== 220) throw new Error(`SMTP saludo: ${saludo.texto}`);
    await decir("EHLO diciembre-contigo", 250);
    await decir("AUTH LOGIN", 334);
    await decir(b64(user), 334, "usuario");
    await decir(b64(pass), 235, "contraseña");
    await decir(`MAIL FROM:<${user}>`, 250);
    await decir(`RCPT TO:<${para}>`, 250);
    await decir("DATA", 354);
    await conn.write(ENC.encode(mensaje + "\r\n.\r\n"));
    const fin = await leer();
    if (fin.codigo !== 250) throw new Error(`SMTP envío: ${fin.texto}`);
    try { await decir("QUIT", 221); } catch { /* da igual */ }
  } finally {
    try { conn.close(); } catch { /* ya estaba cerrada */ }
  }
}

export const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "content-type, authorization, apikey, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
