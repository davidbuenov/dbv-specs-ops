# 🧠 Memory & Context

> **Frontera de uso (Memory vs. Tasks):**
> - `task.md` → progreso **operativo**: checklist de tareas, Snapshot de Contexto (el paso exacto siguiente), y estado de la sesión.
> - `memory.md` → contexto **cualitativo y temático**: conocimiento persistente, decisiones técnicas profundas, lecciones, y el área del producto en foco (no el paso específico).
> Si hay info que sirva para los dos, prioriza: datos con fecha/paso exacto → `task.md`; razonamiento/por-qué/lecciones → `memory.md`.
>
> *Instrucción para la IA: Consulta este archivo al inicio de cada sesión para recuperar el hilo técnico. Actualiza las secciones correspondientes cuando el workflow lo indique (triggers en `/plan`, `/build`, `/test` y gate en `/ship`).*

## 🎯 Contexto Activo
- **Estado actual del desarrollo:** v3.5.0 preparada en la rama `v3.5.0` (2026-12-28); la publicada es la v3.4.0.
- **Foco inmediato:** publicar la v3.5.0, actualizar las apps derivadas y cerrar `dbv-tauri-starter` (`task.md`).

## 🏗️ Log de Decisiones Técnicas (ADR Ligero)
*Una línea por decisión cerrada; el razonamiento completo está en `memory.archive.md`.*

- **2026-12-12 - v3.3.0, comprobaciones automáticas a partir del análisis de [ECC](https://github.com/affaan-m/ECC):** se adopta lo que se puede comprobar con un script (vigencia, documentación, ficheros de instrucciones, guardarraíl, evals con trampa) y un contrato de portabilidad (`docs/PLATFORMS.md`): una fuente de verdad y adaptadores finos. No se copian su catálogo ni su puerta GateGuard (REJECTED-06 y 07). **Qué obliga a hacer:** toda regla nueva va en una línea en `MASTER_PROMPT.md` con el detalle en su documento, y solo se queda si un eval la justifica; todo acelerador de una plataforma tiene alternativa portable. El CHANGELOG de cada proyecto vive en su raíz. (detalle en memory.archive.md)
- **2026-12-28 - v3.5.0, instrucciones por fase y revisión medida:** `MASTER_PROMPT.md` es guía e índice y el detalle va en `docs/phases/`. Las fases se piden hablando («fase build») y los atajos son `/dbv-<fase>`, sin alias antiguos. La web vive en `web/` de este repo y se publica con Actions.
- (2026-10-29) v3.2.0, guía de IA única: plantilla común hasta la marca `dbv-ia:fin-guia-comun`; nunca pasar a un agente un flag sin documentar (detalle en memory.archive.md)
- (2026-10-16) v3.1.0, grafo de fases: `PROCEDURAL_GRAPH.json` es la única fuente y los comandos se generan; nada de auto-evolución (REJECTED-05) → un grafo completo en cada sesión perjudica (detalle en memory.archive.md)
- (2026-10-14) v3.0.0, trazabilidad y linter: IDs solo en requisitos nuevos, nunca renumerar; `run-evals` valida el CLI con lista blanca → no romper proyectos existentes (detalle en memory.archive.md)
- (2026-10-03) v2.9.0, IA de escritorio: local, nube con clave en el llavero, o agente por ACP (detalle en memory.archive.md)
- (2026-09-01) v2.8.0, cierre del ciclo: Maintain solo diagnostica, la revisión va en 3 pases y los guardarraíles son deterministas → lo *advisory* no basta (detalle en memory.archive.md)
- (2026-08-28) v2.7.0, definición de hecho de escritorio: 6 criterios obligatorios (detalle en memory.archive.md)
- (2026-08-22) v2.6.0, migración web → escritorio: 4 decisiones por escrito antes de envolver una web (detalle en memory.archive.md)
- (2026-08-21) v2.5.1, trampas reales de Tauri y plantillas de CI completas → generalizar lo que falló en producción (detalle en memory.archive.md)
- (2026-08-13) v2.5.0, apps nativas, CI multiplataforma y tiendas: guías aparte y dos puertas → no cargar a los proyectos web (detalle en memory.archive.md)
- (2026-08-07) v2.4.0, Agent Plugins 1.0.0: empaquetado estándar para MCP y skills → portabilidad (detalle en memory.archive.md)
- (2026-07-29) v2.3.0, diseño opcional (Impeccable, SkillUI): la fuente es `docs/DESIGN.md` y la copia de la raíz es derivada → una sola fuente (detalle en memory.archive.md)
- (2026-06-15) v2.0.0, Agentic Engineering: los evals van dentro de `/test` y la auditoría de seguridad en `/code-simplify` → no añadir fases (detalle en memory.archive.md)

## ⚠️ Lecciones Aprendidas / Errores Evitados

- **Usabilidad:** los conceptos nuevos se integran en las fases existentes; no se añaden preguntas ni configuración al usuario.
- **Onboarding:** el framework va aislado en `dbv-specs-ops/`, con activadores ligeros en la raíz.
- **Commit de versión:** formato conciso `Version X.Y.Z`, no Conventional Commits largos.
- **Declarar una regla no basta:** sin una revisión que la audite o un guardarraíl determinista, no se cumple.
- **Este repo no se auto-aplica el ciclo de fases:** no invoques `/spec`, `/plan`, etc. aquí; el cierre de versión se hace a mano.
- **Un framework de prompts se verifica con la IA real** (2026-10-14), no solo con scripts: así salieron 4 fallos. En el manifiesto de actualización, lo obligatorio y las excepciones van en filas separadas. `--allowedTools` se come el prompt si va delante. (detalle en memory.archive.md)
- **El README lo lee primero una IA** (2026-10-15): empieza por el mensaje de una línea. Un `git clone` deja un `.git` anidado que impide versionar las specs. (detalle en memory.archive.md)
- **Un borrador técnico se ejecuta antes de aplicarlo** (2026-10-14), con entradas buenas y malas; un linter se aplica primero a sí mismo. (detalle en memory.archive.md)
- **Una regla nueva no puede romper lo que ya funciona** (2026-10-14): obligatoria solo para lo nuevo y con modo `--changed` para lo heredado.
- **El CI comprueba lo que ve el usuario, no el texto del fichero** (2026-09-29): Homebrew estaba en verde con el comando roto. (detalle en memory.archive.md)
- **Un paso de CI que ejecuta un binario se prueba antes en WSL** (2026-09-28): el del AppImage se habría colgado.
- **Una lección de un proyecto derivado se sube a la vez al framework y a la plantilla** (2026-09-28): si no, las apps nuevas la repiten.
- **Un paper se adapta, no se copia** (2026-10-16): mira qué configuración produjo cada cifra; un grafo experto sin evolución llegó a empeorar el resultado. (detalle en memory.archive.md)
- **Generar en vez de copiar** (2026-10-16): una fuente, el resto generado, y un linter que falla si divergen.
- **MSIX** (2026-12-10): la virtualización de `AppData` rompe los subprocesos externos, y falta `core:window:allow-close` para cerrar; ver `MARKETPLACE_PUBLISHING.md` §7.1 y `NATIVE_DESKTOP_APPS.md` §6.15-6.16.
- **Release en borrador** (2026-12-10): `/ship` acaba con `release-notes.py vX.Y.Z --publish`, no con el push.
- **La medición también se equivoca** (2026-12-12): el primer piloto daba suspensos falsos porque el framework copiado incluía la clave de la prueba, y porque la IA se paraba a pedir una aprobación que nadie podía darle. Lee las respuestas antes de creer el número.
- **Qué demuestra (y qué no) el benchmark v3.3.0** (2026-12-12, Gemini, Sonnet y Haiku): el framework consigue que la IA deje tests (del 77 al 100 % de las tareas, frente a menos del 10 %), ya desde la v3.0.0. La v3.3.0 es la única sin suspensos con Claude (38/38; v3.2.0 tuvo 5), sobre todo por la regla de secretos en tests; indicio, no prueba (p = 0,06). El grafo de fases no muestra mejora en estas tareas, y la v3.3.0 no es más rápida que la v3.2.0. Con modelos locales 2B–8B falla la edición de ficheros, no el prompt (`docs/BENCHMARKS.md`).

- **Una regla «obligatoria» genera falsas alarmas al revisar** (2026-12-28): el revisor marcaba como Importante cualquier estándar de estilo. La severidad se dice donde el revisor la busca (pase y tabla de `REVIEW.md`), no en un apartado aparte: ponerla solo allí no cambió nada.
- **Mide el ruido además de la detección** (2026-12-28): Haiku encontraba los cinco fallos con y sin framework; la diferencia estaba en las falsas alarmas.
- **Un 0 de 8 redondo suele ser culpa de la prueba** (2026-12-28): git no veía un cambio con el mismo tamaño y fecha, y una función «equivalente» no lo era. Lee qué hizo la IA antes de tocar la regla.

## 🚫 Rejection Memory (Caminos Descartados)
*Enfoques probados o evaluados y descartados. La IA la lee antes de proponer un enfoque en `/plan`, `/test`, `/code-simplify` y `/maintain` para no repetirlos (en este repo, al planificar cambios del framework). Es evidencia, no una orden: si el contexto cambia, se reabre explicándolo. El número es el máximo + 1 y nunca se reutiliza; una entrada que deja de aplicar se tacha y se anota por qué. Formato: `- **REJECTED-NN** (AAAA-MM-DD) · Ámbito: <dónde aplica> — Intento: <qué se probó> → Motivo: <evidencia del fallo> → En su lugar: <alternativa>`.*

- **REJECTED-01** (2026-08-22) · Ámbito: Tauri v2 sin bundler (`withGlobalTauri: true`) — Intento: llamar `isTauri` a la constante de la capa de adaptación (`const isTauri = …` en `api.js`) → Motivo: Tauri v2 ya declara un global `isTauri`; en un script clásico la redeclaración es un `SyntaxError` que anula el fichero entero sin aviso → En su lugar: `runningInTauri` (`WEB_TO_DESKTOP_MIGRATION.md` §3.1).
- **REJECTED-02** (2026-09-01) · Ámbito: reglas de `<coding_standards>` — Intento: confiar en que declarar «un solo `return` + Guard Clauses» como obligatorio en `MASTER_PROMPT.md` basta → Motivo: seguía apareciendo código real con 5-6 `return` por función → En su lugar: pase de Cumplimiento en `docs/REVIEW.md` y linter AST `scripts/dbv-lint.py`.
- **REJECTED-03** (2026-09-28) · Ámbito: CI de AppImage — Intento: comprobar el `.zsync` ejecutando el AppImage con `--appimage-updateinformation` y `APPIMAGE_EXTRACT_AND_RUN=1` → Motivo: el runtime ignora el flag, arranca la aplicación y bloquea el runner hasta el timeout → En su lugar: leer la sección `.upd_info` del ELF con `objcopy` (`NATIVE_APPS_RELEASE_CI.md` §6quater).
- **REJECTED-04** (2026-10-16) · Ámbito: `MASTER_PROMPT.md` y comandos — Intento: copiar en `<workflow>` las transiciones de todas las fases del grafo y pegarlas a mano en cada comando → Motivo: inyecta el grafo completo en cada sesión (la Tabla 3 de arXiv:2609.09153 muestra que eso perjudica) y las copias manuales ya divergían antes de aplicarlas → En su lugar: un puntero `<procedural_graph>` en el prompt y bloques generados con `pg-guide.py --write-commands`, vigilados por `dbv-lint.py`.
- **REJECTED-05** (2026-10-16) · Ámbito: Fase 7 / `run-evals.sh` — Intento: auto-evolución automática del grafo (mutaciones aceptadas si `S_val` no baja, con `evals/.last_score` y `--gate`) → Motivo: no hay conjunto de validación (un solo eval, así que `S_val` solo vale 0 o 1), cada ejecución es una llamada no determinista y de pago al CLI, el propio paper avisa de que con 20 episodios las decisiones son «una traza de búsqueda» y no tests de significancia, y `UPGRADE_PROMPT` sobrescribiría el grafo mutado → En su lugar: el principio como regla de mantenimiento (un cambio del prompt, el grafo o los comandos no debe bajar el número de evals que pasan) y un resumen `PASA/TOTAL` en `run-evals.sh`. Reabrir si `evals/` llega a tener una suite real.
- **REJECTED-06** (2026-12-12) · Ámbito: distribución de las mejoras inspiradas en ECC — Intento: empaquetarlas como un plugin solo de Claude Code (hooks, agentes y comandos propios de esa plataforma) → Motivo: el framework debe funcionar igual con Antigravity y otros asistentes, y el estándar Agent Plugins ya está cubierto en el repo; lo específico de una plataforma ataría las reglas a ella → En su lugar: reglas y roles portables en `docs/` y `scripts/` (Python 3.8+, solo biblioteca estándar) y, como mucho, adaptadores finos que apuntan a ellos (`.claude/agents/dbv-revisor.md`). Reabrir si deja de exigirse la compatibilidad entre asistentes.
- **REJECTED-07** (2026-12-12) · Ámbito: puertas de ECC y catálogo de agentes/skills — Intento: copiar la puerta GateGuard (obligar a citar hechos antes de editar) y su catálogo de unos 70 agentes y 300 skills → Motivo: el estudio confirmatorio de la propia GateGuard no logró confirmar el beneficio (52 % frente a 38 %, McNemar p = 0,21) con un coste de +37 % de turnos y +40 % de coste; no hay medición que respalde el catálogo, y más piezas son más contexto que la IA lee al empezar → En su lugar: un rol por necesidad real (planificador, verificador, revisor), `trap-evals.py` para medir antes de añadir reglas nuevas, y cualquier regla extra solo si un eval la justifica.

## 🗺️ Mapa de Relaciones
*Breve descripción de cómo interactúan los módulos actuales para ayudar a la IA a navegar el código.*

- **[Módulo/Componente]:** [Responsabilidad y Dependencias]
- *Ejemplo: `auth_service.js` gestiona el JWT y depende de `api_client.js`. (Borra esta línea de ejemplo al crear la primera entrada real).*

---

## 🧹 Política de Mantenimiento

*Aplicar en cada `/ship` de tipo Major, o cuando este fichero supere las 200 líneas activas o ~16 KB (formato Hot/Warm/Cold en `<context_management>` de `MASTER_PROMPT.md`):*

- **Consolida** decisiones relacionadas en una sola entrada.
- **Archiva** los ADRs antiguos y las lecciones ya internalizadas en el código: muévelos a `memory.archive.md` (créalo si no existe) y deja una línea por ADR: `- (AAAA-MM-DD) <título>: decisión → motivo clave (detalle en memory.archive.md)`.
- **Elimina** entradas que describan decisiones revertidas o ya obsoletas.
- **Objetivo:** mantener `memory.md` por debajo de ~200 líneas y ~16 KB activos para que la IA pueda leerlo íntegramente en cada sesión sin pérdida de atención.
