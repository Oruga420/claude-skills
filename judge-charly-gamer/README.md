# Judge Charly Gamer v1.2.0

Un solo skill para elegir motor y herramientas por tipo de juego, planear una primera versión jugable y pasarla por **Judge Charly Gamer** antes de construir. El juez devuelve **GO**, **REVISE** o **STOP**. El catálogo cita 21 repositorios públicos; no distribuye sus motores, plugins ni assets.

**Nuevo en 1.2.0:** [16 mecánicas que hacen divertido un juego](references/fun-mechanics.md), de la serie de @Aiazujeta (selección: tarjetas 1 a 16). Al diseñar, ayudan a elegir la mecánica del loop; al juzgar, el juez busca el error común de cada una.

**Desde 1.1.0:** [T3 Game Art Lab](references/t3-game-art-lab.md), QA opcional de Spine 4.2 y secuencias PNG con detección numérica y revisión de cambios acotada. No genera arte ni controla editores. Se activa con las features `spine-animation`, `spine-rig`, `2d-art-qa` o `vfx-png`; el router nunca instala ni ejecuta herramientas externas automáticamente.

## Instalar y probar

Copia la carpeta completa `judge-charly-gamer` a `~/.claude/skills/` para Claude Code o a `.agents/skills/` dentro de tu proyecto para Codex. En Claude Code usa `/judge-charly-gamer`; en Codex usa `$judge-charly-gamer`.

> Elige motor para un juego web 2D para celular, propón un vertical slice y pásalo por Judge Charly Gamer. No construyas todavía.

Los scripts usan Python 3 y no requieren paquetes externos. Desde la raíz del repo: `python3 -m unittest discover -s judge-charly-gamer/scripts`. Las pruebas cubren selección de herramientas y bloqueo de planes no aprobados, no ejecución de motores o servicios externos.
