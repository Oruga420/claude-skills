# Motores: cuál usar y cómo no trabarse

Probado en el entorno de Claude en la nube el 24 de diciembre de 2026: los cuatro primeros renderizan un MP4 real.

| Motor | Para qué | Arranque |
|---|---|---|
| HyperFrames | Motion graphics, promos, texto en movimiento, web a video, ritmo musical. Es el motor por defecto | `bash scripts/nuevo_hf.sh proyecto portrait` |
| Three.js dentro de HyperFrames | Objetos y escenas 3D | `bash scripts/nuevo_hf.sh proyecto portrait --three` |
| Remotion | Lo que ya vive en React: `ruche`, `video-report-it`, subtítulos palabra por palabra | `npx remotion render ... --browser-executable=/usr/bin/google-chrome` |
| ManimGX | Matemáticas y explicaciones con fórmulas | `pip install manimgx`, luego `manimgx inspect escena.py` y `manimgx render escena.py` |
| FFmpeg | Cortar, unir, mezclar audio, exportar | Ya instalado |

## En la nube

- **Sin internet abierto.** El render no puede bajar nada de un CDN ni de Google Fonts. `nuevo_hf.sh` deja GSAP y Three.js en `lib/`. Las fuentes salen de npm (`@fontsource/anton`, por ejemplo) o de `story-time/assets/fonts`.
- **Manim clásico no instala.** Usa `import manimgx as m`: acepta casi todo el código de Manim CE, así que el módulo `manimce-best-practices` sigue sirviendo.
- **Sin tarjeta gráfica y con dos núcleos.** Unos 3 segundos de 3D en vertical tardan cerca de 20 segundos. Prueba con cuadros sueltos antes del render final y corre un render a la vez.
- **Chrome** ya está en `/usr/bin/google-chrome`. No descargues otro.
- **Flujos que no vienen.** El mapa de `hyperframes` menciona `/product-launch-video`, `/faceless-explainer`, `/general-video`, `/pr-to-video`, `/embedded-captions`, `/talking-head-recut` y `/slideshow`. No están incluidos: arma esa pieza con `hyperframes-core`, `hyperframes-animation` y la ruta que dio el selector.
- **Skills dentro de HyperFrames.** Exporta `HYPERFRAMES_SKIP_SKILLS=1`; todo lo necesario ya está en `modulos/`.

En una computadora propia, `ruche` y los renders pesados siguen las reglas de su propia skill.

## Qué hace cada conector

| Necesitas | Conector |
|---|---|
| Voz, diálogos, efectos, transcripción | ElevenLabs |
| Canción o música de fondo | Suno, o música de ElevenLabs |
| Clips con IA, imágenes, lipsync, avatar, voz integrada | Higgsfield |

- Los módulos de Seedance, Gemini Omni, MiniMax y FLUX sirven para **escribir mejores prompts**. Sus llaves y rutas de API no aplican: revisa qué modelos ofrece hoy Higgsfield y usa ese nombre exacto.
- Si un conector no está en el chat, busca y sugiere la conexión; mientras, avanza con lo que se dibuja en código.
- Qué modelo usar para imagen y video, en qué resolución y con qué presupuesto: `references/bootstrap.md`.
- Pide el costo antes de generar y no repitas una generación para "reintentar": se cobra otra vez.
- Baja cada resultado al proyecto antes de componer. Si el entorno no puede bajarlo, pide al usuario que lo adjunte.
