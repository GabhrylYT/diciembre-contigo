import os
import json, subprocess, pathlib, re

B = pathlib.Path(__file__).resolve().parent
RAIZ = B.parent
OUT = RAIZ / "docs"
SIMDIR = RAIZ / "simulacion"
API = "https://msgvzmymquifmyjyaozl.supabase.co/functions/v1/suscribir"

TEMAS = {
 "azul": {"bg":"#0a1633","bg2":"#173170","ink":"#f2f7ff","soft":"#c3d4f2","acc":"#7cc4ff","oro":"#ffd77a",
          "tab1":"#1f4aa8","tab2":"#0f2560",
          "d0":"#2f6fe0","t0":"#ffffff","d1":"#0f2d6b","t1":"#cfe6ff","d2":"#eaf4ff","t2":"#16357a",
          "d3":"#7cc4ff","t3":"#0a1633","d5":"#163a7a","t5":"#ffd77a",
          "in1":"#e6f3ff","in2":"#7cc4ff","inic":"#16357a",
          "cb":"#f5f9ff","cink":"#0f1d3a","cv":"#1d4fb8",
          "l1":"#7cc4ff","l2":"#ffffff","l3":"#ffd77a","l4":"#ff6b8b"},
 "morado": {"bg":"#170b26","bg2":"#341a55","ink":"#fbf3ff","soft":"#dccbef","acc":"#d9a6ff","oro":"#ffd77a",
          "tab1":"#6a2a9c","tab2":"#3a145a",
          "d0":"#8e3fd1","t0":"#ffffff","d1":"#3d1766","t1":"#ecd9ff","d2":"#f6ecff","t2":"#5b2386",
          "d3":"#d9a6ff","t3":"#2a1446","d5":"#4a1d7a","t5":"#ffd77a",
          "in1":"#fbefff","in2":"#d9a6ff","inic":"#5b2386",
          "cb":"#fcf7ff","cink":"#241433","cv":"#7a2bb8",
          "l1":"#d9a6ff","l2":"#ff7ad9","l3":"#ffd77a","l4":"#ffffff"},
}

from textos import VALERIE, BREANYELYS, SUB

CFGS = [
 {"id":"valerie","nombre":"Valerie","firma":"Gabhryl","credito":True,"anio":2026,"corazon":"💙","sub":SUB["valerie"],"tema":TEMAS["azul"],"dias":VALERIE},
 {"id":"breanyelys","nombre":"Breanyelys","firma":"Fraylin","credito":False,"anio":2026,"corazon":"💜","sub":SUB["breanyelys"],"tema":TEMAS["morado"],"dias":BREANYELYS},
]

def js(o): return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")

def config_editable(c):
    filas = ",\n  ".join(js(d) for d in c["dias"])
    return f"""/* ============================================================
   EDITA AQUÍ ✍️  — todo lo personal está en este bloque
   tipos: carta · razon · cupon · cancion · foto · trivia · reto · pista
   - cancion: pon el link de Spotify/YouTube en "link" (que empiece con https://)
   - foto: pon la ruta de la imagen en "foto" (ej. "fotos/dia6.jpg")
   - trivia: "opciones" y el número de la correcta en "correcta" (empieza en 0)
   ============================================================ */
const CONFIG = {{
 id: {js(c["id"])},          // no lo cambies: conecta con los correos
 nombre: {js(c["nombre"])},
 firma: {js(c["firma"])},
 credito: {js(c["credito"])},   // false = el pie no dice quién lo hizo
 corazon: {js(c["corazon"])},
 sub: {js(c["sub"])},
 anio: {c["anio"]},
 tema: {js(c["tema"])},
 dias: [
  {filas}
 ]
}};
/* ====================== fin de lo editable ====================== */
const CFGS = [CONFIG];
const API = {js(API)};
const SIM = false;"""

tpl = (B / "plantilla.html").read_text()

def pagina(c):
    h = tpl.replace("__TITULO__", "Diciembre contigo · " + c["nombre"])
    for k in ["__SIMCSS__", "__SIMUI__", "__SIMCORREO__", "__SIMJS__"]: h = h.replace(k, "")
    return h.replace("__CONFIG__", config_editable(c))

for c in CFGS:
    d = OUT / c["id"]; d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(pagina(c))
# raíz del sitio: no lleva a ningún lado (cada una tiene su link)
(OUT / "index.html").write_text('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Diciembre contigo</title></head><body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#0a1633;color:#f2f7ff;font:18px system-ui">🎄</body></html>')

# ---------- correos para la simulación ----------
src = (RAIZ / "supabase/functions/_shared/correo.ts").read_text()
src = "\n".join(l for l in src.splitlines() if "denomailer" not in l)
src = src[:src.index("export async function enviar")]
src += "\nconst out:any={};for(const id in CALS){const c=CALS[id];out[id]={bienvenida:correoBienvenida(c),dias:{}};for(let d=1;d<=25;d++)out[id].dias[d]=correoDelDia(c,d)}\nconsole.log(JSON.stringify(out));\n"
(B / ".correo_sim.ts").write_text(src)
NPX = "npx.cmd" if os.name == "nt" else "npx"
subprocess.run([NPX,"-y","esbuild",str(B/".correo_sim.ts"),"--format=esm","--outfile="+str(B/".correo_sim.mjs"),"--log-level=warning"],check=True)
CORREOS = json.loads(subprocess.run(["node",str(B/".correo_sim.mjs")],capture_output=True,text=True,check=True).stdout)

SIMCSS = """
.sim{position:sticky;top:0;z-index:15;background:rgba(5,10,24,.86);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border-bottom:1px solid rgba(255,255,255,.18);padding:10px max(4vw,12px)}
.sim-in{max-width:980px;margin:0 auto;display:flex;align-items:center;gap:8px 12px;flex-wrap:wrap}
.sim-tag{background:var(--acc);color:#111;font-weight:700;font-size:13px;border-radius:99px;padding:4px 10px}
.quien{display:flex;gap:6px}
.quien button{-webkit-appearance:none;appearance:none;font:inherit;min-height:40px;padding:0 14px;border-radius:99px;border:1px solid rgba(255,255,255,.25);background:transparent;color:#fff;cursor:pointer;font-weight:500}
.quien button[aria-pressed=true]{background:#fff;color:#111;border-color:#fff}
.sim-ctl{display:flex;align-items:center;gap:8px;flex:1 1 260px}
.sim input[type=range]{flex:1;accent-color:var(--oro);height:44px}
.sim-b{-webkit-appearance:none;appearance:none;border:0;font:inherit;width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:rgba(255,255,255,.12);color:#fff;font-size:24px;cursor:pointer}
.sim-b:focus-visible,.quien button:focus-visible{outline:3px solid var(--oro)}
#simLab{font:700 18px/1.2 Fraunces,Georgia,serif;color:var(--oro);white-space:nowrap}
.correo-sec{position:relative;z-index:1;max-width:620px;margin:0 auto;padding:8px max(4vw,14px) 56px}
.correo-sec h2{font:700 clamp(26px,5vw,34px)/1.1 Fraunces,Georgia,serif;margin:0 0 14px;text-align:center}
.tabs{display:flex;gap:6px;justify-content:center;margin-bottom:14px;flex-wrap:wrap}
.tab{-webkit-appearance:none;appearance:none;font:inherit;background:none;color:var(--ink);min-height:44px;padding:0 16px;border-radius:99px;border:1px solid rgba(255,255,255,.25);cursor:pointer;font-weight:500}
.tab[aria-selected=true]{background:var(--oro);color:#2a1a05;border-color:var(--oro)}
.inbox{background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 30px 60px -20px rgba(0,0,0,.7);border:8px solid #1b1b1b}
.fila-mail{display:flex;gap:12px;align-items:center;padding:14px 16px;border-bottom:1px solid #e6e6e6;color:#202124;font-size:14px}
.av{width:40px;height:40px;border-radius:50%;background:var(--cv);color:#fff;display:grid;place-items:center;font-weight:700;flex:none}
.meta{flex:1;display:grid}.meta span{color:#444;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fila-mail time{color:#666;font-size:13px;white-space:nowrap}
.mail{overflow-x:auto}.mail a{pointer-events:none}.mail table{max-width:100%}
.sin{margin:0;padding:40px 20px;text-align:center;color:#555;background:#f6f6f6}
@media(max-width:600px){.sim{padding-block:8px}.quien button{min-height:36px;padding:0 12px}}
"""
SIMUI = """<div class="sim" role="region" aria-label="Controles de simulación">
  <div class="sim-in">
    <span class="sim-tag">Simulación</span>
    <div class="quien" id="quien">__QUIEN__</div>
    <strong id="simLab"></strong>
    <div class="sim-ctl"><button class="sim-b" id="simPrev" aria-label="Día anterior">‹</button>
    <input type="range" id="simDia" min="0" max="25" value="10" aria-label="Fecha simulada">
    <button class="sim-b" id="simNext" aria-label="Día siguiente">›</button></div>
  </div>
</div>"""
SIMCORREO = """<section class="correo-sec" aria-labelledby="ctit">
  <h2 id="ctit">Así le llega el correo</h2>
  <div class="tabs" role="tablist"><button class="tab" role="tab" data-t="noche">Aviso de las 11:50 PM</button><button class="tab" role="tab" data-t="bienvenida">Bienvenida</button></div>
  <div class="inbox">
    <div class="fila-mail"><div class="av" id="mAv">G</div><div class="meta"><b id="mDe"></b><span id="mAsunto"></span></div><time id="mHora"></time></div>
    <div id="mFrame" class="mail" aria-label="Vista previa del correo"></div>
    <p class="sin" id="mSin" hidden></p>
  </div>
</section>"""
SIMJS = """
// ===== Simulación =====
const CORREOS=%s;
const sl=$("simDia"),lab=$("simLab"),fr=$("mFrame"),sin=$("mSin");
let simD=10,pest="noche";
function mostrarCorreo(t){
  pest=t;for(const b of document.querySelectorAll(".tab"))b.setAttribute("aria-selected",b.dataset.t===t);
  const K=CORREOS[C.id];let c=null;
  $("mDe").textContent=C.firma+" ❤️";$("mAv").textContent=C.firma[0];
  if(t==="bienvenida"){c=K.bienvenida;$("mHora").textContent="Al suscribirse"}
  else if(simD>=1&&simD<=25){c=K.dias[simD];$("mHora").textContent=simD+" dic · 11:50 PM"}
  if(c){fr.hidden=false;sin.hidden=true;$("mAsunto").textContent=c.asunto;fr.innerHTML=new DOMParser().parseFromString(c.html,"text/html").body.innerHTML}
  else{fr.hidden=true;sin.hidden=false;$("mAsunto").textContent="—";$("mHora").textContent="";
    sin.textContent="Hoy todavía no sale aviso. El primero llega el 1 de diciembre a las 11:50 PM. Mira la pestaña Bienvenida pa' ver el correo que le llega al poner su correo."}
}
window.verBienvenida=()=>mostrarCorreo("bienvenida");
function simular(d){
  simD=d;sl.value=d;
  hoy=d===0?new Date(C.anio,10,30,21,0):new Date(C.anio,11,d,21,0);
  vistos=[];for(let i=1;i<d;i++)vistos.push(i);
  pintar();
  lab.textContent=d===0?"30 de noviembre":d+" de diciembre";
  mostrarCorreo(pest);
}
sl.addEventListener("input",()=>simular(+sl.value));
$("simPrev").addEventListener("click",()=>simular(Math.max(0,simD-1)));
$("simNext").addEventListener("click",()=>simular(Math.min(25,simD+1)));
for(const b of document.querySelectorAll(".tab"))b.addEventListener("click",()=>mostrarCorreo(b.dataset.t));
$("quien").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;
  for(const x of $("quien").children)x.setAttribute("aria-pressed",x===b);
  aplicar(CFGS[+b.dataset.i]);simular(simD)});
simular(10);
""" % "__CORREOS__"

import copy, base64
def con_fotos(cfgs):
    # en la simulación las fotos van dentro de la página (el visor no carga archivos sueltos)
    out = copy.deepcopy(cfgs)
    for c in out:
        for d in c["dias"]:
            f = OUT / c["id"] / d.get("foto", "") if d.get("foto") else None
            if f and f.is_file():
                d["foto"] = "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode()
    return out

def hacer_sim(cfgs, titulo):
    quien = "".join(
        '<button data-i="%d" aria-pressed="%s">%s</button>' % (n, "true" if n == 0 else "false", c["nombre"])
        for n, c in enumerate(cfgs))
    h = (tpl.replace("__TITULO__", titulo)
            .replace("__SIMCSS__", SIMCSS)
            .replace("__SIMUI__", SIMUI.replace("__QUIEN__", quien))
            .replace("__SIMCORREO__", SIMCORREO)
            .replace("__SIMJS__", SIMJS.replace("__CORREOS__",
                 js({c["id"]: CORREOS[c["id"]] for c in cfgs}))))
    h = h.replace("<head>", '<head><meta name="robots" content="noindex,nofollow,noarchive">', 1)
    return h.replace("__CONFIG__", "const CFGS = " + js(con_fotos(cfgs)) + ";\nconst API = '';\nconst SIM = true;")

# las simulaciones son privadas: fuera de los buscadores
ROBOTS = "User-agent: *\nDisallow: /\n"
CABECERAS = "/*\n  X-Robots-Tag: noindex, nofollow, noarchive\n"

def guardar_sim(carpeta, cfgs, titulo):
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "index.html").write_text(hacer_sim(cfgs, titulo))
    (carpeta / "robots.txt").write_text(ROBOTS)
    (carpeta / "_headers").write_text(CABECERAS)

guardar_sim(SIMDIR, CFGS, "Simulación · Diciembre contigo")          # la completa, con los dos
for c in CFGS:                                                        # una por calendario
    guardar_sim(SIMDIR / c["id"], [c], "Simulación · " + c["nombre"])

# Las mismas simulaciones dentro de docs/, que es lo que publica GitHub Pages (gratis e ilimitado).
# La carpeta lleva un nombre que no se adivina: el repo es público, así que es lo único que las tapa.
SIM_PAGES = {
    "sim-dc-89c0c73d49": None,          # la completa, con los dos calendarios
    "sim-br-58e330418b": "breanyelys",  # la de Fraylin
}
for carpeta, solo in SIM_PAGES.items():
    cfgs = CFGS if solo is None else [c for c in CFGS if c["id"] == solo]
    titulo = "Simulación · Diciembre contigo" if solo is None else "Simulación · " + cfgs[0]["nombre"]
    guardar_sim(OUT / carpeta, cfgs, titulo)

print("ok", [len((OUT/c['id']/'index.html').read_text()) for c in CFGS],
      [len((SIMDIR/c['id']/'index.html').read_text()) for c in CFGS])
