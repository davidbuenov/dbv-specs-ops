---
description: Fase Simplify del ciclo SDD (dbv-specs-ops) — revisión por pases + refactor
---
Ejecuta ahora la fase **Simplify** (`/code-simplify`) del ciclo Spec→Plan→Build→Test→Simplify→Ship
definido en `dbv-specs-ops/docs/MASTER_PROMPT.md` (`<workflow>`, paso 5). Sigue los tres pases con
severidad de `dbv-specs-ops/docs/REVIEW.md` (Bugs / Seguridad / Cumplimiento), resuelve todo hallazgo
Crítico, registra lo Importante en el `CHANGELOG.md` de la raíz, y después refactoriza para reducir
complejidad sin añadir funcionalidad nueva ("clarity over cleverness"). Si hay Python 3.8+, ejecuta
también `python dbv-specs-ops/scripts/dbv-lint.py --changed`.

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write-commands -->
## 🕸️ Grafo de fases — nodo activo: Simplify

Fase 5: revisión en tres pases (docs/REVIEW.md), dbv-lint.py y refactor de claridad.

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Test (PROVIDES_INPUT_FOR) — *si:* Todos los tests y Evals pasan, y ningún requisito con ID de la tarea se queda sin test.
  - *Cómo:* Haz los tres pases de docs/REVIEW.md (Bugs, Seguridad con identificador OWASP/CWE según docs/SECURITY.md y los escáneres que declare el proyecto, Cumplimiento con <coding_standards>) y, si hay Python, ejecuta dbv-lint.py --changed. Después refactoriza para dar claridad sin cambiar el comportamiento.
  - *Evita:* No añadas funcionalidad nueva. Si un refactor rompe tests y lo reviertes, regístralo en la Rejection Memory.
- desde Ship (TRIGGERS) — *si:* El gate de /ship encuentra un hallazgo Crítico sin resolver o la documentación contradice el código.
  - *Cómo:* Vuelve a la revisión por pases solo para resolver lo que bloquea la entrega.
  - *Evita:* No publiques una versión con un Crítico abierto.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Simplify → Build (TRIGGERS) — *si:* La revisión deja un hallazgo Crítico que exige cambiar el comportamiento del código, o un refactor rompe los tests.
  - *Cómo:* Vuelve a Build solo para ese hallazgo y repasa Test antes de regresar a Simplify.
  - *Evita:* No mezcles la corrección con funcionalidad nueva. No ocultes el hallazgo rebajando su severidad.
- Simplify → Ship (CONVERGES_TO) — *si:* Cero hallazgos Crítico (incluidos los WCAG 2.2 A/AA si hay interfaz), dbv-lint.py sin errores (si aplica) y tests en verde tras el refactor.
  - *Cómo:* Imprime <memory_update_proposal>. Actualiza README.md de la raíz (ningún cambio de comportamiento sin su documentación; ejecuta python dbv-specs-ops/scripts/doc-audit.py --changed y corrige los enlaces rotos), sincroniza DESIGN.md derivado si existe, completa walkthrough.md, pregunta el tipo de versión, publica el CHANGELOG.md de la raíz y propone commit + tag. Si el CI crea el Release como borrador, deja anotado en task.md que falta publicarlo.
  - *Evita:* No ejecutes git push (solo sugiérelo). No cierres sin <memory_update_proposal>. No escribas en el CHANGELOG.md ni en el README.md de dbv-specs-ops/: son del framework. No generes start/stop en apps de escritorio, librerías o CLIs.

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Build → Test (LEADS_TO) — *si:* La porción está implementada, compila o se ejecuta sin errores y está anotada en CHANGELOG.md.
  - *Cómo:* Escribe y ejecuta tests deterministas que citen @spec REQ-NN para cada requisito tocado (el rol de docs/subtasks/verificador.md puede ejecutar y reportar las comprobaciones con evidencias). Con componentes de IA, añade Evals; con un Agent Plugin, valida plugin.json y mcp.json. Si hay interfaz, comprueba WCAG 2.2 AA en cada pantalla, diálogo y tema, y haz la lista manual de docs/ACCESSIBILITY.md. Vigencia: ejecuta los tests con los avisos de deprecación como errores si el stack lo permite y, si hay manifiestos de dependencias, python dbv-specs-ops/scripts/dep-audit.py.
  - *Evita:* No marques una tarea como hecha sin un test en verde. No ignores un aviso de deprecación: corrígelo o anótalo como Deuda Técnica. No des por accesible lo que solo ha pasado axe: lo no probado va como «sin comprobar». Si un enfoque falla y lo reviertes, regístralo en la Rejection Memory antes de probar otro.
- Ship ↩ Simplify (TRIGGERS) — *si:* El gate de /ship encuentra un hallazgo Crítico sin resolver o la documentación contradice el código.
- Ship → End (LEADS_TO) — *si:* Versión elegida por el usuario, CHANGELOG.md publicado, commit y tag propuestos y, si se ha subido el tag, el Release publicado como Latest (no en borrador).
  - *Cómo:* Si el Release está en borrador, publícalo con python dbv-specs-ops/scripts/release-notes.py vX.Y.Z --publish cuando acabe el CI y el usuario confirme. Guarda el Snapshot de Contexto en task.md y resume al usuario lo entregado.
  - *Evita:* No dejes ficheros temporales ni cambios sin reflejar en task.md.

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->

$ARGUMENTS
