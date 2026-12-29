# Producir bootstrap: código primero, video generado al final

Reglas generales para cualquier video, con o sin personajes propios. La idea de fondo: el código es gratis, repetible y exacto; un clip generado cuesta, cambia en cada intento y no se puede corregir por dentro. Por eso el dinero se gasta solo donde el código no llega.

## El orden

1. **Dibuja todo lo que se pueda con código.** Haz la lista de escenas y ponle a cada una una letra.
2. **Encuentra los límites.** Prueba las dudosas en código con un cuadro suelto y un segundo de movimiento. Sin prueba no hay límite, solo suposición.
3. **Genera solo esas.** Primero la imagen, después el clip a partir de la imagen aprobada.
4. **Edita.** Une código, clips, voz, música, efectos y subtítulos.
5. **Pásalo por jueces.** Se entrega con 7.5 de 10 o más.

| Letra | Qué es | Ejemplos |
|---|---|---|
| A | Código solo | Texto, números, gráficas, diagramas, mapas, contadores, interfaces, íconos, personajes por piezas, transiciones |
| B | Código sobre una imagen fija | Foto o ilustración con paralaje, luces, humo, partes recortadas que giran, un personaje encima |
| C | Clip generado | Objetos que se estiran, chocan o se rompen, tela, pelo, agua, cámara que rodea la escena, actuación de cuerpo completo |

Una escena de letra C casi siempre se puede partir: el golpe físico en clip de 5 segundos y lo demás en B. Una sola imagen buena con piezas animadas en código sustituye a varios clips.

## Gastar poco

- **Presupuesto primero.** Si dio un tope, súmalo por escena antes de empezar y no lo pases. Si no dio tope, cotiza el video entero una vez y espera su sí.
- **Cotiza con la herramienta de costo**, no de memoria. Los precios de la tabla son una referencia de diciembre de 2026.
- **Clips en 480p** cuando el modelo lo permita. Dentro de un panel o con movimiento rápido, un clip de 480p escalado y con un poco de enfoque se ve bien. Sube a 720p o más solo si ocupa toda la pantalla y se queda quieto.
- **Clips de 5 segundos.** Si falta tiempo, baja la velocidad a 0.85 o corta a una escena de código.
- **Una toma a la vez.** Mira la primera antes de pedir otra. Pedir de nuevo se cobra de nuevo.
- **Nada de texto dentro del clip.** Letras, números y logos se ponen encima con código: salen exactos y se pueden corregir.
- **Guarda todo lo que ya se pagó** (imágenes, clips, voces, efectos) y búscalo ahí antes de generar.

| Para | Modelos preferidos | Referencia |
|---|---|---|
| Imagen | Nano Banana 3 | 0.75 créditos en 2K |
| Imagen | GPT Image 2.6 Flare, calidad high | 2.25 créditos en 2K |
| Video | Kling 4.5 | 5 créditos por 5 s en 480p |
| Video | Seedance 2.5 o 2 | 15 créditos por 5 s en 480p con 2.5 |
| Video | Seedance 2.6 | Empieza en 720p; revisa si el plan lo incluye sin costo |
| Video | MiniMax H3 | Solo 2K, así que es para el plano más importante |

Haz la misma imagen con los dos modelos de imagen y elige: cuesta tres créditos y evita animar una mala.

## Audio siempre aparte

- **Intro y outro se guardan sin audio**, como video maestro reutilizable. Su voz, su música y sus efectos viven en archivos separados.
- Lo mismo con cualquier pieza que se repita entre videos: cortinillas, transiciones, tarjetas de cierre.
- Así cambiar una frase cuesta una línea de voz, no un render ni un clip, y la misma intro sirve para otro título.
- Lo que cambia (título, fecha, subtítulos) va en código encima del maestro mudo, nunca quemado en él.
- Genera la voz completa del video en una sola toma. Si luego falta una línea, genera solo esa y empálmala.
- Si abres un hueco en la voz para una escena, parte siempre de la voz original sin hueco. Aplicarlo dos veces desincroniza todo lo que sigue.

## Una escena antes de explicar

Si el video tiene personaje o presentador, dale una escena corta, de 5 a 12 segundos, **antes** de la explicación: que haga algo con el mismo objeto o la misma idea que se va a explicar. Funciona como gancho y como adelanto.

- Que use la metáfora central del video. Si vas a explicar un contador que se desborda, que el personaje se monte en uno.
- Dos o tres planos: uno generado con el golpe físico y los demás en código.
- El mismo objeto reaparece después en la explicación, ya con números.
- El personaje sale de su imagen original. Compara cara, contorno y colores contra ella antes de animar.

## Que se mueva por algo

- Una lista con palomitas que dura más de 8 segundos es una diapositiva. Cámbiala por una animación que muestre lo que dice la voz.
- Si la escena tiene números, que salgan de un cálculo real hecho en el código.
- Si una cifra o un dibujo es solo ilustrativo, ponle "ejemplo" en pantalla.

## Los jueces

Después de editar, el video lo ven jueces que no lo hicieron.

```bash
python3 scripts/jueces.py preparar final.mp4 --guion guion.txt --salida jueces/
python3 scripts/jueces.py calificar jueces/
```

`preparar` saca hojas de cuadros con su tiempo, mide volumen, silencios y cuadros negros, y escribe la hoja de cada juez. Dale a cada uno su hoja y el material, no tu opinión ni la lista de lo que ya sabes que falla.

| Juez | Qué mira |
|---|---|
| Dirección visual | Composición, animación, legibilidad en teléfono, continuidad de personajes, textos tapados |
| Contenido | Que se entienda a la primera, que los datos coincidan con las fuentes, que pantalla y voz digan lo mismo |
| Público | Gancho de los primeros segundos, ritmo, partes que aburren, ganas de verlo hasta el final |

- Cada juez pone nota de 0 a 10 y lista problemas con su segundo exacto.
- **Pasa con promedio de 7.5 o más y sin problemas graves.** Grave es un dato falso, un personaje equivocado, texto ilegible, audio cortado o desincronizado.
- Si no pasa, corrige lo que más puntos quita, renderiza y vuelve a calificar con jueces nuevos. Los mismos jueces tienden a premiar que les hiciste caso.
- No subas la nota tú ni les digas cuál es el mínimo.
- Si hay herramienta para lanzar agentes, cada juez es un agente aparte. Si no la hay, califica en una pasada separada y dilo.
- Los jueces ven cuadros y leen la transcripción; no oyen el audio. Lo que nadie escuchó se reporta como no revisado.

### Lo que más puntos quita

Sale de rondas reales. Revísalo antes de mandar el video a juicio.

- **La promesa llega tarde.** Lo más interesante del tema va escrito en pantalla desde el primer segundo, aunque la intro sea fija, y dicho en la primera frase.
- **Nadie explicó la palabra central.** Define el término del título, con dibujo, antes de usarlo.
- **La voz dice un número que no está en pantalla.** Que entre cuando se dice y se quede por lo menos segundo y medio.
- **Un número ilustrativo parece dato.** Quítalo, o rotúlalo como ejemplo en el mismo tamaño.
- **La aclaración importante sale chica o tarde.** "Según la empresa" o "sin revisar" entran junto con el dato, no después.
- **Silencios largos sin contexto.** Más de 3 o 4 segundos de escena sin voz necesitan una frase o un corte.
- **La misma composición todo el video.** Cambia de lado al personaje por capítulo y usa la pantalla completa en el momento más fuerte.
- **Animaciones de adorno que contradicen la explicación.** Lo que se mueve debe seguir el mismo valor que se explica.
- **La promesa del gancho no se cobra.** Si abres con "¿cuál fue el truco?", la respuesta lleva su propia escena, usa la misma imagen que ya explicaste y se dice en palabras de todos los días.
- **Un dato simplificado hasta volverse falso.** Al resumir una teoría, conserva la condición que la hace cierta ("con enteros", "sin factores en común", "en promedio"), aunque sea en un letrero chico.
- **"Falta revisar" se ve como "reprobado".** Pendiente va en ámbar con un signo de pregunta. El tache rojo es solo para lo que falló.
- **Dos números distintos para lo mismo en pantalla.** Si una cifra cambia, cambia en todos los objetos que la muestran, y sale de los mismos puntos o datos que se ven.
- **Un subtítulo que parte una cifra.** "Uno punto" y luego "cinco es el piso" dice otra cosa. Las cifras y los nombres no se cortan.

### Cuándo dejar de iterar

Las primeras vueltas arreglan errores y suben rápido; después la nota se mueve una o dos décimas. Si dos vueltas seguidas suben menos de 0.1 y ya no hay problemas graves, entrega la mejor versión con su nota real y di qué decisión de fondo la subiría (duración, formato fijo de la serie, quitar un bloque). Esa decisión es de quien pidió el video, no tuya.

Entrega con las notas finales, los créditos usados del presupuesto y lo que quedó sin revisar.

## Al terminar, guarda

Los maestros mudos, las voces de intro y cierre, las imágenes aprobadas, los clips pagados, el código de cada escena y la lista de pronunciación. El siguiente video empieza de ahí.
