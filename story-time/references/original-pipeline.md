# Pipeline original conservado

Referencia histórica de producción, conservada del skill público anterior. Aplicar primero el SKILL.md actual, su canon de identidad, los gates y los pedidos/autorizaciones vigentes. Rutas, precios, herramientas y nombres de credenciales aquí son históricos: verificarlos, nunca asumir acceso ni autorización.

---
name: story-time
description: "Hace un episodio de #StoryTime Profe Oruga: video vertical 9:16 narrado en espanol por Luna maria, con planos de Seedance 2.5 (Higgsfield MCP, creditos del plan), un mundo visual de Remotion propio de la historia, karaoke, efectos sincronizados a la palabra, musica y SFX de ElevenLabs, el logo de Profe Oruga, render en RunPod (llave PERSONAL) y mezcla con ffmpeg. Empaqueta el pipeline probado del ep 01 (Juka y los leads, 2026-10-20) como template. Usar cuando Oruga diga /story-time, 'hazme un storytime', 'un video de los de story time', 'episodio de StoryTime sobre X', o pegue una historia o una noticia y pida video de Profe Oruga. PERSONAL: nunca con cuentas de trabajo."
---

# /story-time: episodios de #StoryTime Profe Oruga

Un episodio = una carpeta `Desktop/Orugas-sesh-storytime/episodes/epNN-<slug>/` creada desde
`template/`. El pipeline es el del ep 01 (contrato en `Orugas-sesh-storytime/loops/storytime-ep01/README.md`,
evidencia en `logs/run1.md`), generalizado y con sus lecciones ya metidas en el codigo.

**Defaults de la serie** (decisiones de Oruga, no se vuelven a preguntar): 9:16 1080x1920 30 fps,
espanol, voz Luna Maria v4 Limpia (`ELEVENLABS_VOICE_ID`) en tercera persona, abre con "Hashtag StoryTime,
con Profe Oruga." y cierra con "Esto fue StoryTime, con Profe Oruga." + logo, planos Seedance
("quiero seedance"), musica de fondo + SFX "mega mamalones" estilo /ruche. Duracion 38 a 90 s.
Solo se pregunta lo que el brief no dice y cambia el resultado (por ejemplo 16:9 en vez de 9:16).

## Reglas duras (cada una viene de un incidente real)

- **Nada de Remotion en la laptop** (render, stills ni studio): RAM libre ~1.5 GB. Solo `tsc` y
  los checks. Render en RunPod. Los stills de revision salen del mp4 final con ffmpeg.
- **Un proceso pesado a la vez** (Oruga 2026-10-19: "no usen procesos paralelos"). Antes de
  rentar el pod: `tasklist | grep -i "chrome-headless\|remotion"` vacio y la lista real de pods sin
  pods ajenos trabajando. Si hay, se espera; generar en remoto (Higgsfield, ElevenLabs) si se puede.
- **RunPod PERSONAL**: `env -u RUNPOD_API_KEY RUNPOD_KEY_FILE=<archivo con tu llave>`,
  SSH en `RUNPOD_SSH_KEY`. Nunca la llave de un trabajo o cliente. Un solo pod, nombre = `out_name`.
  Watchdog en el pod desde el primer comando. Si se le pregunta algo a Oruga y no contesta, el
  pod se termina a los 10 min. Al terminar: `pods.py terminate <id>` y verificar la lista vacia.
- **Higgsfield solo por el MCP oficial** (gasta creditos del plan, no dolares). Cada llamada
  nombra el modelo (`seedance_2_5`, logo con `gpt_image_2_5`); nunca auto-pick, nunca modelos de
  Google, nunca un preset sugerido. Antes de cada submit: `get_cost: true`, luego
  `python -B scripts/spend.py --add '{...status:"submitted"}'`, luego el submit, uno a la vez.
  Tope `spend_cap_credits` de episode.json (850). Maximo 2 re-rolls por episodio. Pasarse = parar
  y preguntar.
- **El guion solo dice lo que dice el brief.** Historia personal: solo reformula las palabras de
  Oruga (brief verbatim en `sources/brief.md`). Noticia: cada dato del guion tiene fuente con URL
  en `sources/facts.md`, verificada con busqueda web el mismo dia; lo que no se pudo verificar no
  entra, y la hiperbole del creador original se atribuye o se quita. Nunca se lee la
  transcripcion de otro creador: el guion es propio.
- **Planos sin texto, sin personas, sin logos, sin marcas reales** (sufijo negativo de
  `plates.json`). Los nombres, cifras y logos van en Remotion, nunca en el plano. Si un plano
  representa algo REAL (lugar, producto, persona), aplica la regla de referencia visual: foto
  fechada y actual pasada como referencia, nunca de imaginacion.
- **Prompts creativos los escribe Opus** (planos, musica, SFX): dirigir un momento, no describir
  una foto; camara con intencion; nada de look de stock.
- **Voz verificada con STT**: el clon de Luna maria mete "eh", tartamudeos y palabras inventadas
  al azar. `voice.py` transcribe cada toma con scribe_v1 y la repite hasta que coincide. Una
  escena `unclean` no se entrega sin decirlo.
- **No se publica nada** (ni redes ni Drive) sin que Oruga lo pida. Nada de trabajos o clientes: ni paleta,
  ni llaves, ni nombres.
- Bitacora: cada archivo de codigo del episodio lleva `intent` antes de editarlo.
- Sin em dashes ni en dashes en pantalla ni en narracion.

## Pasos

0. **Gates (gratis).** `date`; Higgsfield `balance`; `pods.py list` con la llave personal;
   `tasklist` sin renders vivos; RAM libre. Anotar en `logs/run.md`.
1. **Scaffold.** `python -B ~/.claude/skills/story-time/scripts/new_episode.py --number N --slug <slug> --title "<titulo>"`.
   Guardar el pedido de Oruga verbatim en `sources/brief.md` (y lo que pego, si pego algo).
   `cd video && npm install` (solo para `tsc`).
2. **Hechos** (si es noticia). Busqueda web de cada claim, `sources/facts.md` con claim, estado
   (confirmado / corregido / no verificado) y URLs. Correcciones al material de origen se le
   dicen a Oruga en el resumen final.
3. **Guion** en `script/`:
   - `narration.json`: 6 a 10 escenas, `s1` hook y la ultima outro fijas; frases cortas y
     habladas; numeros escritos como se dicen ("ciento siete"), siglas como se pronuncian
     (`remap` {tts: caption} si el TTS las lee mal). `cues` = palabras donde pega un efecto.
   - `copy.json`: TODO texto en pantalla, por escena (el `plate` dice `STORYTIME · EP NN`).
   - `plates.json`: 4 a 6 planos Seedance, `seconds` por plano (4 a 15, se cobra por segundo:
     1080p = 16 creditos/s), `scenes` que cubre; prompts que terminan con el sufijo negativo.
     Escenas sin plano usan el campo de fondo de Remotion.
   - `audio.json`: musica (prompt de arco con build, groove, drop, resolve), SFX con prompt y
     segundos, `placements` (sfx en una palabra de una escena), whoosh por escena, riser final.
4. **Voz.** `python -B scripts/voice.py` (todas) o `--scene sN` (una). Revisar `VOICE ... unclean=none`.
5. **Planos.** Por plano: `generate_video` con `model: seedance_2_5`, `aspect_ratio: 9:16`,
   `resolution: 1080p`, `duration`, `generate_audio: false`, primero `get_cost: true`. Log, submit,
   `jobs_wait` hasta terminal, descargar a `assets/plates/pN.mp4` (curl de la URL del resultado).
   Prueba de cobro en el primer plano: `balance` antes y despues. `python -B scripts/transcode_plates.py`
   (HEVC a h264 + 3 stills por plano) y VER los stills con Read: re-roll solo por texto o
   pseudo-texto, personas, logos o un plano fuera del brief. Musica y SFX:
   `python -B scripts/audio.py`.
6. **Mundo y escenas.** `video/src/kit/theme.ts`: paleta propia del episodio (llaves semanticas
   bg, field, line, text, accent, ink). `video/src/copy.ts`: la forma de `copy.json`. Una escena
   por archivo en `video/src/scenes/` (patron en `scenes/example.tsx`; ejemplos completos del ep 01
   en `reference/ep01/scenes/`), registradas en `scenes/index.ts`; `outro.tsx` con el id literal de
   la ultima escena. Todo disparo es `cue(story, '<escena>', '<palabra>')` con literales. Kit:
   `Text`, `Band` (texto siempre sobre >= 0.6 de negro), `Stamp`, `Ticker` (numero que corre y
   se clava), `CodeCard` (codigo que se teclea, `█` = barra censurada), `Logo`, `Captions`,
   `shake/flash/slam/pop/typed`. Captions entre y 1180 y 1420; nada en los 380 px de abajo ni los
   160 px de la derecha. `python -B scripts/build_props.py`, luego `cd video && npx tsc --noEmit`
   (0 errores) y `node scripts/check-cues.mjs` (OK n/n).
7. **Render en RunPod.** Re-hacer los gates del paso 0. Luego:
   ```bash
   RP="env -u RUNPOD_API_KEY RUNPOD_KEY_FILE=<archivo con tu llave>"
   T=~/.claude/skills/train-anime-model/scripts
   eval $RP python -B scripts/pod_rent.py <out_name> $RUNPOD_SSH_KEY.pub   # -> id
   eval $RP python -B $T/podssh.py <id>                                           # -> ip port
   bash scripts/pod_run.sh push <ip> <port> <id> 2700    # watchdog 45 min, setup, TEST_RENDER_OK
   bash scripts/pod_run.sh render <ip> <port>            # nohup
   bash scripts/pod_run.sh poll <ip> <port>              # hasta RENDER_OK (~3 min por 40 s)
   bash scripts/pod_run.sh pull <ip> <port>
   eval $RP python -B $T/pods.py terminate <id>          # y confirmar pods: []
   python -B scripts/mix.py
   ```
   Si hay que corregir una escena despues de ver los stills, se corrige y se re-renderiza en el
   MISMO pod antes de terminarlo (no se renta otro sin necesidad).
8. **Verificar.** `python -B scripts/verify.py` (todo GREEN). `python -B scripts/stills.py` y VER
   cada still: texto legible, nada cortado, nada tapado por la UI de la plataforma, logo
   presente. Veredicto de una linea por still en `logs/run.md`.
9. **Entrega.** Ruta del mp4, duracion, creditos gastados, costo de RunPod, correcciones de
   hechos, escenas `unclean` si hubo, y lo que quedo pendiente. Abrir el video para Oruga.
   Nada se publica.

## Archivos

| Ruta | Que es |
|---|---|
| `scripts/new_episode.py` | crea `episodes/epNN-<slug>/` desde el template |
| `template/episode.json` | numero, slug, `out_name`, tope de creditos, modelos permitidos, rango de duracion, `min_cues` |
| `template/script/*.json` | narracion, copy, planos, audio (ejemplo de 3 escenas) |
| `template/scripts/voice.py` | TTS con timestamps + verificacion STT por toma |
| `template/scripts/audio.py` | musica y SFX (ElevenLabs) |
| `template/scripts/build_props.py` | `video/props.json`: frames, holds, SFX por palabra, copia de media a `video/public/` |
| `template/scripts/transcode_plates.py` | HEVC a h264 y stills de cada plano |
| `template/scripts/pod_rent.py`, `pod_run.sh`, `pod_setup.sh` | renta, push/render/poll/pull, setup con watchdog |
| `template/scripts/mix.py` | voz + musica (0.12, fades) + SFX (0.5), loudnorm -14 LUFS |
| `template/scripts/verify.py` | todos los AC en una corrida |
| `template/scripts/stills.py` | stills del video final para la revision a ojo |
| `template/video/` | Remotion 4.0.246: kit compartido, hook y outro, escena de ejemplo |
| `reference/ep01/` | escenas, tipos y guion del ep 01 como ejemplo trabajado |

## Gotchas medidos

- `--gl=angle-egl --concurrency=32` en el pod (swangle a 128 iba a 0.1 fps). Ya en `pod_setup.sh`.
- `RUNPOD_POD_ID` vacio dentro de ssh; scripts subidos desde Windows traen CRLF (`bash\r`);
  `pkill -f <patron>` por ssh se mata a si mismo. Ya resueltos en `pod_run.sh` y `pod_setup.sh`.
- Seedance pinta pseudo-texto en etiquetas, pantallas y letreros: pedir superficies lisas,
  telefonos boca abajo, cajones sin etiqueta. Re-rolls del ep 01 fueron por eso.
- Seedance entrega HEVC: `transcode_plates.py` antes de `build_props.py`.
- `"Juka"` se pronuncia con jota española ("juca"), no "Yuka". Nombres raros: probar una escena primero y usar `remap`.
- El silencio de la outro debe caer dentro del hold (`build_props.py` ya lo calcula desde la
  ultima palabra), si no `check_voice_stem.py` falla.
- ffprobe 8.1 deja una coma al final del csv: los checks ya la quitan.
- `root.tsx` valida `src/sample-props.json` al cargar: si no coincide con `copy.ts` el render
  truena antes del primer cuadro. `build_props.py` ya lo reescribe con las props reales.
- El ETA de Remotion en el pod miente al arranque ("3h 58m" con 4.8 fps reales): medir
  cuadros por segundo entre dos polls. Ep 02: 2545 cuadros en unos 9 min.
- scribe escribe "Hashtag" como `#` y los numeros como digitos: `voice.py` ya los convierte
  antes de comparar (sin eso, cada escena con cifras sale DIFF y quema reintentos).
- Higgsfield sugiere el preset "IN THE DARK" en planos oscuros: se rechaza con
  `declined_preset_id` y se genera literal.

