---
title: "Cinco IAs, cinco diccionarios"
resumen: "Comparamos los comandos de Claude Code, Antigravity, Codex, Grok Build y Copilot. Hacen cosas parecidas con nombres distintos, y a veces al revés."
otro: /en/news/five-ais-five-dictionaries/
tipo: Comparativa
---

Casi todos los asistentes de programación saben planificar, revisar código o trabajar hasta terminar una tarea. Pero cada uno lo llama a su manera, y a veces el mismo nombre hace cosas distintas.

| Para… | Claude Code | Antigravity | Codex | Grok Build | Copilot |
|---|---|---|---|---|---|
| Planificar | `/plan` | `/plan` | `/plan` | `/plan` | `/plan` |
| Trabajar hasta terminar | `/goal` | `/goal` | `/goal` | `/goal` | `/autopilot` |
| Probar | `/verify` | `/browser` | — | modo Debug | `/tests` |
| Revisar | `/code-review` | `/diff` | `/review` | `/agent-review` | `/review` |
| Entregar | `/ship` | — | — | `/split-to-prs` | `/pr` |
| Recordar | `/memory` | `/learn` | `/memories` | `/remember` | `/chronicle` |

Es el equivalente más cercano en cada caso. Grok Build es el antiguo Cursor.

**Un falso amigo:** en Copilot, `/autopilot` trabaja en una tarea hasta acabarla. En Grok Build, vigila una *pull request*.

## Lo mejor de cada uno

- **Codex** trata un objetivo como no demostrado hasta que cada requisito tiene su prueba.
- **Antigravity** avisa de algo que los tests no ven: que alguien haya debilitado los propios tests.
- **Claude Code** arranca la aplicación y mira el resultado, sin conformarse con los tests.
- **Grok Build**, al depurar, plantea varias hipótesis y las comprueba con datos antes de tocar nada.
- **Copilot** pide una segunda opinión sobre el plan, por defecto a otro modelo.

## Lo que falta en todos

En lo que hemos estudiado, ninguno mantiene requisitos numerados, los sigue hasta su test y recuerda los caminos ya descartados. Es la parte que cubre dbv-specs-ops, y sus fases se piden igual en todos: «fase plan», «fase test»…

## Qué hemos mirado

Documentación oficial de los cinco y, en Codex, también su código abierto, en diciembre de 2026. No hemos ejecutado los comandos para comparar resultados. Que un asistente use una técnica no demuestra que funcione mejor: por eso medimos las que incorporamos.
