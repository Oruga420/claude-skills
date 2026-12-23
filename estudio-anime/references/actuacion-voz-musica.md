# Actuación, voz y música

Open-LLM-VTuber, CosyVoice, Kalidokit, EasyVtuber y ACE-Step.

## Open-LLM-VTuber: ensayar al personaje

**Lo mejor:** hablar con el personaje antes de escribirlo.

1. Pon en su configuración la personalidad (de la story bible) y una voz provisional.
2. El usuario platica 5 o 10 minutos: lo contradice, lo hace reír, le pregunta por su miedo.
3. Del registro sacas tres cosas para `personajes[].descripcion`: cómo habla, qué evita decir y dos o tres muletillas. También líneas que sirven tal cual.

Corre con `uv run run_server.py`; la LLM puede ser local (Ollama) o por API. Los modelos Live2D de muestra son de Live2D Inc.: para ensayar, no para el episodio.

Sin instalarlo, el mismo ensayo se hace por texto contigo en el papel del personaje.

## CosyVoice 3: las voces

**Lo mejor:** una voz por personaje con una muestra corta, en español, japonés e inglés entre otros idiomas.

```bash
git clone --recursive https://github.com/QwenAudio/CosyVoice.git     # los submódulos son obligatorios
conda create -n cosyvoice -y python=3.10 && conda activate cosyvoice
pip install -r requirements.txt
python -c "from huggingface_hub import snapshot_download as d; d('FunAudioLLM/Fun-CosyVoice3-0.5B-2512', local_dir='pretrained_models/Fun-CosyVoice3-0.5B')"
python $S/voces.py E/episodio.json --solo t02        # una línea primero
```

- **La muestra lo es todo:** de 5 a 10 s, un solo hablante, sin música ni eco, con la energía del personaje. `ref_texto` debe decir exactamente lo que se oye.
- Fuentes válidas: el usuario actuando, alguien que dio permiso, o una voz diseñada desde cero. Actores de doblaje y famosos, no.
- `emocion`: fuerte, suave, feliz, triste, enojado, lento o rapido. Son las instrucciones que trae el modelo. Para matices, graba otra muestra con ese ánimo y úsala como referencia.
- También entiende marcas como `[breath]` y `[laughter]` dentro del texto.
- **Japonés:** pásalo a katakana. Lo pide el propio repo.
- **Nombres y marcas:** se leen mal seguido. Escribe la línea como suena en `texto` y la correcta en `sub`, que es lo que sale en el subtítulo.
- Genera tres tomas de las líneas importantes y elige.

Con el conector de ElevenLabs el flujo es igual: baja cada línea a la ruta que dice `archivo`.

`audio.py` empareja el volumen de todas las líneas, así que no hace falta normalizarlas.

## Kalidokit: tu cuerpo mueve al héroe

**Lo mejor:** movimiento con intención humana para un VRM, sin traje de captura.

El autor lo declaró obsoleto a favor de MediaPipe. Reparto actual:

- **Cara:** MediaPipe Face Landmarker con blendshapes, directo a las expresiones del VRM.
- **Cuerpo y manos:** `Kalidokit.Pose.solve(pose3D, pose2D, {runtime: "mediapipe", video})` y `Kalidokit.Hand.solve(puntos, "Right")` dan rotaciones para los huesos.

Para una toma, **graba primero y reproduce después**. En vivo tiembla y no se puede repetir:

1. Filma la actuación con el cuerpo completo y buena luz.
2. Procesa el video cuadro por cuadro y guarda las rotaciones en un JSON.
3. Suaviza (promedio de 3 a 5 cuadros) y exagera un poco: multiplica por 1.15 a 1.3 los giros de torso y cabeza.
4. Reproduce el JSON en `three-vrm` a doses.

El mismo video sirve de guía para AniDoc o Wan Animate.

## EasyVtuber: reacciones sin rig

**Lo mejor:** una imagen y tu cabeza. Nada más.

- Solo Windows 10 u 11, con gráfica dedicada. Su paquete ya armado ahorra la instalación.
- Entrada: PNG de 512x512 con transparencia, personaje de frente, cabeza y hombros.
- La cámara más fina es la de un iPhone con iFacialMocap (app de paga). Sin iPhone, OpenSeeFace con `--model 4`. También hay modo de ratón, que solo respira y parpadea.
- Saca la imagen a OBS por Spout2, que conserva la transparencia. Graba ahí.
- Úsalo en planos de escucha de 1 a 3 s: asentir, dudar, voltear. Con giros grandes se deforma.

## ACE-Step 1.5: opening, ending y fondo

**Lo mejor:** canciones completas en la máquina, con letra, BPM y tono fijos.

```bash
uv sync && uv run acestep-api        # deja la API en el puerto 8001
cd .claude/skills/acestep            # el repo trae su propia skill
./scripts/acestep.sh health
./scripts/acestep.sh generate -c "anime opening, J-rock, female vocal, bright, driving drums, distorted guitars, strings, catchy chorus" \
  -l "[Intro]
[Verse] ...
[Pre-Chorus] ...
[Chorus] ..." --duration 89 --bpm 176 --language es
```

- Lee `acestep-songwriting` antes de escribir la letra. El `caption` pesa más que todo: género, voz, instrumentos y ánimo. El BPM va en su parámetro, no en el caption.
- Pasa la letra completa. Lo que falte no se canta.
- Con 8 GB: DiT 2B turbo y el LM de 0.6B. Lo configura solo.
- `acestep-lyrics-transcription` saca los tiempos de la letra (LRC) para el karaoke en Remotion.
- Haz 4 versiones y elige por el coro.

Guía de tempo: balada de 70 a 90, aventura de 120 a 140, opening enérgico de 160 a 185.

**Música de fondo:** instrumental, sin melodía cantable bajo los diálogos. Una pista por escena, no por toma: si la música corta en cada corte, todo se siente roto. Deja al menos un momento del episodio sin música, justo antes de lo más importante.

Sin GPU: acemusic.ai, del mismo equipo, o el conector de Suno.

## Efectos de sonido

Tres capas bastan: ambiente continuo (lluvia, calle), sonidos de lo que se ve (pasos, tela, puerta) y acentos (golpe, brillo). Cada `impacto` necesita su sonido en el mismo cuadro. Pon el ambiente alrededor de -20 `db` y los acentos cerca de -5.
