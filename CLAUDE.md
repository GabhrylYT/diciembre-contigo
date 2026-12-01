# Diciembre contigo: PUBLICAR ESTA NOCHE ⏰

Hola, Claude Code 👋. Este proyecto lo preparó Claude en el chat con **Gabhryl** (GabhrylYT). El código ya está hecho y probado: 262 pruebas pasan.

**Tu trabajo: dejarlo publicado y funcionando antes de las 12:00 de la medianoche (hora de RD, UTC-4).** Gabhryl está en la computadora contigo. Háblale en español dominicano, corto y directo. Hazlo todo tú y pídele solo lo que de verdad no puedes hacer: hacer clic en el dashboard, poner contraseñas y escoger canciones. Lleva una lista de tareas visible y ve marcándola.

**Prioridad si el tiempo no da:** (1) que los dos links estén en línea → (2) Supabase con los correos → (3) canciones. Lo que falte después se arregla con un `git push`.

---

## Qué es
Son dos calendarios de Adviento web, del **1 al 25 de diciembre de 2026**, con 25 puertitas que se abren según la fecha del teléfono. Hay cartas, razones, cupones (un boleto de cine tapado que se revela y se descarga como imagen), canciones con reproductor de YouTube, fotos, trivias, retos y pistas.

| id | Para | De | Color | Link final |
|---|---|---|---|---|
| `valerie` | Valerie | Gabhryl | azul 💙 | https://gabhrylyt.github.io/diciembre-contigo/valerie/ |
| `breanyelys` | Breanyelys | Fraylin (amigo de Gabhryl) | morado 💜 | https://gabhrylyt.github.io/diciembre-contigo/breanyelys/ |

Cada página tiene un formulario donde ella pone su correo. Desde ahí, **cada noche a las 11:50 PM** le llega un correo con el diseño del calendario. Funciona con Supabase: tablas, dos Edge Functions y `pg_cron`. Los correos salen por Gmail SMTP.

Las **fotos ya están** en `docs/*/fotos/`. No las toques.

---

## PASO 0: pídele esto a Gabhryl de una vez (en paralelo)
Mándale este mensaje apenas empieces, porque estas cosas tardan unos minutos y las hace él:

> 1. Entra a **supabase.com/dashboard**, abre **"GabhrylYT's Project"** y dale a **Restore project** si está en pausa. Tarda unos minutos.
> 2. Saca la **contraseña de aplicación de Gmail**: **myaccount.google.com/apppasswords** (necesitas la verificación en 2 pasos activada). Ponle de nombre "Calendario" y copia el código de 16 letras. **No me lo pegues aquí**; te digo dónde ponerlo.
> 3. La canción "Carita linda" del día 4 de Valerie: ¿es la de **Alleh** (*"carita linda ;)"*, la que dice "mi carita linda") o la de **Rauw Alejandro**?

---

## PASO 1: herramientas (2 min)
```bash
cd "<carpeta de este CLAUDE.md>"
gh auth status || gh auth login          # si no hay gh: brew install gh
node -v && python3 --version
supabase --version || brew install supabase/tap/supabase
yt-dlp --version || brew install yt-dlp  # solo lee títulos/IDs de YouTube, no descarga nada
```
Si tienes el **MCP de Supabase** en esta sesión (`apply_migration`, `execute_sql`, `deploy_edge_function`), úsalo: te ahorra el login de la CLI.

## PASO 2: GitHub Pages, lo más urgente (5 min)
1. Revisa el usuario con `gh api user --jq .login`; debe ser `GabhrylYT`. Si es otro, cambia `gabhrylyt` por ese usuario (en minúsculas) en `supabase/functions/_shared/correo.ts` (`pagina`) y en la tabla de arriba.
2. Publica:
   ```bash
   git init -b main && git add -A && git commit -m "Diciembre contigo 🎄"
   gh repo create diciembre-contigo --public --source=. --push
   gh api -X POST repos/{owner}/diciembre-contigo/pages -f "source[branch]=main" -f "source[path]=/docs"
   ```
3. Espera a que salga `built` con `gh api repos/{owner}/diciembre-contigo/pages --jq .status` (1–3 min). Después confirma con `curl -sI <link> | head -1`, que debe dar 200 en los dos links.
4. **Dale los dos links a Gabhryl de una vez.** Ya se pueden mandar aunque los correos no estén listos todavía.

## PASO 3: Supabase, los correos (10–15 min)
Proyecto **`msgvzmymquifmyjyaozl`**. Espera a que esté activo (`ACTIVE_HEALTHY`).

**3a. Tablas y programador.** Hace falta correr `supabase/migrations/20261130000000_adviento.sql` y después `supabase/cron.sql`.
- Con el MCP: `apply_migration` para la migración y `execute_sql` para `cron.sql`.
- Sin MCP, la vía más rápida (sin contraseña de base de datos): pon los dos archivos en el portapapeles con `cat supabase/migrations/20261130000000_adviento.sql supabase/cron.sql | pbcopy`. Dile a Gabhryl: *"Entra a SQL Editor en el dashboard, pega (Cmd+V) y dale a Run"*.
- Para verificar: `select jobname, schedule from cron.job;` debe dar `recordatorio-adviento | 50 3 2-26 12 *`.

**3b. Funciones.**
- Con el MCP: `deploy_edge_function` para `suscribir` y `recordatorio`, con `verify_jwt: false`, incluyendo `../_shared/correo.ts` en los archivos de cada una.
- Con la CLI:
  ```bash
  supabase login
  supabase functions deploy suscribir --project-ref msgvzmymquifmyjyaozl --no-verify-jwt
  supabase functions deploy recordatorio --project-ref msgvzmymquifmyjyaozl --no-verify-jwt
  ```

**3c. Secretos de Gmail.** Los pone Gabhryl. **Nunca le pidas la contraseña en el chat.** Dile:
> En el dashboard: **Edge Functions → Secrets** (o Project Settings → Edge Functions). Crea:
> `GMAIL_USER` = tu Gmail completo
> `GMAIL_APP_PASSWORD` = el código de 16 letras, sin espacios

Si Fraylin quiere que los correos de Breanyelys salgan desde su propio Gmail, se crean también `GMAIL_FRAYLIN_USER` y `GMAIL_FRAYLIN_APP_PASSWORD`. Si no existen, salen desde el Gmail de Gabhryl con el nombre "Fraylin ❤️". Es opcional; esta noche no hace falta.

**3d. Prueba.** Estos correos van solo al Gmail de Gabhryl:
```bash
U=https://msgvzmymquifmyjyaozl.supabase.co/functions/v1
curl -s -X POST $U/recordatorio -H 'Content-Type: application/json' -d '{"prueba":"bienvenida","cal":"valerie"}'
curl -s -X POST $U/recordatorio -H 'Content-Type: application/json' -d '{"prueba":16,"cal":"breanyelys"}'
```
Pregúntale si le llegaron (revisar también spam). Si falla, mira los logs de la función. Lo más común es un secreto mal puesto, la contraseña con espacios o que no esté activa la verificación en 2 pasos.

**3e. Formulario real.** Abre el link de Valerie, pon el correo de Gabhryl y confirma que llega la bienvenida. Después borra esa prueba con `delete from suscriptores where email = '<correo de Gabhryl>';` (con MCP, o que él lo pegue en SQL Editor). Cada calendario acepta máximo 3 correos.

## PASO 4: canciones 🎶 (10 min)
Pon el link de YouTube en el campo `"link"` del día correspondiente en `generador/textos.py`. El campo `"tema"` es la etiqueta que se ve en la carta.

| Calendario | Día | Canción | Estado |
|---|---|---|---|
| Valerie | 4 | **Carita linda**: Alleh *o* Rauw Alejandro, según lo que diga Gabhryl en el Paso 0 | buscar link |
| Valerie | 12 | **Cabernet** – Mora | buscar link |
| Valerie | 21 | **Un típico de El Prodigio** (romántico y bailable, no de despecho) | busca 3 opciones, que Gabhryl escoja; pon el título en `"tema"` y el link |
| Breanyelys | 4 | **Mil vidas** – Mora | buscar link |
| Breanyelys | 21 | **Loco enamorado** – Rubby Pérez | buscar link |

(El día 12 de Breanyelys ya no es canción, es una razón. Está bien así.)

Para buscar los IDs sin descargar nada:
```bash
yt-dlp --flat-playlist --print "%(id)s | %(title)s | %(channel)s" "ytsearch5:Mora Cabernet"
```
Escoge el **video oficial**: canal del artista, VEVO o "- Topic". Usa `https://www.youtube.com/watch?v=<ID>`. **No descargues MP3**: tienen derechos de autor y la página se pone pesada. La página detecta YouTube y pone el reproductor dentro de la carta.

Solo el **día 4** es urgente (se abre el 4 de diciembre). Si Gabhryl no ha escogido el típico, deja el día 21 para después.

## PASO 5: regenerar, probar y publicar
```bash
python3 generador/construir.py
pip3 install playwright >/dev/null 2>&1 && python3 -m playwright install chromium >/dev/null 2>&1 && python3 pruebas/probar.py .
git add -A && git commit -m "Canciones 🎶" && git push
```
Si no hay tiempo para instalar Playwright, sáltate las pruebas: el código ya se probó. Si tocaste `supabase/functions/`, vuelve a desplegar las dos funciones.

## PASO 6: cierre
Dale a Gabhryl:
- los dos links listos para WhatsApp;
- el aviso de que ellas deben poner su correo en el formulario de la página para recibir los avisos de las 11:50 PM;
- un truco: para ver todas las puertas antes de tiempo, agregar `#prueba` al final del link. **Ese link no se le manda a ellas.**
- lo que haya quedado pendiente.

---

## Referencia
```
docs/                    ← sitio publicado por GitHub Pages (lo genera construir.py; no editar a mano)
  valerie/  breanyelys/  (index.html + fotos/)
generador/textos.py      ← todos los mensajes (aquí se edita)
generador/plantilla.html ← diseño, animaciones, boletos, formulario
generador/construir.py   ← genera docs/ y simulacion/
pruebas/probar.py        ← 262 pruebas con Playwright
supabase/functions/_shared/correo.ts ← diseño de los correos, Gmail de cada calendario, días especiales
supabase/functions/suscribir/        ← guarda el correo del formulario y manda la bienvenida
supabase/functions/recordatorio/     ← pg_cron lo llama cada noche; no repite envíos
supabase/migrations/…_adviento.sql   ← tablas + extensiones
supabase/cron.sql                    ← 03:50 UTC = 11:50 PM RD, noches del 1 al 25
```
- **No cambies los `id`** (`valerie`, `breanyelys`).
- Tipos de día: `carta`, `razon`, `cupon` (con `vale`, `cta` y `nota`), `cancion` (con `tema` y `link`), `foto` (con `foto`), `trivia`, `reto`, `pista`. Campos opcionales: `emoji` (sale en la puerta) y `etiqueta`.
- Si cambias el tipo de un día, ajusta `TIPOS` o `cambios` en `correo.ts`, porque de ahí sale el adelanto del correo.
- El **16 de diciembre es el cumpleaños de Breanyelys**. Ese día tiene puerta con 🎂, carta de cumpleaños, fiesta extra al abrirla y un correo especial (`especiales` en `correo.ts`). No lo quites.
- Seguridad: las tablas tienen RLS sin políticas, así que solo las tocan las funciones. Hay un máximo de 3 correos por calendario. Con `prueba`, los correos solo van al remitente.
