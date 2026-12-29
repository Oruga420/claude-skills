# Reglas de la casa

Lo que ya está decidido para los videos de la serie. Lo que pida hoy el usuario gana sobre esta lista.

## Voz

- Voz: la de la serie, en ElevenLabs. Su ID vive en la variable de entorno `ELEVENLABS_VOICE_ID`, nunca en este archivo. Si no está definida, elige una con la lista de voces de la cuenta y di cuál usaste.
- Modelo: el más nuevo de ElevenLabs (hoy `eleven_v4`). Nunca v2.
- "Juka" lleva jota española, como "juca". Nunca "Yuka".
- Marcas en inglés: que se entiendan. Ya fallaron HappyWan (sonó "hapion") y Midjourney (sonó "miurni"). Escribe la versión fonética solo en el texto que va a la voz; en pantalla va el nombre correcto. Prueba una línea corta antes de generar todo.
- Otros personajes llevan otra voz, elegida de la lista de ElevenLabs.

## Sus series

Todas usan `story-time` para personajes, logos y cierre.

| Hashtag | Para qué |
|---|---|
| #StoryTime | Historias |
| #AprendiendoEnSesh | Explicaciones. Abre con el Oruga, el bong con sonido y luego el hashtag |
| #MientrasTantoEnTech | Noticias de tecnología |
| #AlertaTech | Lanzamientos y noticias urgentes |
| #SeshIdeas | Promos e ideas de producto |
| #PonteTrucha | Seguridad, hackeos y caídas; formato largo |
| #aiSimple, #AIDrama, #LoQueHaPasadoEnAI, #GuiasConSesh | Sin logo hecho: créalo con `scripts/make_hashtag_assets.py` de `story-time`, misma tipografía |

En cada episodio:

- Juka animada en código, con micrófono, en la intro.
- Juka abajo durante el video, haciendo algo relacionado con cada tema.
- Imágenes reales del tema detrás, con los gráficos en movimiento encima. Las personas reales se muestran tal cual, sin alterarles la cara ni el cuerpo.
- El logo, el Oruga y Juka salen de los assets originales, nunca redibujados.
- En noticias, cada dato lleva fuente consultada hoy.

## Gusto

- Nada genérico: animación que cuenta algo, no diapositivas con texto.
- Paleta de Sesh: tinta `#161412`, crema `#F4ECDF`, beige `#F4E6D0`, naranja `#E8743B`. Hashtags en Caprasimo, subtítulos en Montserrat 900, titulares en Anton.
- Textos sin guiones largos.
- Si corrige algo, entrega el video completo corregido, no un parche.
