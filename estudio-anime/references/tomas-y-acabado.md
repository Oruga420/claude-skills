# Tomas con modelos de video y acabado

AniSora, FramePack, Wan2.2, LayerDiffuse y Video2X.

## Regla común: siempre desde una imagen

Texto a video inventa un personaje nuevo cada vez. El camino es:

1. Arma el **cuadro inicial** con la hoja de modelo y el fondo, compuesto como quieres la toma. `three-vrm` ayuda con la cámara.
2. Revisa ese cuadro como si fuera la toma final. Un error ahí se multiplica por 81.
3. El prompt describe **solo el movimiento y la cámara**, más los tres rasgos fijos del personaje.
4. Una acción por clip. Dos acciones son dos tomas.
5. Genera a baja resolución para elegir y repite con la misma semilla a la buena.

Pide siempre "sin texto". Los letreros van en el montaje.

## AniSora: las tomas fuertes

**Lo mejor:** movimiento con estilo de serie. Acepta el primer cuadro, el del medio y el último, así que se controla dónde empieza y dónde acaba un golpe.

```bash
cd anisoraV3.2
python generate_txt_new.py --task i2v-A14B --size 1280*720 --ckpt_dir Index-anisora-V3.2 \
  --prompt_list tomas.txt --save_dir salida --sample_steps 8 --sample_shift 5 --sample_guide_scale 1 \
  --ckpt_dir_lowname low_noise_model --ckpt_dir_highname high_noise_model --base_seed 4096 --frame_num 81
```

Formato de `tomas.txt`, una toma por línea. **El README lo escribe al revés; el código lo lee así, con el prompt primero:**

```text
PROMPT@@imagen.png&&0
PROMPT@@inicio.png,golpe.png,final.png&&0,0.5,1
```

El prompt termina siempre con esta cola:

```text
... aesthetic score: 5.5. motion score: 3.0. There is no text in the video.
```

- `motion score` de 2 a 4. Dos para diálogo, tres normal, cuatro para pelea.
- Prompts largos y en inglés: describe personaje, acción paso a paso, cámara y luz.
- Sale a 16 fps. 81 cuadros son 5 s, y el número debe ser múltiplo de 8 más 1.
- De 16 a 24: con `cadencia: 2` queda natural. Si la toma necesita ir a unos, pásala antes por RIFE x3 (abajo).
- **Giro de 360:** mismo comando con una imagen de frente sobre blanco y un prompt que empiece con "A 360-degree turning and circling video of an anime character. This is a long shot with a pure white background."
- Memoria: el paquete de V3.1 en ModelScope (`wan.7z`) está hecho para 12 GB. V3.2 parte de Wan2.2 A14B y pide GPU grande o rentada. Los pesos de V3 pasan de 80 GB: revisa el disco.
- En `anisoraV3.2`, el README menciona `req-fastvideo.txt`, que no está en la carpeta. Instala solo `requirements.txt`.

## FramePack: planos largos en laptop

**Lo mejor:** 60 s continuos con 6 GB, sin que el personaje se derrita.

- Windows: paquete de un clic; corre `update.bat` antes de `run.bat`. Linux: `python demo_gradio.py`. Es una interfaz web, sin línea de comandos oficial.
- Prompt corto y de movimiento: "The girl walks slowly along the pier, coat swaying, lantern in hand."
- TeaCache encendido para probar, apagado para la toma final: el autor avisa que cambia el resultado.
- Sale a 30 fps y en laptop va lento: en una 4090 son 1.5 a 2.5 s por cuadro, y una laptop tarda de 4 a 8 veces más. Un plano de 8 s puede llevar una hora o más.
- Mejor para caminar, bailar o respirar que para acciones con principio y fin.

## Wan2.2: escenarios, y personajes que hablan

**TI2V-5B** es el que cabe en casa. 24 fps, 121 cuadros (5 s), 1280x704:

```bash
python generate.py --task ti2v-5B --size 1280*704 --ckpt_dir ./Wan2.2-TI2V-5B --offload_model True --convert_model_dtype --t5_cpu \
  --image fondo.png --prompt "anime background art, slow push in over a harbor at dusk, waves moving gently, no people, no text"
```

El repo pide 24 GB. Con 8 GB usa **ComfyUI** (plantilla oficial "Wan2.2 5B video generation", que descarga a RAM lo que no cabe).

- Úsalo para paisajes, ciudades, mar, nubes y multitudes lejanas. Para caras de anime, AniSora es mejor.
- **S2V-14B:** imagen y audio, y el personaje habla o canta. Se conecta con CosyVoice (`--enable_tts`). Pide 80 GB: rentado.
- **Animate-14B:** imagen y video tuyo, y el personaje copia tu actuación. Primero `preprocess_data.py`, luego `--task animate-14B`.
- El modelo base no es de anime. Dilo en el prompt y empieza desde una imagen que ya lo sea.

## LayerDiffuse: lo que no se puede recortar

**Lo mejor:** transparencia real en humo, fuego, vidrio, magia y pelo suelto.

- Es una extensión de Stable Diffusion WebUI Forge. Se instala desde su URL y baja sola sus modelos.
- Método "Only Generate Transparent Image (Attention Injection)" con un checkpoint SDXL de anime, 1024x1024, 20 pasos.
- Para un efecto animado, genera de 4 a 8 dibujos con el mismo prompt y semillas seguidas, y júntalos a treses:

```bash
ffmpeg -framerate 8 -i aura_%02d.png -c:v libvpx-vp9 -pix_fmt yuva420p -auto-alt-ref 0 E/fx/aura.webm
```

  Entra al plan como `"fx": [{"archivo": "fx/aura.webm", "t": 0.5, "dur": 1.0, "mezcla": "screen"}]`.
- También sirve para personajes de fondo y utilería que se mueven con GSAP en el montaje.
- No recibe cambios desde 2024. Si Forge falla, un modelo de imagen con fondo transparente cumple.

## Video2X: el último paso

**Lo mejor:** escalar línea de anime sin emborronarla.

```bash
video2x -i entrada.mp4 -o salida.mp4 -p realesrgan -s 4 --realesrgan-model realesr-animevideov3
video2x -i entrada.mp4 -o salida.mp4 -w 3840 -h 2160 -p libplacebo --libplacebo-shader anime4k-v4-a+a   # más rápido
video2x -i entrada.mp4 -o salida.mp4 -p rife -m 3 --rife-model rife-v4.26
```

Cuándo entra:

| Caso | Momento |
|---|---|
| Toma cruda chica (AniDoc a 512x320, pruebas a 480p) | antes de `conformar.py`, con `realesrgan` x4 |
| Entrega en 4K | al final, sobre el MP4 revisado, con Anime4K o `realesrgan` x2 |
| AniSora que debe ir a unos | RIFE x3 pasa de 16 a 48 fps y `conformar.py` toma uno de cada dos |

**No interpoles el episodio terminado.** RIFE inventa los dibujos intermedios que la cadencia quitó a propósito: borra los cuadros de impacto, dobla las bocas y todo queda como telenovela. Solo sirve en paneos y en crudos que vayan a unos.

El escalado también afila el grano: si la meta es 4K, conforma con `grano: 0`, escala, y agrega grano al final.

Después de escalar, revisa cara, manos y líneas finas al 100%.
