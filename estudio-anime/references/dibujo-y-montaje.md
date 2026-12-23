# Dibujo por código, efectos, color y montaje

Claude Animation Base, p5.js, AniDoc, HyperFrames y Remotion.

## Claude Animation Base

**Lo mejor:** tomas completas pintadas por código, sin modelos ni GPU, y el método de revisión.
**Para:** comedia, sueños, chibi, recuerdos, paisajes ilustrados y cualquier toma cuando no hay GPU.

1. Clona, `npm install` y lee completo su `ANIMATION_GUIDE.md`. Trae la API entera: `paint`, `inkLine`, `through`, `glow`, `camBegin`, `emotions`, `jump`, `spring`, `onTwos`.
2. Una escena es un archivo en `src/scenes/`, cargado en `studio.html` en lugar de `demo.js`. Cada toma es `fn(t, lt, dur)` y debe dar siempre el mismo dibujo para el mismo `t`.
3. Fija `duration` y `bpm` en `src/config.js`.
4. Revisa con hojas y luego saca el clip:

```bash
node render.mjs --sheet=0.6,1.6,2.8 --cols=3 --w=620 --out=out/a.jpg
node render.mjs --strip=2.0:2.5 --cols=6 --w=320 --out=out/tira.jpg
node render.mjs --clip --range=0:3.4 --fps=12 --out=E/crudas/t01.mp4
```

Lo que aprendimos usándolo:

- **`--fps=12` es el truco.** La línea ya hierve 12 veces por segundo, así que se pinta la mitad y queda a doses. `conformar.py` lo sube a 24.
- **Sin GPU agrega `--soft-gl`.** Con colores planos (`wash`) tarda de 2 a 4 s por cuadro a 1080p; con acuarela (`fill`), 5 s o más. Una toma de 3.4 s son unos 2 minutos.
- **Para look anime**, no uses al personaje de muestra ni acuarela en las figuras: `wash` plano, contorno con `ink`, una sombra dura del lado contrario a la luz y ojos en capas (blanco, iris, media luna clara, pupila, dos brillos, pestaña gruesa). `assets/ejemplo-el-faro/faro.js` trae esas funciones: `cara`, `ojo`, `nina`.
- La guía prohíbe el texto dentro del dibujo. Respétalo: los letreros van en el montaje.
- Una silueta clara vale más que el detalle. El brazo que levanta algo tiene que salir del contorno del cuerpo.
- Carga una fuente de Google Fonts. Si no hay red avisa con un error que no afecta al dibujo.

## p5.js: efectos

**Lo mejor:** lo que en el anime va encima del dibujo, con transparencia y repetible.

Ya está envuelto. En el plan:

```json
"fx": [{"tipo": "lineas_foco", "t": 0.95, "dur": 0.4, "x": 0.41, "y": 0.42, "intensidad": 0.6, "color": "#fff4de"}]
```

| `tipo` | Para | Parámetros propios |
|---|---|---|
| `lineas_foco` | sorpresa, concentración, golpe | `x`, `y`: el centro, de 0 a 1 |
| `lineas_velocidad` | carrera, vuelo | `angulo`: 180 corre a la izquierda |
| `impacto` | el cuadro exacto del golpe; dura 0.25 s | `x`, `y` |
| `chispas` | choque, magia; explota en `t` | `x`, `y` |
| `petalos` | despedida, primavera | |
| `lluvia` | clima | |
| `motas` | intimidad, magia, polvo en la luz | |

`intensidad` va de 0 a 1 y `semilla` cambia el dibujo. `mezcla: "screen"` hace que sume luz.

Para un efecto nuevo, agrega una función a `F` en `fx_anime.js`: recibe `(p, o, t)` y solo puede depender de `t`. Nada de `random()` ni estado entre cuadros.

## AniDoc: del boceto al color

**Lo mejor:** colorea una secuencia de línea con la hoja del personaje como referencia.
**Pide:** Linux y unos 14 GB. Trabaja a 512x320 y 14 cuadros por pasada.

```bash
bash scripts_infer/anidoc_inference.sh
# por dentro: --all_sketch --matching --tracking --control_image toma.mp4 --ref_image hoja.png --output_dir results --max_point 10
```

- `--control_image` es un **video**. Si es a color, él mismo saca la línea de cada cuadro. Sirve filmar un boceto animado, un previz de `three-vrm` o una toma actuada.
- `process_video_to_14frame.py` elige 14 cuadros repartidos. El autor dice que suele aguantar hasta 72 si cambias `num_frames`.
- 14 cuadros a treses son 1.75 s. Es para tomas cortas: escríbelo así en el plan.
- La hoja y el boceto deben mostrar al personaje en un tamaño parecido.
- Siempre pasa por Video2X x4 antes de `conformar.py`.
- Sin GPU, hay un Space de Hugging Face de la comunidad: fffiloni/AniDoc.

## HyperFrames: el montaje

**Lo mejor:** el episodio completo es un HTML editable y el render sale igual cada vez.

`montar.py` escribe `montaje/index.html` con todo en su lugar. Para ir más lejos (tipografía cinética, mapas, títulos 3D, unos 450 bloques listos) instala sus propias skills con `npx skills add heygen-com/hyperframes` y usa `/hyperframes`.

Contrato que hay que respetar si se edita a mano:

- Todo lo que aparece lleva `class="clip"`, `data-start` y `data-duration` en segundos.
- La duración del video es la de `#root`. Lo que se pasa, se corta.
- Una sola línea de tiempo GSAP en pausa, registrada en `window.__timelines["main"]`.
- Se anima un hijo del `.clip`, no el `.clip`. Nada de `Math.random()` sin semilla, relojes ni `repeat: -1`.
- El segundo `fromTo` visible sobre el mismo elemento necesita `immediateRender: false`, o tapa lo anterior.
- `npx hyperframes check --json` antes de renderizar. `snapshot` para ver cuadros.

Los cambios de contenido van en `episodio.json`; `montar.py` reescribe el HTML. Si ya editaste el HTML a mano, no vuelvas a correrlo.

## Remotion: opening y ending

**Lo mejor:** una plantilla en React que se alimenta con datos: cada episodio cambia nombres, escenas y letra sin rehacer nada.

- ACE-Step ya trae una skill que hace esto: `.claude/skills/acestep-simplemv`. Toma la canción y la letra con tiempos (LRC) y saca el video con la letra sincronizada:

```bash
./scripts/render-mv.sh --audio op.mp3 --lyrics op.lrc --title "Título" --background arte.png --output op.mp4
```

- Para un opening de verdad, parte de esa plantilla y cambia el fondo por las tomas del episodio, cortando en múltiplos de `60 / BPM` segundos. Con 128 BPM, un compás dura 1.875 s.
- El resultado entra como una toma más, con `motor: "remotion"`, `cadencia: 1` y `foto: false`.
- Licencia: gratis para individuos y empresas de hasta 3 empleados. Con más hace falta licencia de empresa; en ese caso arma el opening en HyperFrames.
