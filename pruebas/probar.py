import json, re, sys, pathlib
from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(sys.argv[1]).resolve()
SITIO = RAIZ / "docs"
OUT = pathlib.Path(__file__).resolve().parent / "capturas"; OUT.mkdir(exist_ok=True)
fallos, ok = [], 0
def check(cond, msg):
    global ok
    if cond: ok += 1
    else: fallos.append(msg)

def fecha(y, m, d):  # m: 0-11
    return f"""(()=>{{const _D=Date,f=new _D({y},{m},{d},21,0).getTime();
    class FD extends _D{{constructor(...a){{if(a.length===0)super(f);else super(...a)}}static now(){{return f}}}}
    window.Date=FD}})();"""

# copia de prueba con un link de YouTube en el día 4 para probar el reproductor
for cal in ["valerie", "breanyelys"]:
    h = (SITIO / cal / "index.html").read_text()
    h = h.replace('"link": ""', '"link": "https://youtu.be/dQw4w9WgXcQ"', 1)
    (SITIO / cal / "_prueba.html").write_text(h)

with sync_playwright() as p:
    b = p.chromium.launch()
    for cal in ["valerie", "breanyelys"]:
        cfg_src = (SITIO / cal / "index.html").read_text()
        dias = json.loads("[" + re.search(r"dias: \[\n(.*?)\n \]", cfg_src, re.S).group(1) + "]")
        check(len(dias) == 25 and [d["d"] for d in dias] == list(range(1, 26)), f"{cal}: no hay 25 días seguidos")

        # 1) 30 de noviembre: todo cerrado
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.add_init_script(fecha(2026, 10, 30)); pg.goto((SITIO / cal / "index.html").as_uri()); pg.wait_for_timeout(700)
        check(pg.locator(".puerta").count() == 25, f"{cal}: no hay 25 puertas")
        check(pg.locator(".cerrada").count() == 25, f"{cal}: el 30 nov no están todas cerradas")
        pg.click(".puerta[data-d='5']", force=True); pg.wait_for_timeout(300)
        check("Paciencia" in pg.inner_text("#toast") or "trampa" in pg.inner_text("#toast") or "Todavía" in pg.inner_text("#toast"), f"{cal}: no sale aviso de candado")
        check(not pg.locator("#velo.ver").count(), f"{cal}: se abrió una puerta cerrada")
        check(("Faltan 25" in pg.inner_text("#faltan")) , f"{cal}: contador mal el 30 nov: {pg.inner_text('#faltan')}")
        check(errs == [], f"{cal} 30nov errores: {errs}"); pg.close()

        # 2) 10 de diciembre: 10 abiertas, la 10 brilla
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.add_init_script(fecha(2026, 11, 10)); pg.goto((SITIO / cal / "index.html").as_uri()); pg.wait_for_timeout(700)
        check(pg.locator(".lista").count() == 10 and pg.locator(".cerrada").count() == 15, f"{cal}: 10 dic no hay 10 disponibles")
        check(pg.locator(".hoy .puerta[data-d='10']").count() == 1, f"{cal}: la puerta 10 no brilla")
        pg.screenshot(path=str(OUT / f"{cal}-10dic-movil.png"), full_page=True)
        # formulario: correo malo, luego bueno (servidor simulado)
        cuerpos = []
        def ruta(route):
            cuerpos.append(route.request.post_data); route.fulfill(status=200, content_type="application/json", body='{"ok":true}', headers={"Access-Control-Allow-Origin": "*"})
        pg.route("**/functions/v1/suscribir", ruta)
        pg.fill("#correo", "malo@"); pg.click("#btnAviso"); pg.wait_for_timeout(200)
        check("no se ve bien" in pg.inner_text("#avisoMsg"), f"{cal}: no valida correo malo")
        pg.fill("#correo", "ella@gmail.com"); pg.click("#btnAviso"); pg.wait_for_timeout(800)
        check(pg.locator("#aviso.listo").count() == 1, f"{cal}: formulario no quedó listo")
        check(cuerpos and json.loads(cuerpos[0]) == {"email": "ella@gmail.com", "cal": cal}, f"{cal}: cuerpo enviado raro: {cuerpos}")
        pg.reload(); pg.wait_for_timeout(600)
        check(pg.locator("#aviso.listo").count() == 1, f"{cal}: no recuerda que ya se suscribió")
        check(errs == [], f"{cal} 10dic errores: {errs}"); pg.close()

        # 3) 25 de diciembre: abrir las 25 una por una (con link de YouTube de prueba)
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.add_init_script(fecha(2026, 11, 25)); pg.goto((SITIO / cal / "_prueba.html").as_uri()); pg.wait_for_timeout(700)
        check("Feliz Navidad" in pg.inner_text("#faltan"), f"{cal}: el 25 no dice Feliz Navidad")
        for it in dias:
            d = it["d"]
            pg.click(f".puerta[data-d='{d}']", force=True); pg.wait_for_timeout(750)
            if not pg.locator("#velo.ver").count():
                fallos.append(f"{cal} día {d}: no abrió la carta"); continue
            titulo = pg.inner_text("#ctitulo")
            check(titulo.strip() == it["titulo"].strip(), f"{cal} día {d}: título distinto ({titulo})")
            check(it["texto"].split("\n")[0][:20] in pg.inner_text(".texto"), f"{cal} día {d}: texto no aparece")
            if it["tipo"] == "trivia":
                malas = [i for i in range(len(it["opciones"])) if i != it["correcta"]]
                pg.click(f".opciones .btn[data-i='{malas[0]}']"); pg.wait_for_timeout(150)
                check("inténtalo" in pg.inner_text("#resp"), f"{cal} día {d}: trivia no dice inténtalo")
                pg.click(f".opciones .btn[data-i='{it['correcta']}']"); pg.wait_for_timeout(150)
                check(it["resp"][:15] in pg.inner_text("#resp"), f"{cal} día {d}: trivia correcta no responde")
            if it["tipo"] == "cupon":
                check(pg.locator("#tkt").count() == 1, f"{cal} día {d}: no hay boleto tapado")
                check(it["vale"][:10] not in pg.inner_text("#carta"), f"{cal} día {d}: el vale se ve antes de tocar")
                pg.click("#tkt", force=True); pg.wait_for_timeout(1300)
                check(pg.locator("#bvelo.ver").count() == 1, f"{cal} día {d}: no abrió el boleto")
                src = pg.evaluate("(document.querySelector('#bZona img')||{}).src||''")
                check(src.startswith("data:image/png"), f"{cal} día {d}: boleto sin imagen")
                if d in (3, 25):
                    import base64; (OUT / f"{cal}-boleto-{d}.png").write_bytes(base64.b64decode(src.split(",")[1]))
                check("Mándamelo" in pg.inner_text("#bShare"), f"{cal} día {d}: botón de mandar con texto raro")
                pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
                check(not pg.locator("#bvelo.ver").count(), f"{cal} día {d}: el boleto no cierra")
                continue
            if it["tipo"] == "cancion" and d == 4:
                check(pg.locator(".disco .vinilo").count() == 1, f"{cal}: el día 4 no muestra el tocadiscos")
                check(pg.locator(".disco .brazo").count() == 1, f"{cal}: al tocadiscos le falta el brazo")
                check(pg.locator(".disco .play").count() == 1, f"{cal}: el tocadiscos no tiene botón de play")
                vid = it["link"].split("v=")[-1]
                sello = pg.get_attribute(".disco .sello img", "src") or ""
                check(vid in sello, f"{cal}: el sello del vinilo no es de esa canción")
                check(pg.locator(".disco .yt").count() == 1, f"{cal}: falta el reproductor de YouTube")
            if it.get("ranura"):
                check(pg.locator("#buzon textarea").count() == 1, f"{cal} día {d}: la ranura no tiene dónde escribir")
                check(it["ranura"][:12] in pg.inner_text("#buzon"), f"{cal} día {d}: la ranura no dice su texto")
                pg.click("#bmnsj"); pg.wait_for_timeout(120)
                check("primero" in pg.inner_text("#mnsjMsg"), f"{cal} día {d}: la ranura acepta mensajito vacío")
                pg.fill("#mnsj", "Te amo mucho, mi amor 💙")
                pg.click("#bmnsj"); pg.wait_for_timeout(1000)
                check(pg.locator("#buzon.enviado").count() == 1, f"{cal} día {d}: el mensajito no entró en la ranura")
                check("lleg" in pg.inner_text("#mnsjMsg"), f"{cal} día {d}: la ranura no avisa que se mandó")
            else:
                check(pg.locator("#buzon").count() == 0, f"{cal} día {d}: hay ranura donde no debe haberla")
            if it["tipo"] == "foto":
                check(pg.locator(".polaroid").count() == 1, f"{cal} día {d}: sin marco de foto")
            check(pg.inner_text(".firma").endswith("Gabhryl" if cal == "valerie" else "Fraylin"), f"{cal} día {d}: firma mal")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(150)
        check(pg.locator(".abierta").count() == 25, f"{cal}: al final no están las 25 abiertas")
        check("25</b> de 25" in pg.inner_html("#abiertas"), f"{cal}: contador de abiertas mal")
        pg.screenshot(path=str(OUT / f"{cal}-25dic-movil.png"), full_page=True)
        check(errs == [], f"{cal} 25dic errores: {errs}"); pg.close()

        # 4) tablero en computadora y celular sin huecos
        for w, n in [(1200, "pc"), (390, "movil"), (360, "movil-chico")]:
            pg = b.new_page(viewport={"width": w, "height": 900})
            pg.add_init_script(fecha(2026, 11, 12)); pg.goto((SITIO / cal / "index.html").as_uri()); pg.wait_for_timeout(600)
            cajas = pg.evaluate("[...document.querySelectorAll('.celda')].map(c=>{const r=c.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})")
            g = pg.evaluate("(()=>{const r=document.getElementById('grid').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
            area = sum(c[2] * c[3] for c in cajas)
            check(area > 0.80 * g[2] * g[3], f"{cal} {n}: el tablero tiene huecos ({area/(g[2]*g[3]):.0%})")
            check(pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), f"{cal} {n}: la página se sale de lado")
            pg.locator(".tablero").screenshot(path=str(OUT / f"{cal}-tablero-{n}.png")); pg.close()
    b.close()

for cal in ["valerie", "breanyelys"]:
    (SITIO / cal / "_prueba.html").unlink()
print(f"\n✅ {ok} pruebas pasaron")
if fallos:
    print(f"❌ {len(fallos)} fallaron:"); [print("  -", f) for f in fallos]; sys.exit(1)
