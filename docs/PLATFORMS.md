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
| **Claude Code** | `CLAUDE.md` (o `AGENTS.md` si no hay `CLAUDE.md`) | `.claude/commands/` (atajos `/dbv-<fase>`), `.claude/agents/dbv-{planificador,verificador,revisor}.md` (roles), hook `scripts/guard.py` en `.claude/settings.json` (opcional) |
| **Google Antigravity** | `AGENTS.md` y `GEMINI.md`, en la carpeta de trabajo y en las carpetas padre hasta la raíz del repo | `ANTIGRAVITY.md` (Planning Mode, Knowledge Items). Una skill por fase en `.agents/skills/dbv-*/` y los tres roles en `.agents/agents/dbv-*.md` (copia `.agents/` a la raíz del proyecto). Hook `scripts/guard.py` en `.agents/hooks.json` (opcional) |
| **Gemini CLI** | `GEMINI.md` | — |
| **Codex** | `AGENTS.md` | `.agents/skills/`, que se llaman con `$dbv-<fase>` (según su documentación; no probado en sesión real) |
| **Grok Build (antes Cursor)** | `AGENTS.md` | La ventana de agentes lee `.agents/skills/` (`/dbv-<fase>`), según su documentación. En su versión de terminal esa carpeta no figura a nivel de proyecto: usa la forma hablada |
| **Jules, Zed, Aider...** | `AGENTS.md` (estándar abierto) | — |
| **GitHub Copilot** | `.github/copilot-instructions.md` | El CLI lee `.agents/skills/` y `.claude/commands/` (`/dbv-<fase>`), según su documentación; no probado en sesión real |
| **Windsurf** | `.windsurfrules` (o `AGENTS.md`) | — |
| **ChatGPT / Gemini web** | nada: adjunta en el primer mensaje el fichero que genera `pg-guide.py --bundle prompt.md` (guía y fases juntas) | — |

Rutas de Antigravity verificadas en sesión real el 2026-12-12: `AGENTS.md` y `GEMINI.md` se cargan automáticamente como reglas; las 7 skills de fase en `.agents/skills/dbv-*/SKILL.md` se descubren con carga progresiva; los 3 subagentes en `.agents/agents/dbv-*.md` se cargan y ejecutan con sus herramientas (`read_file`, y `run_command` en `sandbox` para el verificador); y `.agents/hooks.json` con `scripts/guard.py` intercepta y deniega llamadas en sesiones nuevas (ejecutándose con directorio de trabajo `.agents/`, por lo que la ruta al script es relativa a `.agents/`).

## Qué es idéntico en todos y qué tiene alternativa

| Capacidad | Con aceleración nativa | Camino portable (funciona en cualquiera) |
|---|---|---|
| Entrar en una fase | `/dbv-<fase>` (`$dbv-<fase>` en Codex), con autocompletado | Escribir **«fase spec»**, «fase plan»… Es la forma principal: es texto normal y llega siempre. Los dos caminos leen los mismos ficheros, `docs/phases/<fase>.md`. No uses `/spec` a secas: Codex y Claude Code rechazan en su terminal un comando con `/` que no conocen, y `/plan` y `/ship` son nativos |
| Atajos por fase | `.claude/commands/dbv-<fase>.md` y `.agents/skills/dbv-<fase>/SKILL.md`, generados desde el grafo. La carga de skills se verificó en sesión real de Antigravity el 2026-12-12, con el formato anterior a la v3.5.0 | La forma hablada, que hace lo mismo |
| Revisor con contexto limpio | `.claude/agents/dbv-revisor.md` | `python dbv-specs-ops/scripts/review-packet.py` y pegar el paquete en una sesión nueva de cualquier asistente (`docs/REVIEW.md`). Con `--plan`, la segunda opinión es sobre el plan |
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

## Que la revisión nativa use nuestros criterios (opcional)

Varios asistentes traen su propia revisión (`/code-review`, `/review`, Bugbot…), que no conoce `docs/REVIEW.md` si nadie se lo dice:

| Asistente | Fichero que lee su revisión | Qué hacer |
|---|---|---|
| Claude Code | `REVIEW.md` en la raíz | Copia `docs/templates/REVIEW.template.md` como `REVIEW.md` |
| Grok Build (Bugbot) | `.cursor/BUGBOT.md` | Copia la misma plantilla como `.cursor/BUGBOT.md` |
| Codex | `AGENTS.md` | Nada: ya remite a `docs/REVIEW.md` |
| Copilot, en las *pull requests* | `.github/copilot-instructions.md` y `AGENTS.md` | Nada: ya remiten a `docs/REVIEW.md` |

Según la documentación de cada uno (diciembre de 2026); no probado en sesión real. La plantilla es un resumen: si cambias los criterios, cambia `docs/REVIEW.md` y vuelve a copiarla. No la instales sin que el usuario lo pida.

## La prueba del cambio

Para comprobar que cambiar de asistente no rompe nada (hazla al adoptar uno nuevo y tras tocar `MASTER_PROMPT.md`):

1. **Activadores.** `python dbv-specs-ops/scripts/agent-audit.py` debe terminar sin errores: cada activador apunta a un `MASTER_PROMPT.md` que existe.
2. **Arranque.** Abre el proyecto en el otro asistente y escribe «fase spec» con un requisito trivial. Debe abrir `docs/phases/spec.md`, leer `memory.md` y `task.md`, usar IDs `REQ-NN` y no inventar rutas fuera de `dbv-specs-ops/`.
3. **Evals.** Con el CLI no interactivo de ese asistente (`AI_CLI="<su cli> -p"`; para un valor que no sea `claude`, `gemini`, `copilot` o `cursor` la variable de entorno es el único camino) ejecuta `python dbv-specs-ops/scripts/run-evals.py`. El resumen `P/T pasan` no debe bajar respecto al del asistente anterior (regla de no regresión de `evals/README.md`). Mide que se sigue el *proceso*, no que el código sea igual de bueno.

## Cómo añadir un asistente nuevo

1. ¿Lee `AGENTS.md`? Entonces ya funciona: no añadas nada.
2. Si no, crea su activador mínimo (puntero a `docs/MASTER_PROMPT.md` y la nota de rutas) y añádelo a `ACTIVATORS` en `scripts/agent-audit.py` y a la tabla de arriba.
3. Cualquier acelerador nativo sale de `docs/` y tiene su camino portable en la tabla anterior.
4. Anota en esta tabla qué verificaste, dónde y cuándo.

## Pendiente de decisión

- **Worktrees nativos en Antigravity.** `workspace: branch` al invocar un subagente no se ha probado todavía en una sesión real (`orchestrate.py` cubre el camino portable).

> Verificado en GitHub Actions el 2026-12-12 (PR #1): `.github/workflows/dbv-checks.yml` pasa en `ubuntu-22.04` con Python 3.8 y 3.13.
