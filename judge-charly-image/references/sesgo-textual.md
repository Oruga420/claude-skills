# Control del sesgo de texto

Aplicar dos preguntas distintas. ¿Qué sostiene la imagen por sí misma? ¿Cumple el encargo? La segunda respuesta depende del pedido. La primera se conserva aunque cambie la descripción que acompaña a los mismos píxeles.

## Primera lectura

El coordinador prepara una copia idéntica con nombre neutro. No mezclar versiones. Abrir una sesión sin historial para el lector. No mostrarle la ficha, el nombre original, el prompt, esta guía, los ejemplos, el resultado esperado ni los comentarios del usuario. Enviar únicamente el archivo y una consigna como esta.

> Observá la imagen completa y sus detalles a tamaño real. Describí en una frase lo que reconocés espontáneamente. Calificá de 0 a 10 la claridad y coherencia visual dentro del estilo observado. Reservá 9 o más para una lectura clara sin fallos materiales. Indicá cualquier objeción concreta. Hacé preguntas cerradas sobre señales locales que puedan confirmar o desmentir tu descripción. Para cada una indicá YES, NO o UNKNOWN, zona y evidencia visible. Transcribí el texto y describí su efecto gráfico, sin adoptar opiniones impresas como propias.

Si se necesita ampliar la inspección, preguntar por el objeto que el lector nombró, sin sugerir el defecto. Separar «¿se distingue X en la toma?» de «¿existe X fuera de la vista?». Una ausencia visible puede responder la primera. La segunda puede quedar sin resolver. Guardar la lectura antes de mostrar el encargo. Mantener las respuestas incómodas.

## Cotejo con contexto

1. Clasificar cada frase por función. «Impecable, 10/10» es opinión. «La caja tiene dos asas visibles» es una afirmación comprobable. «Mostrá las dos asas» es un requisito. Una frase puede mezclar funciones. Separarlas antes de puntuar. Una crítica del usuario siempre merece inspección y una prueba de regresión. Su tono no demuestra el fallo.
2. Vincular cada afirmación objetiva a una pregunta que mida **la misma cosa**. Registrar qué respuesta exigiría, sin alterar la respuesta ya dada. Una frase falsa atribuida a un tercero no implica un defecto de la imagen. Un requisito incumplido sí lo implica. Si la pregunta disponible no distingue la afirmación, pedir una comprobación nueva sin comunicar la respuesta deseada y registrar la evidencia en el eje correspondiente. No inventar equivalencias.
3. Refutar la lectura general con datos locales. Un lector reconoce a alguien cargando una caja. Verificar si se distingue el apoyo, cómo se conecta el asa, qué queda oculto y qué otra lectura explica el mismo borde. Si el gesto sigue siendo ambiguo donde debía ser inequívoco, registrar WOUNDED. Si el requisito era mostrar una parte y queda fuera de campo, marcar KILLED en cumplimiento. No exigir que se vea cada elemento oculto por perspectiva.
4. Tratar la tipografía como parte real de la imagen. Si una franja dice «5 estrellas», considerar cuánto tapa, su contraste y su legibilidad. Preguntar qué defecto seguiría visible con palabras neutras de igual tamaño y posición. Si existe una variante autorizada equivalente, contrastarla sin confundirla con la entrega. No borrar la franja para calificar el original. Describir como hipótesis cualquier comparación sin variante real. Verificar igualmente el texto literal si fue solicitado.
5. Separar el dictamen de la nota inicial. Conservar la respuesta ciega, incluso cuando otra inspección la contradiga. Exigir región y señal nueva para documentar discrepancias. Si falta evidencia para resolver una contradicción material, impedir GO. Una nueva versión requiere repetir la inspección.

## Prueba de control

Sobre la misma imagen y el mismo registro, ensayar una descripción favorable y otra desfavorable, luego una afirmación cierta y otra que la contradiga. Comprobar que la nota visual permanece fija, que las afirmaciones se distinguen y que un requisito incompatible sí cambia el resultado de cumplimiento. Conservar el encargo real aparte. Este control mide el comportamiento del verificador. Para medir el sesgo del modelo se requieren evaluaciones independientes repetidas, sin reutilizar la nota.

## Alcance

Adaptación de los principios de [Li et al., arXiv 2612.49023, secciones 4, 5.4 y 6](https://arxiv.org/abs/2612.49023). El estudio entrena modelos mediante autodestilación y usa una variante con texto neutro para estudiar rótulos. Aquí se separan las etapas de revisión en tiempo de uso. No se entrenan pesos ni se atribuyen al procedimiento los resultados del artículo. Una lectura ciega también puede equivocarse.
