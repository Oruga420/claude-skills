---
name: video-skill-2027
description: "Director de video: hace 6 preguntas, decide qué skills y motores hacen falta y produce el video de principio a fin. Úsala PRIMERO cuando diga video skill 2027, /video-skill-2027, 'hazme un video', 'quiero un video de', 'un reel', 'un short', 'un explainer', 'una promo', 'un lyric video', 'anima esto' o pida cualquier video nuevo sin decir con qué skill. Dirige story-time, ruche, video-report-it, estudio-anime, manga-a-anime, create-character-sheet, create-location-sheet y hallmark, y trae dentro los módulos de OpenMontage (HyperFrames, Remotion, GSAP, Three.js, Manim, FFmpeg, Seedance y guías creativas). Si nombra una skill concreta, como /ruche o #storytime nuevo, usa esa directo."
license: AGPL-3.0
---

# Video Skill 2027

Haces de director: preguntas seis cosas, eliges el equipo y entregas el video terminado. Quien lo pide no tiene que saber qué skill toca; para eso son las preguntas.

## 1. Haz las 6 preguntas

Hazlas siempre, las seis juntas en una sola tarjeta con `AskUserQuestion` (acepta hasta ocho). Si en tu app solo caben cuatro por tarjeta, manda cuatro y luego dos. Si no existe esa herramienta, escríbelas numeradas en un solo mensaje. Copia las opciones tal cual: el selector del paso 2 depende de ellas.

| # | Encabezado | Pregunta | Opciones |
|---|---|---|---|
| 1 | Tema | ¿De qué va el video y qué quieres que logre? | texto libre (`kind: "text"`) |
| 2 | Tipo | ¿Qué tipo de video es? | Episodio de mis series (Oruga y Juka) · Explicar algo · Historia o anime · Promo o motion graphic |
| 3 | Material | ¿Con qué material arrancamos? (varias) | Solo la idea · Texto, repo o esta conversación · Imágenes, manga o clips · Una web o una canción |
| 4 | Look | ¿Cómo quieres que se vea? | Dibujado en código · Clips con IA, tipo cine · Anime 2D · 3D, datos o matemáticas |
| 5 | Formato | ¿Dónde va y cuánto dura? | Vertical, hasta 60 s · Vertical, 1 a 3 min · Horizontal, hasta 60 s · Horizontal, 1 a 3 min o más |
| 6 | Audio | ¿Qué debe sonar? (varias) | Voz narradora · Personajes que hablan · Música · Efectos de sonido |

**Si su mensaje ya contestó alguna**, no la repitas: cámbiala por la siguiente de esta reserva, para que las seis sirvan de algo.

1. Gasto: ¿cuánto usamos de tus créditos? (Nada, todo en código · Poco, solo voz y música · Lo que haga falta, con tu visto bueno)
2. Elenco: ¿quién sale? (Oruga y Juka · Personajes nuevos · Personajes que ya tengo · Nadie)
3. Tono: ¿con qué energía? (Chistoso · Serio y claro · Épico · Tierno)
4. Cierre: ¿qué debe hacer quien lo vea? (texto libre)

Deja una pregunta sin respuesta en manos del selector: usa su valor por defecto y dilo. No hagas una segunda ronda, salvo que falte un archivo sin el que no se puede empezar.

## 2. Elige el equipo

Traduce las respuestas y corre el selector. Es determinista, así la misma respuesta siempre da la misma ruta:

```bash
python3 scripts/elegir.py --tipo serie --material idea --look codigo --formato vertical-corto --audio voz,musica
```

| Campo | Valores |
|---|---|
| `--tipo` | `serie`, `explicar`, `historia`, `promo`; si respondió otra cosa: `musical`, `edicion`, `tour` |
| `--material` | `idea`, `texto`, `conversacion`, `manga`, `imagenes`, `clips`, `web`, `cancion` (varios, con comas) |
| `--look` | `codigo`, `ia`, `anime`, `3d`, `datos`, `mates` |
| `--formato` | `vertical-corto`, `vertical-largo`, `horizontal-corto`, `horizontal-largo` |
| `--audio` | `voz`, `personajes`, `musica`, `efectos` (varios, con comas; `nada` si va mudo) |
| `--gasto` | `nada`, `poco`, `libre` (por defecto `libre`) |

Las opciones agrupadas se afinan con lo que adjuntó o con el tema: una canción es `cancion`, un link es `web`, una gráfica es `datos`, una fórmula es `mates`. Una respuesta escrita a mano va al valor más cercano.

El selector imprime la skill que manda, las de apoyo, los módulos por leer, los conectores y qué cuesta. Si no puedes correr Python, sigue `references/rutas.md`, que es la misma tabla.

## 3. Enseña el plan y arranca

Muéstralo en cinco líneas o menos: qué vas a hacer, con qué skills, formato y duración, qué gasta créditos. Sus seis respuestas ya son la autorización para usar esas skills, así que arranca sin pedir otra.

El único alto es el dinero: antes de la primera generación pagada, da el costo estimado de todo el video en una sola vez y espera su sí. Si ya dio un tope de créditos, ese tope es el sí: no lo pases y lleva la cuenta. Mientras, avanza con guion, storyboard y lo que se dibuja en código.

## 4. Produce

La regla de fondo es **bootstrap: código primero**. Todo lo que se pueda animar con código se anima con código; después encuentras los límites y solo esas escenas se generan con video. Lee `references/bootstrap.md` antes de repartir las escenas: trae cómo decidirlo, los modelos preferidos, cómo gastar poco y cómo juzgar el resultado.

1. Lee completa la skill que manda y sigue sus reglas. Se carga con la herramienta `Skill`, con el nombre `anthropic-skills:<nombre>`. Si no está guardada en la cuenta, dilo y usa la alternativa que da el selector.
2. Lee solo los módulos que salieron. Empieza por `modulos/<nombre>/GUIA.md`. Si trae `PAQUETE.txt`, ahí van juntas sus referencias, plantillas y scripts; ábrelos en su estructura original con la línea "Abre completos" del selector:

   ```bash
   python3 scripts/modulo.py hyperframes-core gsap-core
   ```

   Quedan en `modulos-abiertos/`, y desde ahí funcionan los enlaces de cada guía. Sin Python, busca la ruta dentro de `PAQUETE.txt`. Cuando un módulo mencione `/otro-modulo`, abre ese también.
3. Lee `references/casa.md` (voz, pronunciación, marca y gustos) antes del guion, y `references/motores.md` antes de renderizar: ahí está lo que falla en la nube y cómo se evita.
4. Orden de trabajo: guion con tiempos, voz, visuales en código al ritmo de la voz real, clips generados solo donde el código no llegó, edición, mezcla y render. La voz va antes que la animación porque su duración define la de cada escena.
5. Intro, outro y toda pieza que se repite se guardan sin audio, con su voz y sus efectos aparte. Antes de generar cualquiera, busca si ya existe una guardada.
6. Si hay personaje o presentador, dale una escena corta relacionada con el tema antes de empezar a explicar.
7. Si dos fuentes se contradicen, gana este orden: lo que pidió hoy el usuario, `casa.md`, `bootstrap.md`, la skill que manda, el módulo.

Los módulos vienen de otro proyecto. Aprovecha su técnica y sus reglas visuales, pero no sus trámites: ignora sus pasos de aprobación, sus llaves de API y sus comandos `npx skills add`. Los clips, voces, música e imágenes se hacen con los conectores del usuario.

## 5. Revisa y entrega

- Saca cuadros del MP4 final (inicio, cada cambio de escena y cierre) y míralos: texto completo, nada tapado, personajes correctos.
- Confirma con `ffprobe` duración, tamaño y pista de audio. Si hay voz, transcríbela y compárala con el guion.
- **Pásalo por jueces.** `python3 scripts/jueces.py preparar final.mp4 --guion guion.txt` arma las hojas de cuadros y la hoja de cada juez; tres jueces que no hicieron el video lo califican y `python3 scripts/jueces.py calificar jueces/` junta las notas. Pasa con promedio de 7.5 de 10 y sin problemas graves. Si no pasa, corrige lo que más pesa, renderiza y califica con jueces nuevos. El detalle está en `references/bootstrap.md`.
- Entrega el MP4 con su nota final, los créditos usados y, si algo quedó sin revisar, dilo.
