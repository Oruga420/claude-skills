# Personajes y rigs

Hoja de modelo, See-through, Mesh Avatar Studio, LangCore Live2D, Inochi2D y three-vrm.

## Elegir

| Necesitas | Usa | Trabajo manual |
|---|---|---|
| Que hable de busto, hoy | Mesh Avatar Studio | casi nada |
| Cuerpo entero con ropa y pelo que se mueven | LangCore Live2D | medio |
| Un protagonista para 20 episodios | See-through y luego Inochi2D | alto, una sola vez |
| Cámara libre alrededor | three-vrm | nada si ya hay VRM |

## Hoja de modelo

Se hace primero y se usa en todo. Con un modelo de imagen (Higgsfield, ElevenLabs creativo o el que haya), con LayerDiffuse, o a mano:

- frente, tres cuartos, perfil y espalda, a la misma altura, brazos un poco separados del cuerpo
- seis caras: neutral, feliz, triste, enojada, sorprendida y ojos cerrados
- paleta en hexadecimal con luz y sombra de cada material
- tres rasgos que nunca cambian, escritos: "impermeable amarillo, botas rojas, ojos turquesa"

Esos tres rasgos se repiten **palabra por palabra** en cada prompt de video. Es la mitad de la consistencia.

AniSora puede girar al personaje 360 grados desde el frente (ver `tomas-y-acabado.md`): saca de ahí perfil y espalda.

## See-through: una ilustración en capas

**Lo mejor:** hasta 23 capas con lo que estaba tapado ya pintado, en PSD.

```bash
# desde la raíz del repo; corre siempre ahí
python inference/scripts/inference_psd_quantized.py --srcp hoja_frente.png --save_to_psd     # 8 GB
python inference/scripts/inference_psd.py --srcp hoja_frente.png --save_to_psd --group_offload  # 12 GB
python inference/scripts/inference_psd.py --srcp hoja_frente.png --save_to_psd               # 16 GB
```

- Sale en `workspace/layerdiff_output/`. Si aun así no cabe, baja con `--resolution 1024`.
- Separa manos izquierda y derecha con `heuristic_partseg.py seg_wlr`, y por profundidad con `seg_wdepth`.
- Los autores lo dicen claro: **no es un Live2D automático.** Da las capas; falta el rig. De ahí sigue Inochi Creator, o las herramientas de la comunidad que su README enlaza: StretchyStudio y Anime2.5DRig reciben ese PSD en el navegador.
- Revisa el PSD capa por capa sobre un fondo de color fuerte. Los errores se esconden detrás del pelo.
- Sin GPU: Space 24yearsold/see-through-demo, 1 o 2 al día.

## Mesh Avatar Studio: diálogo

**Lo mejor:** de un busto a un personaje que habla, sin rig a mano y pensado para que lo opere un agente.

```bash
npx --yes create-mesh-avatar-studio && cd mesh-avatar-studio
npx playwright install chromium && npm run doctor
```

1. Lee `skills/create-avatar/SKILL.md` y `docs/agent-guide.md` y síguelos completos, con sus revisiones. Toma unos 30 minutos.
2. Entrada ideal: PNG de frente, cabeza y hombros, fondo transparente, boca cerrada y nada tapando la cara.
3. Los ojos cerrados y las bocas dibujadas mejoran mucho el resultado. Para eso hay que mandar la ilustración a un modelo de imagen: avisa antes.
4. Para sacar la toma: Export, Images & video, WebM con el archivo de audio de la línea (hasta 60 s). Chrome y Edge graban con transparencia.
5. El WebM transparente va encima de un fondo. Dos formas: compón fondo y avatar con ffmpeg y guarda `crudas/<id>.mp4`, o deja el fondo como toma y agrega el avatar en `fx` con `archivo` (queda completo y apoyado abajo; `posicion: "20% 100%"` lo corre a la izquierda).

```bash
ffmpeg -loop 1 -i fondo.png -c:v libvpx-vp9 -i avatar.webm -filter_complex "[1:v]scale=-2:1000[a];[0:v][a]overlay=(W-w)/2:H-h:shortest=1" -c:v libx264 -crf 14 E/crudas/t04.mp4
```

(`-c:v libvpx-vp9` antes del WebM es obligatorio: sin eso ffmpeg pierde la transparencia.)

## LangCore Live2D Studio: cuerpo entero

**Lo mejor:** física de pelo, falda y colas, poses, vestuario y expresiones, en WebGL2 y sin el SDK de Live2D.

- Solo `git clone`. El propio autor avisa de instaladores de Windows falsos con posible malware.
- Trae su skill: `.agents/skills/nb3-live2d-studio/SKILL.md`. Para agregar un personaje, sigue la fase 1 y la 5. No reconstruyas el motor.
- Las capas salen de un modelo de imagen en cuatro pasadas. Si ya tienes capas RGBA alineadas, parte de ellas: la fase 1 las valida y genera solo las que falten.
- La revisión más importante es la suya: esconde la cara y mira el pelo de atrás. Si hay un hueco con forma de cara, repítelo.
- Para la toma: la SAR Card exporta MP4. Para algo a medida, abre `?char=<id>` con Playwright y captura cuadro por cuadro.
- Código AGPL. El arte incluido es CC BY-NC-ND: no lo uses en el episodio. Un personaje tuyo, con capas y rig tuyos, es tuyo.

## Inochi2D: el protagonista de siempre

**Lo mejor:** formato abierto, deformación fina y el rig queda para toda la serie.

- El repo es la librería. Se trabaja en **Inochi Creator**, una app de escritorio que exporta imagen, video y el archivo `.inp`.
- Flujo: PSD de See-through, importar en Inochi Creator, mallas, parámetros (cabeza en X y Y, ojos, boca, respiración) y física en el pelo.
- Es trabajo manual del usuario. Tu parte: dejar el PSD limpio y con nombres claros, escribir la lista de parámetros y rangos, y seguir con el resto del episodio mientras tanto.
- Conviene si el personaje sale en más de 5 episodios.

## three-vrm: previz y cámara libre

**Lo mejor:** probar en minutos lo que en un modelo de video cuesta horas.

- `npm install three @pixiv/three-vrm`. El VRM sale de VRoid Studio o de un modelo con licencia que lo permita: léela en sus metadatos.
- **Previz:** monta la escena con cajas y el VRM, prueba la cámara y saca un cuadro limpio. Ese cuadro es la imagen inicial de AniSora, Wan o FramePack, y la composición ya viene resuelta.
- **Toma final:** funciona con contorno MToon, fondo pintado en plano y `cadencia: 2`. A 24 cuadros parejos se ve como videojuego; a doses, como anime 3D.
- Para render repetible, el tiempo lo da el cuadro y no el reloj: `mixer.setTime(t)`, luego `vrm.update(0)` y dibujar. En HyperFrames se engancha al evento `hf-seek`.
- La física del pelo de VRM guarda estado entre cuadros. Para un clip final avanza desde el cuadro 0 con paso fijo y captura en orden.
