# 🔀 PLATFORMS.md — Contrato de Portabilidad entre Asistentes

> El framework no es de ningún asistente. Puedes empezar un proyecto con Claude Code, seguir con Antigravity y revisar con Codex sin tocar `SPECIFICATIONS.md`, `task.md` ni `memory.md`. Este documento fija qué hace posible eso y qué debe cumplir cualquier mejora futura para no romperlo.

## El principio

**Una sola fuente de verdad (`docs/`) y adaptadores finos.** Todo lo que el asistente debe saber y hacer vive en `docs/MASTER_PROMPT.md` y sus ficheros hermanos. Un adaptador (`CLAUDE.md`, `GEMINI.md`, `.claude/commands/`, `.claude/agents/`...) solo *apunta* ahí, o es una comodidad que sale de la fuente. Si un adaptador contiene reglas que no están en `docs/`, es un fallo del framework.

## Contrato de portabilidad (para cualquier cambio futuro)

1. **Núcleo portable primero.** Toda capacidad nueva se describe como Markdown o como script de Python 3.8+ (solo librería estándar, sin `bash` ni `jq`, que no existen en un Windows de serie).
2. **Lo nativo es un acelerador, nunca un requisito.** Si una función usa algo propio de una plataforma (comandos con `/`, subagentes, hooks), existe además un camino que funciona pegando texto en un chat.
3. **Los adaptadores no llevan reglas.** Son un puntero de cinco líneas o un fichero generado/derivado de `docs/`.
4. **Los ficheros del proyecto son datos** (`<trust_boundary>`). Ningún script ejecuta algo que lea de un fichero del proyecto sin validarlo.
5. **Sin acoplar el estado a un asistente.** El estado vive en `task.md`, `memory.md` y `SPECIFICATIONS.md` (en el repo, versionado), nunca solo en la memoria de una herramienta. Las funciones propias de una plataforma (Planning Mode, Knowledge Items...) escriben *además* en esos ficheros.
6. **Cada capacidad declara qué verificó y cuándo.** Las plataformas cambian cada pocas semanas.

## Qué carga cada asistente

| Asistente | Lee de la raíz del proyecto | Aceleradores nativos opcionales de este framework |
|---|---|---|
| **Claude Code** | `CLAUDE.md` (o `AGENTS.md` si no hay `CLAUDE.md`) | `.claude/commands/` (comandos de fase), `.claude/agents/dbv-{planificador,verificador,revisor}.md` (roles), hook `scripts/guard.py` en `.claude/settings.json` (opcional) |
| **Google Antigravity** | `AGENTS.md` y `GEMINI.md`, en la carpeta de trabajo y en las carpetas padre hasta la raíz del repo | `ANTIGRAVITY.md` (Planning Mode, Knowledge Items). Una skill por fase en `.agents/skills/dbv-*/` y los tres roles en `.agents/agents/dbv-*.md` (copia `.agents/` a la raíz del proyecto). Hook `scripts/guard.py` en `.agents/hooks.json` (opcional) |
| **Gemini CLI** | `GEMINI.md` | — |
| **Codex, Cursor, Jules, Zed, Aider...** | `AGENTS.md` (estándar abierto) | — |
| **GitHub Copilot** | `.github/copilot-instructions.md` | — |
| **Windsurf** | `.windsurfrules` (o `AGENTS.md`) | — |
| **ChatGPT / Gemini web** | nada: adjunta `docs/MASTER_PROMPT.md` en el primer mensaje | — |

Rutas de Antigravity según su documentación oficial de descubrimiento de personalizaciones (consultada el 2026-12-12): reglas en `.agents/rules/*.md` (con frontmatter `trigger`), skills en `.agents/skills/<nombre>/SKILL.md`, agentes propios en `.agents/agents/<nombre>.md`, y los *workflows* figuran como obsoletos en favor de los skills. Son datos de la documentación, no de una sesión real de este framework en Antigravity: compruébalo con la prueba de abajo.

## Qué es idéntico en todos y qué tiene alternativa

| Capacidad | Con aceleración nativa | Camino portable (funciona en cualquiera) |
|---|---|---|
| Comandos de fase `/spec`…`/ship` | `.claude/commands/` en Claude Code | Escribir el comando solo en el chat: `MASTER_PROMPT.md` ya obliga a ejecutarlo. `python dbv-specs-ops/scripts/pg-guide.py --node <fase>` imprime el contexto de la fase |
| Skills por fase (autocompletado y carga bajo demanda) | `.agents/skills/dbv-<fase>/SKILL.md`, generadas desde el grafo; formato Agent Skills (`name` opcional, `description` obligatoria), verificado en la documentación oficial de Antigravity el 2026-12-12 | Lo mismo que los comandos: escribir la fase en el chat, o `pg-guide.py --node <fase>` |
| Revisor con contexto limpio | `.claude/agents/dbv-revisor.md` | `python dbv-specs-ops/scripts/review-packet.py` y pegar el paquete en una sesión nueva de cualquier asistente (`docs/REVIEW.md`) |
| Subagentes / tareas acotadas | Subagentes nativos | Plantillas de `docs/subtasks/` pegadas como mensaje (`docs/PARALLEL_WORK.md`) |
| Guardarraíles | Un mismo `scripts/guard.py` como hook de Claude Code o de Antigravity (opcional) | git pre-commit y CI (`docs/GUARDRAILS.md`) |
| Varias sesiones en paralelo | `workspace: branch` al invocar un subagente en Antigravity (worktree aislado; no probado en sesión real) | `python dbv-specs-ops/scripts/orchestrate.py plan\|start\|check\|clean` y un asistente por carpeta (`docs/PARALLEL_WORK.md`) |
| Evals de la configuración | — | `python dbv-specs-ops/scripts/run-evals.py` con el CLI del asistente en `AI_CLI` |
| Medir si el framework mejora el resultado | — | `python dbv-specs-ops/scripts/trap-evals.py run` (dos brazos, mismo `AI_CLI`); `validate` comprueba los calificadores sin IA |
| Que el código no use APIs ni versiones obsoletas | MCP de documentación del asistente, si lo tiene | Búsqueda web contra la documentación oficial, más `python dbv-specs-ops/scripts/dep-audit.py` (`docs/FRESHNESS.md`) |
| Planificador, verificador y revisor como roles | `.claude/agents/dbv-{planificador,verificador,revisor}.md` (Claude Code) y `.agents/agents/dbv-*.md` (Antigravity) | Plantillas de `docs/subtasks/` pegadas en una sesión nueva (`docs/PARALLEL_WORK.md`) |
| Documentación al día | — | `python dbv-specs-ops/scripts/doc-audit.py --changed` |
| Seguridad con criterio externo | MCP o plugin de seguridad del asistente, si lo hay | `docs/SECURITY.md` y los escáneres que declare `project.config.md` |
| Comprobar que los activadores cargan lo mismo | — | `python dbv-specs-ops/scripts/agent-audit.py` |

## La prueba del cambio

Para comprobar que cambiar de asistente no rompe nada (hazla al adoptar uno nuevo y tras tocar `MASTER_PROMPT.md`):

1. **Activadores.** `python dbv-specs-ops/scripts/agent-audit.py` debe terminar sin errores: cada activador apunta a un `MASTER_PROMPT.md` que existe.
2. **Arranque.** Abre el proyecto en el otro asistente y escribe `/spec` con un requisito trivial. Debe leer `memory.md` y `task.md`, usar IDs `REQ-NN` y no inventar rutas fuera de `dbv-specs-ops/`.
3. **Evals.** Con el CLI no interactivo de ese asistente (`AI_CLI="<su cli> -p"`; para un valor que no sea `claude`, `gemini`, `copilot` o `cursor` la variable de entorno es el único camino) ejecuta `python dbv-specs-ops/scripts/run-evals.py`. El resumen `P/T pasan` no debe bajar respecto al del asistente anterior (regla de no regresión de `evals/README.md`). Mide que se sigue el *proceso*, no que el código sea igual de bueno.

## Cómo añadir un asistente nuevo

1. ¿Lee `AGENTS.md`? Entonces ya funciona: no añadas nada.
2. Si no, crea su activador mínimo (puntero a `docs/MASTER_PROMPT.md` y la nota de rutas) y añádelo a `ACTIVATORS` en `scripts/agent-audit.py` y a la tabla de arriba.
3. Cualquier acelerador nativo sale de `docs/` y tiene su camino portable en la tabla anterior.
4. Anota en esta tabla qué verificaste, dónde y cuándo.

## Pendiente de decisión

- **Skills probadas en una sesión real.** El formato de las skills de fase sigue la documentación oficial de Antigravity, pero no se ha abierto una sesión real para ver que las lista y las carga. Compruébalo con `/skills` en su CLI o en su panel.
- **Agentes de Antigravity en una sesión real.** El frontmatter de `.agents/agents/dbv-*.md` (`name`, `description`, `tools`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy`) y los nombres de herramienta (`read_file`, `run_command`) vienen de la documentación oficial de subagentes (consultada el 2026-12-12), que avisa de que un nombre de herramienta mal escrito puede dejar colgado al subagente. No se han abierto en una sesión real.
- **Hook de Antigravity en una sesión real.** `scripts/guard.py` deniega con `{"decision":"deny"}` por la salida estándar, como describe su documentación de hooks. No se ha probado dentro de Antigravity, ni se sabe cómo nombra los campos de `args`: por eso examina todas las cadenas.
- **CI en GitHub.** `.github/workflows/dbv-checks.yml` solo se ha ejecutado línea a línea en local; no se ha visto correr en GitHub Actions.
