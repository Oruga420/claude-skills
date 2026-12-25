# Fuentes y continuidad de producción

Leer completo junto con SKILL.md. Esta adaptación instala el contrato de identidad y los assets de la serie; no instala ni ejecuta el entorno de render antiguo.

## Fuentes comprobadas

- Pipeline original: https://github.com/Oruga420/claude-code-skills/blob/master/story-time/SKILL.md, leído completo el 2026-11-09. Estado de referencia del repositorio: 38d09dd11ed5aab64e4a7a38cc471ea8b082e8dc.
- Ruche: https://github.com/Oruga420/claude-code-skills/blob/master/ruche/SKILL.md, leído completo el 2026-11-09. Es motor de videos de recap, no define el casting de esta serie.
- El pipeline original tiene script de scaffold, plantillas de narración/copy/planos/audio, Remotion, STT, mezcla FFmpeg y checks de video. Sus rutas Windows, recursos, precios y referencias de credenciales son históricos: comprobar entorno y autorización actual, no copiarlos ni asumirlos válidos.
- Referencia audiovisual inspeccionada: `StoryTime-Mythos-31-Escenas-V2.mp4`, 133.321333 s, SHA-256 `a3d2ba14bf19bcf73479440f93022edc9da755edb5910c21e77847ada882c32a`. En 2 s se observa la oruga con guayabera/bong/logo; en 18 s se ve la nube y la frase “SOY JUKA EL DOT DEL ORUGA”. Los assets adjuntos mantienen procedencia y tiempos en su manifiesto.

## Recuperar un pipeline de código si se necesita

1. Leer el pedido y este skill completo primero. Elegir lenguaje/motor según el pedido y los recursos actuales.
2. Si hace falta el template original, leer completo `references/original-pipeline.md`. El código original en `scripts/new_episode.py`, `template/` y `reference/ep01/` se conserva en este repositorio; sus instrucciones históricas se aplican después de los gates de identidad y de los pedidos actuales. No ejecutar remotamente código desconocido ni copiar credenciales antiguas. Revisar scripts/dependencias antes de instalar o ejecutar.
3. Para Ruche, leer su SKILL.md completo, verificar las capacidades actuales y adaptar escena, casting, assets e intro/cierre al contrato de StoryTime. No heredar silenciosamente los defaults antiguos de presupuesto/proveedor.
4. No alterar la identidad para encajar en las limitaciones de un template. Si solo admite una imagen genérica, extender el renderer o elegir otro motor autorizado.
5. Invocar `check_storytime.py preflight` antes de producción dependiente y `delivery` sobre el export final. El validador no se conecta a servicios ni incurre en gasto.

## Cómo documentar la revisión

Registrar por escena quién aparece, qué referencia se usó, instante observado y resultado. Para secuencias de movimiento, inspeccionar el intervalo continuo o cuadros con suficiente frecuencia, no solo una imagen. Si falta escucha completa o revisión visual suficiente, declararlo UNKNOWN donde afecte un requisito crítico.

Mantener la evidencia nueva separada de la histórica. Un episodio anterior correcto no demuestra que el próximo también lo sea. Un test sintético del validador solo prueba que rechaza el caso construido, no que reconoce automáticamente los personajes.
