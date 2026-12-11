---
name: manga-a-anime
description: Convierte páginas de manga, cómic o webtoon en blanco y negro en un episodio de anime a color con Higgsfield Happy Wan. Pasa los paneles de 2 en 2 (máximo 3), con voces nativas, subtítulos, música continua y un video vertical en pantalla dividida (arriba el anime, abajo la página con el panel activo iluminado). Úsala cuando el usuario quiera animar su manga o sus viñetas, "pasar un manga a anime", "hacer el anime de estas páginas", replicar la técnica Nano Banana + Happy Wan, o convertir paneles en clips, aunque no mencione Happy Wan ni Higgsfield.
license: MIT
---

# Manga a anime con Happy Wan

Esta skill convierte páginas de manga en blanco y negro en un episodio de anime a color. Happy Wan recibe los paneles como guion gráfico y genera, en una sola pasada, la animación a color, las voces y los efectos de sonido. Después se monta todo en un video vertical: arriba va el anime y abajo la página original, con el panel que se está animando iluminado.

Nació de replicar el post de @mika_box en X, que mostraba tiras de manga de 3 viñetas hechas con Nano Banana 3 y convertidas en anime con Happy Wan. Después se refinó con la regla del usuario: **cada panel lleva al siguiente, así que se pasan de 2 en 2, o de 3 a lo mucho; nunca páginas enteras.**

## Lo que se entrega

- Un MP4 de 1080x1920 a 24 fps, normalizado a -14 LUFS y guardado en la biblioteca de Higgsfield. Se muestra con `show_result`.
- **Arriba:** el anime en una tarjeta de 1032x580 con el chip "Higgsfield Happy Wan" y los subtítulos.
- **Abajo:** la página del manga con el panel activo iluminado en dorado y el otro panel del mismo clip a media luz. El resto queda atenuado. Debajo va una barra de avance con un segmento por panel.
- **Encabezado:** el título del episodio en japonés y una línea en el idioma del usuario.
- **Cierre:** una tarjeta final ("つづく / CONTINUARÁ") sobre el último cuadro congelado, que también ilumina el texto final de la página.
- Los clips sueltos de Happy Wan también quedan en la biblioteca.

## Por qué el flujo es así

- **Paneles de 2 en 2.** Una página de 4 a 6 viñetas en un solo clip obliga al modelo a comprimir o fusionar planos. Con 2 paneles, cada uno tiene su propio plano y su tiempo, y el corte cae exactamente donde se pide. Usa un grupo de 3 solo si la página tiene un número impar de paneles o si 3 viñetas son una sola acción continua. No mezcles páginas en un grupo: la página de abajo cambia con cada página.
- **Paneles limpios, sin globos.** Si el guion gráfico trae texto, el modelo de video tiende a dibujar globos o letras deformes. Un edit barato quita los globos y las onomatopeyas, y deja el dibujo intacto.
- **Hoja de color.** Los clips se generan por separado. Sin una referencia de color, la rana puede salir de un verde distinto en cada clip. Una sola imagen con los personajes a color, pasada a todos los clips como última referencia, mantiene la consistencia.
- **Sin música en los clips.** Si cada clip trae su propia música, el audio salta en cada corte. Por eso los clips llevan solo diálogo, ambiente y efectos, y en el montaje se pone una sola pista continua que baja de volumen cuando hablan.
- **Kana para lecturas difíciles.** La voz lee mal algunos kanji. Escríbelos en kana en el prompt: 小蛙 → こがえる, 退かぬ → ひかぬ, 掠れば → かすれば, 小癪 → こしゃく, 蓮池 → はすいけ.
- **Peleas estilizadas.** Una página completa de pelea regresó con estado `nsfw` (no se cobró). En los pares funcionó agregar "stylized bloodless fantasy duel with no injuries" y evitar palabras como slash, kill o blood.

## Dónde corre cada cosa

Todo el procesamiento de medios va en el **sandbox de Higgsfield** (`sandbox_exec`). Trae ffmpeg, Pillow, faster-whisper e internet, y desde ahí se llega al CDN y a `upload.higgsfield.ai`. Muchas sesiones de Claude bloquean esos hosts desde el shell local (el proxy responde 403), así que no dependas de descargar ni subir medios desde tu propio workspace.

- Los scripts están en `scripts/` de esta skill. Para usarlos en el sandbox, léelos y escríbelos ahí con un heredoc (`cat > make_assets.py <<'PYEOF' ... PYEOF`). Son scripts propios, no los del paquete de flujos de Higgsfield.
- Para ver imágenes del sandbox, pasa `image_paths` (hasta 4 archivos, con un total de 512 KiB o menos).
- Montserrat ExtraBold ya viene en el sandbox (`/usr/share/fonts/truetype/higgsfield/`). Las fuentes japonesas se bajan una vez:

```bash
mkdir -p /home/user/fonts && cd /home/user/fonts
curl -sfL -o NotoSerifJP.ttf "https://github.com/google/fonts/raw/main/ofl/notoserifjp/NotoSerifJP%5Bwght%5D.ttf"
curl -sfL -o NotoSansJP.ttf  "https://github.com/google/fonts/raw/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf"
```

| Script | Para qué |
|---|---|
| `panel_grid.py grid p1.jpg ...` | Dibuja una cuadrícula con coordenadas para leer las esquinas de cada panel |
| `panel_grid.py check config.json` | Dibuja los polígonos sobre las páginas para revisarlos antes de cortar |
| `crop_panels.py config.json panels/` | Recorta cada panel con máscara poligonal y lo escala a un lado largo de 1280 o más |
| `analyze_clips.py clips.json ja` | Por clip: duración, cortes, segmentos de voz (whisper), LUFS y una hoja de 6 cuadros |
| `make_assets.py config.json` | Capas del montaje: marco, estados de página, subtítulos y tarjeta final |
| `build.py config.json` | Render final con ffmpeg (fondo en el sandbox, tamaño xl) |

`scripts/example_config.json` es la configuración completa del episodio 1 de la rana: 3 páginas, 12 paneles, 6 clips, subtítulos y música. Cópiala como plantilla; un solo archivo sirve para todos los scripts.

## Flujo

Crea una lista de tareas con estos pasos. Cuenta en una línea el plan y el costo estimado, y arranca: el usuario ya pidió el video.

### 0. Video de referencia (si el usuario manda uno)

Si la skill `watch` está cargada en la sesión (vive en el mismo repo que esta), úsala. Si no, hazlo a mano: saca cuadros cada 2 segundos y júntalos en hojas de contacto para leer las etiquetas, el texto del post y la estructura (`ffmpeg -i ref.mp4 -vf "fps=1/2,scale=360:-1" f_%03d.jpg` y luego `tile=8x2`). Así se descubrió esta técnica: la etiqueta "Nano Banana 3" en la tira y "Higgsfield Happy Wan" en el anime.

### 1. Ordenar y subir las páginas

- Ordena por contenido, no por nombre de archivo ni por orden de adjunto. La página de título (第一話) va primero, y cada reacción va antes de su consecuencia.
- Sube con `media_upload` (`files[]`), luego haz el PUT con curl y después `media_confirm`. Si el PUT falla con 403 del proxy, llama a `media_upload_widget` como **única** herramienta de ese turno (`type: image`, `min_files` y `max_files` = número de páginas). Pídele al usuario que elija las páginas y asigna los `media_id` por nombre de archivo.
- Para descargar una página confirmada en el sandbox, usa el "Read url" que devuelve `media_upload` (`https://d2ol7oe51mr4n9.cloudfront.net/{carpeta_de_usuario}/{media_id}.jpg`). Para lo que subió el widget, arma esa misma URL con su `media_id` y prueba `.jpg`, `.jpeg` y `.png`.

### 2. Mapear y cortar los paneles

1. Corre `panel_grid.py grid` sobre cada página, mira las cuadrículas y escribe un polígono de 4 puntos por panel, en sentido horario desde la esquina superior izquierda y en orden de lectura. Los mangas hechos con IA suelen leerse de izquierda a derecha; confírmalo con la lógica de la historia. Los bordes inclinados son comunes, así que usa polígonos reales, no rectángulos.
2. Corre `panel_grid.py check` y revisa `check_panels.jpg` antes de gastar créditos.
3. En el sandbox: descarga las páginas, corre `crop_panels.py`, pide las URLs con `media_upload` (un archivo por panel) **antes** del comando, y en ese mismo comando sube cada panel con `curl -X PUT -H "Content-Type: image/jpeg" --upload-file panel.jpg 'URL'`. Después llama a `media_confirm`.
4. Agrupa los paneles en pares dentro de cada página (ver arriba cuándo usar 3).

### 3. Limpiar los paneles

`generate_image_batch` con un request por panel: `seedream_5_5`, `resolution: 2k`, `aspect_ratio: auto`, el panel como `image_references`. Cuesta 1.5 créditos cada uno. Ajusta la lista de fondos al escenario del manga:

```text
Edit this black-and-white manga panel: remove every speech bubble, caption box, title box and hand-lettered sound-effect text, and repaint those areas so they blend seamlessly with the surrounding artwork (background, bamboo, rain, mist, water, speed lines). Keep everything else exactly unchanged: same characters, poses, composition, framing, line art and screentones, still black-and-white manga. No text, letters or bubbles anywhere.
```

Revisa los resultados con una hoja de contacto en el sandbox (`image_paths`). Los `job_id` de estas ediciones se pasan directo como `value` en las referencias del paso 5.

### 4. Hoja de color

Una sola imagen con `seedream_5_5`, en 16:9 y 2k, usando las páginas originales como `image_references` (que traigan globos no importa). Describe a cada personaje tal como está dibujado y fija una paleta explícita: piel, ojos, ropa y armas. Fondo gris claro liso y sin texto. Ejemplo que funcionó:

```text
Character color model sheet for a Japanese TV anime adaptation. Recreate the two characters drawn in the attached black-and-white manga pages as clean, full-color anime cel-shaded designs. Keep their shapes, proportions, costumes and props exactly as drawn in the manga; only add color and anime cel shading.
LEFT, the hero: a small bipedal frog ronin, full body standing, three-quarter front view. Bright leaf-green skin with darker olive spots, pale cream-yellow throat and belly, large golden-amber eyes, white cloth hachimaki headband with two trailing tails, tattered earth-brown cloak tied at the neck, off-white loincloth with a deep indigo sash, katana with black-wrapped hilt and gold tsuba on his back.
RIGHT, the guardian: a giant toad samurai, about three times taller, dark olive-brown warty skin with mossy patches, pale belly, glowing pale-white eyes, sharp teeth, dark iron shoulder guards laced with faded crimson cords, thick white shimenawa rope with zigzag paper streamers, long thick tail, naginata with dark wooden shaft.
Both side by side on the same ground line, to scale, plain light-grey background, soft even lighting. No text, no labels, no speech bubbles, no panel borders.
```

Revísala antes de seguir. Guarda su `job_id`: sirve para los episodios siguientes.

### 5. Clips de Happy Wan

Usa `generate_video_batch` con `model: happy_wan`, `mode: generate`, `resolution: 1080p`, `aspect_ratio: 16:9` y `generate_audio: true`. En `medias` van, como `image_references` y en este orden: el panel A limpio, el panel B limpio (y el C si aplica) y la hoja de color al final.

Para la duración, calcula unos 3 s por panel de pura acción y de 4 a 5.5 s por panel con diálogo, y suma más si la línea es larga. Por par funcionó bien entre 7 y 10 s.

Escribe las indicaciones en inglés, porque el modelo las sigue mejor, y los diálogos en el idioma original:

```text
Image 1 and Image 2 are two consecutive black-and-white manga panels used only as the storyboard: Shot 1 recreates the composition of Image 1, then Shot 2 recreates the composition of Image 2. Never show the panels themselves or any panel borders. Image 3 is the color model sheet: {personajes del clip} must match its designs and colors exactly, in full color.

Shot 1 (0s-{corte}s), from Image 1: {tamaño de plano y movimiento de cámara}, {acción}, {entorno}. {efectos de sonido}. {Personaje} says quietly in Japanese: 「{línea}」
Shot 2 ({corte}s-{duración}s), from Image 2: {...}. He shouts in Japanese: 「{línea}」

Style: full-color Japanese TV anime, high-budget sakuga animation, cel shading, clean line art, hand-painted backgrounds, {paleta}, dramatic lighting. {Descripción de voces, idéntica en todos los clips}. Audio: dialogue, ambience and sound effects only, no background music. No subtitles, no on-screen text, no speech bubbles, no watermark.
```

- Repite la misma descripción de voz en cada clip. Por ejemplo: "The frog has a young adult male Japanese voice, clear and determined; the toad has a very deep, booming, gravelly old male Japanese voice."
- Las voces van por defecto en el idioma del manga (japonés si los globos están en japonés) y los subtítulos en el idioma del usuario. Al final, ofrece doblaje con el flujo `/dubbing` de Higgsfield.
- Revisa el avance con `jobs_wait` cada 15 s. Cada clip tarda de 10 a 15 minutos. Mientras tanto, prepara el montaje: fuentes, `make_assets.py` y música.
- Los clips salen en 1920x1080, a 24 fps y con AAC de 48 kHz. Duran lo pedido más 0.042 s, y el corte cae justo en el segundo indicado.

### 6. Música continua

Usa `generate_audio` con `elevenlabs_music_v2_5`, `force_instrumental: true` y `duration` igual a la suma de los clips más la tarjeta final. Describe las secciones con tiempos que sigan la historia: intro tranquila, tensión, golpe fuerte cuando aparece el monstruo, batalla y remate. Unos 52 s cuestan 7.5 créditos.

La música no respeta los tiempos al segundo. Mide su curva de energía en el sandbox (RMS cada 0.5 s con numpy) y ajusta `music.delay` en el config para que el golpe más fuerte caiga en el momento clave; con la rana fueron 1.6 s. `build.py` la mezcla a `volume` 0.38 y la baja con sidechain cuando hay diálogo.

### 7. Analizar los clips

Corre `analyze_clips.py` en el sandbox con las URLs de los resultados (`result_url` de `jobs_wait`) y revisa las hojas de contacto con `image_paths`.

- **Corte de panel:** usa el corte detectado más cercano al tiempo que pediste. Los cortes extra suelen ser destellos o chispas.
- **Subtítulos:** el tiempo de cada uno es el inicio del clip en el timeline más el segmento de whisper (inicio −0.05 s, fin +0.1 s). No uses el texto de whisper: confunde kanji homófonos (聖域 → 正義). Traduce la línea original del globo.
- No subtitules gruñidos ni gritos sin palabras. Los pensamientos van entre paréntesis con `"style": "inner"`, que los pinta en azul pálido.
- Iguala volúmenes con `gain_db` por clip, dejando todos a unos 2 dB entre sí. Un intro más bajo puede quedarse así si es intencional.

### 8. Montaje

1. Llena el config: `pages` (rutas en el sandbox), `clips` (con `file`, `panels`, `dur`, `cuts` y `gain_db`), `subs`, `end` (con `box` para iluminar el texto final de la página) y `music`.
2. Corre `make_assets.py config.json` y revisa un cuadro compuesto si cambiaste el diseño.
3. Corre `build.py config.json` en un `sandbox_exec` con `background: true` y `size: "xl"`; va a unas 0.65x tiempo real. Revisa el avance con `tail` sobre el log.

### 9. Revisión y entrega

- Saca fotogramas fijos de cada cambio de panel, del subtítulo más largo y de la tarjeta final (`-ss` antes de `-i`) y míralos con `image_paths`.
- Corre whisper sobre el audio final y confirma que cada línea cae dentro de su ventana de subtítulo. Revisa también que la sonoridad ronde -14 LUFS.
- Si algo se ve mal (por ejemplo, una palabra sola en la segunda línea de un subtítulo), corrígelo y vuelve a renderizar: tarda un par de minutos.
- Pide la URL con `media_upload` (`.mp4`, `video/mp4`), súbelo con PUT desde el sandbox, llama a `media_confirm` con `type: video` y luego a `show_result` con `action: "manga_to_anime"` y el `media_id`.
- Reporta la duración y el formato, los créditos gastados (consulta `balance` antes y después) y un siguiente paso: doblaje al idioma del usuario o el siguiente episodio, reutilizando la hoja de color y las voces. Si el workspace local no llega al CDN, dile al usuario que lo descargue desde el reproductor de Higgsfield.

## Costos y tiempos (diciembre de 2026; cotiza siempre con `estimate_*`)

| Paso | Modelo | Costo |
|---|---|---|
| Limpiar panel | `seedream_5_5` 2k | 1.5 por panel |
| Hoja de color | `seedream_5_5` 2k | ~1.5 |
| Clip | `happy_wan` 1080p (720p) | 4 por segundo (2) |
| Clip premium | `happy_wan_prime` 1080p | 6.5 por segundo |
| Música | `elevenlabs_music_v2_5` | ~0.15 por segundo |

Episodio de 12 paneles: unos 200 créditos de video más unos 30 de extras. Tiempo total: de 25 a 35 minutos, casi todo de espera de Happy Wan.

## Límites y fallas conocidas

- **Concurrencia:** se permiten 8 trabajos a la vez por cuenta (imágenes y videos) y 6 videos. Lo que pase del límite regresa como `submission_failed: Rate limit`; reenvía solo esos índices cuando se libere lugar. Es un límite de concurrencia, no de créditos, así que no abras el widget de planes por esto.
- **`nsfw` en peleas:** suaviza la redacción (ver arriba) y reintenta solo ese clip. No se cobra.
- **Tiempo de espera en `sandbox_exec`:** los comandos en primer plano tienen un máximo de 120 s. Cualquier render o análisis largo va con `background: true`. Si una llamada regresa con "Bad Gateway", revisa con `pgrep` y con los archivos de salida qué alcanzó a hacer antes de repetirla.
- **Videos incompletos:** `build.py` necesita que todos los clips tengan audio, así que genéralos con `generate_audio: true`.
