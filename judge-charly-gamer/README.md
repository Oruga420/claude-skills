# Judge Charly Gamer v1.0.0

Un solo skill para elegir motor y herramientas por tipo de juego, planear una primera versión jugable y pasarla por **Judge Charly Gamer** antes de construir. El juez devuelve **GO**, **REVISE** o **STOP**. El catálogo cita 20 repositorios públicos; no distribuye sus motores, plugins ni assets.

## Instalar y probar

Copia la carpeta completa `judge-charly-gamer` a `~/.claude/skills/` para Claude Code o a `.agents/skills/` dentro de tu proyecto para Codex. En Claude Code usa `/judge-charly-gamer`; en Codex usa `$judge-charly-gamer`.

> Elige motor para un juego web 2D para celular, propón un vertical slice y pásalo por Judge Charly Gamer. No construyas todavía.

Los scripts usan Python 3 y no requieren paquetes externos. Desde la raíz del repo: `python3 -m unittest discover -s judge-charly-gamer/scripts`. Las pruebas cubren selección de herramientas y bloqueo de planes no aprobados, no ejecución de motores o servicios externos.
