# Dirección: cómo se siente un anime

Léelo antes de escribir las tomas. Junta el método de Claude Animation Base (lecturas, anticipación, revisión por hojas) con los recursos propios del anime.

## Contenido
1. De la idea a la escaleta
2. El tiempo de cada toma
3. Animación limitada
4. Planos y cortes
5. Golpes, silencio y clima
6. Fotografía
7. Actuación
8. Fallas que delatan

## 1. De la idea a la escaleta

Antes de pensar en tomas, una frase: *alguien quiere algo, pero algo se lo impide, y entonces...* Si no sale, el episodio todavía no existe.

| Formato | Tomas | Forma que funciona |
|---|---|---|
| Teaser, 10 a 15 s | 3 a 5 | situación, giro, respuesta |
| Corto vertical, 30 a 60 s | 10 a 18 | gancho en los primeros 2 s, problema, intento, vuelta, remate |
| Opening, 30 u 89 s | 12 a 35 | presenta personajes en la estrofa, promete conflicto en el coro |
| Episodio, 2 a 4 min | 35 a 70 | frío de 15 s, opening, dos actos, cierre con anzuelo |

El final rima con el principio: el mismo lugar, pose u objeto, cambiado.

Si el usuario tiene story bible, la escaleta sale de ahí. Los diálogos se escriben para decirse: se leen en voz alta, y si una línea no cabe en una respiración, se parte.

## 2. El tiempo de cada toma

Tú sabes lo que pasa porque lo escribiste. El público lo ve una vez. Por eso cada toma lista sus **lecturas**: qué hay que entender, en orden.

- Una lectura a la vez. Causa, pausa, reacción. Encimadas, solo se ve una.
- Acción rápida, significado lento. El golpe dura 3 cuadros; entender el golpe dura un segundo.
- Se guía el ojo antes de lo importante: alguien lo mira, se mueve primero o se ilumina.
- Lo chico, lejano o rápido tarda más en leerse.
- Los diálogos en español van a unos 15 caracteres por segundo, más 0.3 s de aire al final.

Promedios: diálogo de 2.5 a 4 s, acción de 0.8 a 2 s, paisaje de 3 a 5 s. Una toma de 6 s se tiene que ganar su tiempo.

## 3. Animación limitada

No es falta de presupuesto, es el lenguaje.

- **A doses** (`cadencia: 2`, 12 dibujos por segundo): lo normal.
- **A treses** (`cadencia: 3`): conversación, calma, planos estáticos.
- **A unos** (`cadencia: 1`): paneos de cámara, agua, lluvia y el instante más fuerte de una pelea. Si todo va a unos, nada destaca.
- **Se mueve una parte.** Al hablar se mueven boca, párpados y puntas del pelo; el cuerpo descansa.
- **Bocas en tres dibujos**, sin fonética exacta. Es lo que hace `bocas.py`.
- **Pose sostenida con vida:** la pose no cambia, pero hay viento en el pelo, un parpadeo o la cámara avanza 2%. Una imagen congelada de verdad se lee como error.
- **Borrones de movimiento dibujados:** en un giro muy rápido, un cuadro deformado en lugar de cinco intermedios.

## 4. Planos y cortes

- Cambia el tamaño del plano entre tomas seguidas. De medio a medio parece salto.
- Las escenas abren con un general o con un detalle que intriga, no con un medio.
- **Planos almohada:** 2 s de un objeto o paisaje quieto (cables de luz, un vaso, el mar) entre dos escenas. Dan respiro y casi no cuestan.
- La mirada y la dirección se respetan: quien camina a la derecha sigue a la derecha después del corte.
- Corta en la acción: empieza el gesto en una toma y termínalo en la siguiente.
- El corte sonoro va antes o después del visual. `puente: true` deja que una línea lo cruce.
- Transiciones: corte seco casi siempre. `iris` para comedia o para abrir y cerrar. `barrido` para cambiar de energía. `blanco` para golpe o recuerdo. `fundido` para el paso del tiempo. Más de una transición vistosa cada 20 s cansa.

## 5. Golpes, silencio y clima

La receta de un golpe con peso, a 24 fps:

1. **Anticipación**, 6 a 10 cuadros: el cuerpo va hacia el lado contrario.
2. **Vacío**, 2 a 4 cuadros: la pose congelada y el sonido desaparece.
3. **`impacto`**, 0.25 s, justo en el cuadro del golpe, con el efecto de sonido en ese mismo instante.
4. **`lineas_foco`**, de 0.3 a 0.6 s, mientras la cámara se sacude y se calma.
5. **Consecuencia sostenida**, 1 s o más: polvo, `chispas`, una cara que entiende.

Lo mismo sirve para una confesión: cambia el golpe por una palabra y las líneas por silencio.

Clima con sentido: la lluvia para cuando algo se resuelve, los pétalos marcan que algo termina, las `motas` hacen íntimo un lugar. Si el clima no dice nada, quítalo.

## 6. Fotografía

La aplica `conformar.py` con el bloque `foto` del plan.

| Momento | `tinte` | `brillo` | `vineta` |
|---|---|---|---|
| Día, vida diaria | calido | 0.12 | 0.10 |
| Atardecer, recuerdo | atardecer | 0.24 | 0.16 |
| Noche | noche | 0.18 | 0.20 |
| Tensión, hospital, invierno | frio | 0.08 | 0.22 |

Planea un arco de color para todo el episodio (de frío a cálido, por ejemplo) y cambia el tinte cuando cambia el ánimo. Si una toma llega muy distinta de las otras, arréglala en su motor; el tinte une, no rescata.

Si el motor ya trae grano o papel, como Claude Animation Base, baja `grano` a 0 o 4.

## 7. Actuación

- Primero se mueven los ojos, luego la cabeza, luego el cuerpo.
- Una emoción nunca salta a otra: parpadeo o apretón de ojos, cara nueva, asentamiento.
- La expresión se entiende con las cejas. Si solo puedes mover una cosa, mueve las cejas.
- Los dos ojos parpadean juntos, pero dos personajes nunca al mismo tiempo.
- Exagera lo que parezca suficiente: en un corto, lo sutil no se ve.

## 8. Fallas que delatan

Revisa esto contra las hojas de contacto:

- alguien parado sonriendo mientras no pasa nada
- todo a la misma velocidad, sin pausas
- la protagonista con otra cara, otro peinado u otro largo de falda en cada toma
- cámara que flota siempre, sin motivo
- texto o letreros deformes dentro del dibujo (pide "sin texto" y pon los letreros en el montaje)
- manos y objetos que no se tocan
- brillo excesivo que lava los negros
- música que tapa el silencio que hacía falta
