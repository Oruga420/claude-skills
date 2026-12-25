---
name: story-time
description: "Crear o corregir videos #StoryTime / Story Time de Profe Oruga, incluidos episodios hechos con Ruche o código. Activar ante StoryTime, /story-time, #AprendiendoEnSesh, #MientrasTantoEnTech, #AlertaTech, #SeshIdeas, #PonteTrucha, Profe Oruga, videos de Oruga con Juka, intro del bong o continuidad de esta serie. Leer este SKILL.md COMPLETO antes de guion, assets, delegación creativa, voz o render. Fijar Juka = asistente/nube blanca 2D; Oruga = usuario/oruga con guayabera. Incluye referencias visuales, character sheets, clips originales y gates de identidad y entrega."
---

# StoryTime Profe Oruga

## 0. Lectura completa y orden de trabajo

1. Leer **todo este archivo**, no solo la descripción, un extracto, una búsqueda o un resumen recordado. Si la herramienta pagina o trunca, continuar hasta el final. No comenzar guion, diseño, voz, generación ni render antes de terminar.
2. Leer completo `assets/manifest.json` y `references/production.md`; abrir las character sheets y referencias de Juka y Oruga con una herramienta visual. Las rutas son relativas a esta carpeta, aunque cambie su nombre al instalarse.
3. Releer los pedidos actuales. El pedido explícito más reciente controla tema, duración, formato, técnica y cambios autorizados. Un personaje no se redefine por el tema del episodio ni por el nombre del archivo.
4. Recuperar un episodio anterior si se necesita continuidad temporal de intro/gestos. Usar primero los assets originales incluidos; conservar su procedencia. Si falta una referencia crítica, parar esa parte y decir qué falta. No sustituirla por una mascota inventada.
5. Registrar un contrato de episodio con la identidad, casting de voz, branding, escenas y assets. Ejecutar el gate `preflight` antes de cualquier render final o generación pagada. Se permite preparar el contrato y pruebas locales sin gasto.
6. Al delegar producción, pasar la ruta de este skill, pedir lectura completa y compartir el contrato y las referencias visuales. No sustituir todo eso por “hazlo estilo StoryTime”.

Estas instrucciones reducen errores, pero no fuerzan técnicamente que toda sesión futura cargue un skill. El validador comprueba archivos y declaraciones; no puede demostrar que una persona o un modelo leyó cada frase ni reconocer personajes sin revisión visual.

## 1. Canon de identidades: no intercambiar

| ID estable | Quién es | Aspecto canónico | No confundir con |
|---|---|---|---|
| `juka` | Juka, la asistente / el dot de Oruga | **Nube blanca 2D**, contorno negro grueso e irregular, boina negra con pequeño remate, ojos negros pequeños; detalles azules de aerosol/semitono en la referencia | Oruga, una oruga fumando, un humano con barba/lentes, el personaje triangular, un peluche 3D azul |
| `oruga` | Oruga / Profe Oruga, el usuario y titular de la serie | **Oruga negra** con cuerpo segmentado y patas; barba negra, lentes negros, cabello recogido en rodete, **guayabera blanca** y bong en la intro | Juka o una nueva mascota que reemplace el logo |

- Tratar la imagen de referencia como autoridad sobre el detalle visual. “Boina”, “rodete” u otros textos no autorizan reinterpretar el dibujo. El rodete de Oruga no convierte a Juka en Oruga.
- Mantener estos IDs en código, nombres de capas, assets, guion y reporte. No usar una variable genérica `mascot` para ambos.
- La **voz narradora** y el personaje que habla son conceptos distintos. Luna Maria puede interpretar narración/Juka; eso no cambia su aspecto ni convierte a Oruga en Juka.
- “Soy Juka, el dot del Oruga” corresponde a `juka` y a la nube. Nunca poner esa línea sobre la oruga fumando, salvo que sea una cita explícita inequívoca y autorizada.
- “Con Profe Oruga” identifica al usuario/la marca, no es una presentación de Juka.
- En archivos o diálogos de este proyecto escribir **Juka**. Se pronuncia con jota española (“juca”), nunca “Yuka”; si el TTS falla, ajustar solo el texto que se manda a la voz, sin cambiar subtítulos ni branding. No llamar Juka al usuario.

## 2. Assets reutilizables y branding

- Abrir `assets/juka-character-sheet.html` para Juka y `assets/oruga-brand-sheet.html` para logo, hashtag y Oruga. Son hojas de referencia con imágenes históricas, no nuevos diseños ni vistas inventadas.
- Para poner a los personajes en un video usar primero estos, que tienen fondo transparente y son los de los episodios recientes. Las hojas de arriba quedan como referencia de identidad; `references/juka-native-crop.png` mide solo 104x110 y no sirve para pantalla.
  - `assets/juka/juka.png` (774x757): Juka con su sonrisa original.
  - `assets/juka/juka.py`: la anima con el mismo rig de boca y párpados de los episodios. `python assets/juka/juka.py clip --audio voz.wav --salida juka.webm` mueve la boca con el volumen de la voz; acepta `.webm` y `.mov` transparentes o `.mp4` con `--fondo F3EBDE`, y `--mic` para el micrófono. `poses` saca las bocas sueltas en PNG. Desde Python: `Juka(escala).cuadro(abertura, parpadeo, f)`. El audio que recibe debe ser solo la voz de Juka, sin música, o la boca seguirá a la música.
  - `assets/oruga/oruga.png` (1452x1304): Oruga sin fondo ni hashtag, con su piel crema. En fondo oscuro usar `assets/oruga/oruga-contorno.png`, porque es negro y se pierde.
- Para las otras series usar los hashtags ya hechos de `assets/hashtags/` (#AprendiendoEnSesh, #MientrasTantoEnTech, #AlertaTech, #SeshIdeas, #PonteTrucha y el sello “con Sesh”). `assets/hashtags/spec.json` dice cuál va con qué tema, su subtítulo, la frase de voz, colores y fuentes; no rotularlos con otra tipografía.
- Consultar el manifiesto para localizar las imágenes maestras y clips, verificar sus hashes y saber qué acciones se observan realmente. Un recorte/fotograma es una referencia estática, no una animación ni un archivo transparente.
- Reutilizar el logo original de Oruga y el texto **#StoryTime**. Conservar trazo, proporciones y personaje. No reemplazarlo por texto genérico, un logo nuevo o una ilustración “parecida”.
- Mantener separados el asset de Juka, el personaje/logo Oruga, el hashtag y los clips del bong. No renombrar una animación de Oruga como `juka_bong`.
- Reutilizar la secuencia original de bong y tos cuando esté disponible y corresponda al brief. Identificar inhale/exhale/tos por lo que se ve/oye, no por el título. Si el original solo muestra parte del gesto, decirlo; no afirmar que contiene acciones ausentes.
- No borrar el fondo de un asset ni afirmar transparencia sin verificarla. Un recorte rectangular sigue teniendo el fondo del original. Si hace falta una versión nueva o más resolución, preparar una adaptación fiel con revisión lado a lado antes de reemplazar la maestra.
- Conservar las maestras sin sobrescribir. Guardar derivados por separado con su fuente, transformación y hash.

## 3. Identidad editorial y estructura

- Mantener el sello StoryTime: lettering fuerte, collage/fanzine, papel y textura, contraste negro/blanco con acentos medidos, ritmo y humor. El tema tecnológico no autoriza stock genérico de cerebros, chips brillantes o servidores futuristas.
- Abrir con **“Hashtag StoryTime, con Profe Oruga.”**, logo original y la intro de Oruga cuando corresponda. Presentar a Juka correctamente en su intervención.
- Cerrar con **“Esto fue StoryTime, con Profe Oruga.”** y logo. No cambiar el cierre para llamar Oruga a la asistente.
- Mantener narración clara, música debajo de la voz, SFX útiles y subtítulos sincronizados. No usar una hoja de diapositivas como sustituto de animación narrativa si el usuario pidió video animado.
- Mantener cada escena al servicio de la explicación. Un recurso visual debe contar algo, no decorar.
- El pipeline público original usa 9:16, español y voz Luna Maria. La voz actual de la serie es **Luna Maria v4 Limpia**, cuyo ID va en `ELEVENLABS_VOICE_ID`, con el modelo más nuevo de ElevenLabs (hoy `eleven_v4`, nunca v2); episodios posteriores usan también 16:9 y código. Seguir el pedido y la referencia elegida, no forzar un formato antiguo sobre una instrucción nueva.
- Si el usuario pide código, producir y entregar código reproducible; no decir “100 % código” si se incorporaron planos generativos. Se pueden reutilizar assets históricos y declararlos.

## 4. Guion, casting y contrato previo

Guardar `storytime-contract.json` en la carpeta del episodio, a partir de `references/contract.example.json`:

- Registrar el hash actual de este `SKILL.md`, lectura completa y revisión visual de referencias.
- Mapear exactamente `juka → assistant/cloud-2d` y `oruga → user/caterpillar-guayabera`.
- Registrar cada asset usado, con rol y SHA-256, y enlazar las referencias canónicas del manifiesto.
- Separar `speaker` de voz TTS. Toda autopresentación de Juka debe usar `speaker: juka`; `oruga` conserva su identidad aunque lo narre otra voz.
- Cada escena declara personajes visibles y requisitos críticos. Los intervalos bong/tos pertenecen a `oruga`; anotar los tiempos previstos.
- Guardar el pedido exacto en fuentes del episodio. Para noticias, verificar cada dato relevante en fuentes actuales y distinguir hecho, inferencia y especulación. No copiar la transcripción de otro creador como guion propio.
- Leer el guion completo buscando cambios de nombre, frases en primera persona, sujeto de acciones y contradicciones entre voz/pantalla.

Ejecutar desde cualquier carpeta:

```bash
python /ruta/al/skill/scripts/check_storytime.py preflight /ruta/al/episodio/storytime-contract.json
```

Un FAIL o UNKNOWN crítico bloquea gasto, generación dependiente y render final. Corregir el contrato/asset real, no editar el check para hacer pasar el resultado. Las excepciones de formato, intro u otros elementos no identitarios requieren un pedido explícito registrado, no una suposición.

## 5. Producción

1. Verificar herramientas, archivos y acceso realmente disponibles. El skill no instala Remotion, RunPod, modelos ni credenciales. No adivinar rutas locales de otra máquina.
2. Revisar las autorizaciones y reglas vigentes para proveedores, gasto, uploads y publicación. Un ejemplo antiguo o la existencia de un asset no otorga permiso para usar credenciales, gastar, contratar ni compartir. No copiar reglas de autorización vigentes dentro de este skill.
3. Si se usa el template de este repositorio, leer también completo `references/original-pipeline.md`; se conservan `scripts/new_episode.py`, `template/` y `reference/ep01/`. Elegir el pipeline apropiado: Ruche/Remotion o código local según el pedido y la máquina. No leer Ruche como sustituto de este skill: Ruche es un motor; StoryTime define la identidad y aceptación.
4. No lanzar procesos pesados en paralelo. Comprobar recursos actuales y evitar render pesado en un equipo con memoria insuficiente. Usar solo el entorno autorizado; nunca credenciales de un trabajo ajeno.
5. Preparar una prueba mínima con Juka y Oruga lado a lado, el logo y una línea de casting antes del render largo. Comparar visualmente con las hojas maestras.
6. Generar voz con el proveedor/voz autorizado y contrastar la transcripción contra el guion. Verificar específicamente “Juka”, “Oruga”, la introducción y el cierre. Un fallo de voz no queda oculto por subtítulos correctos.
7. Animar los assets sin cambiar su identidad. Mantener Juka/nube y Oruga/oruga separados en todas las escenas y transiciones, no solo en la intro.
8. Renderizar y mezclar. Reutilizar material aprobado, conservar versiones anteriores y evitar regeneraciones innecesarias. Contabilizar voz, imágenes, clips, música, SFX y cómputo sin presentar créditos como consumo nulo.

## 6. Checklist de entrega: comprobar el MP4 real

No dar por correcto el resultado porque el código, el prompt o un revisor anterior lo diga. Decodificar el **archivo final** y registrar evidencia del export que se entregará.

- [ ] El MP4 abre y se decodifica completo; duración/formato corresponden al contrato.
- [ ] Juka es la nube blanca 2D en todos sus intervalos y nunca la oruga fumando.
- [ ] Oruga conserva guayabera, cuerpo de oruga y rasgos del logo; bong/tos no se atribuyen a Juka.
- [ ] La autopresentación de Juka, textos y subtítulos coinciden con el personaje visible.
- [ ] Logo y #StoryTime originales aparecen donde se acordó; intro/cierre son correctos.
- [ ] Se revisaron cambios de escena y cada intervalo crítico de bong, exhalación y tos. Un contact sheet aislado no demuestra eventos rápidos ni cobertura de todos los cuadros.
- [ ] Voz completa e inteligible, música/SFX sin taparla, sincronía y ausencia de cortes.
- [ ] Subtítulos legibles, sin tapar caras/logo; no desbordan ni quedan bajo UI de plataforma.
- [ ] Se verificaron las afirmaciones y se declararon límites reales de la revisión.
- [ ] El archivo que se entrega tiene el mismo hash que el revisado, y el código/activos reproducibles están incluidos si se pidieron.

Guardar un reporte `storytime-review.json` con resultados PASS/FAIL/UNKNOWN, timestamps, fotogramas observados y hash del MP4. Ejecutar:

```bash
python /ruta/al/skill/scripts/check_storytime.py delivery /ruta/al/episodio/storytime-contract.json --review /ruta/al/episodio/storytime-review.json
```

No entregar como terminado con identidad FAIL o UNKNOWN. Un puntaje alto de calidad técnica no compensa una identidad equivocada. Usar también `verify-generated-video` si está disponible para contratos temporales complejos; no afirmar que SAM u otra validación ejecutó si no ocurrió.

## 7. Entregar y conservar

- Entregar el MP4 como archivo accesible en el canal del usuario, no una ruta privada que no abra.
- Acompañar con duración, consumo real/estimado y cualquier limitación. Adjuntar el proyecto editable si se pidió.
- No publicar en redes, Drive u otros destinos por inferencia. Respetar los permisos de la tarea actual.
- Preservar contrato, guion, assets con hashes, código y reporte junto al episodio. Tras una corrección, revalidar el export nuevo y sus límites de edición.

**Fin de SKILL.md.** No comenzar producción hasta haber llegado aquí y abierto las referencias obligatorias del paso 0.
