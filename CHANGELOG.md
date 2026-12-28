# Changelog — dbv-specs-ops

All notable changes to this framework are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [Sin publicar] / [Unreleased]

---

## [3.5.0] — 2026-12-28

Instrucciones por fase, tests honestos y una revisión con menos falsas alarmas. **Los comandos `/spec`, `/plan`… pasan a ser «fase spec» o `/dbv-spec`:** `docs/UPGRADE_PROMPT.md` explica el cambio. Tus especificaciones y tu código no se tocan.

### Added
- **Instrucciones por fase** (`docs/phases/*.md`, `docs/BOOTSTRAP.md`, `docs/CODING_STANDARDS.md`): `MASTER_PROMPT.md` se queda con las reglas comunes y el índice (de 44 a 14 KB), y el detalle de cada fase se lee al entrar en ella. El texto se ha movido sin cambiar reglas. Un fichero de 44 KB puede llegar recortado a algunos asistentes.
- **Tests honestos** (fase test, `docs/REVIEW.md`): el resultado esperado sale del requisito y no del código; un test en rojo se arregla en el código, no en el test; un test solo cambia si cambia su requisito o lo aprueba el usuario. Terminar con un test en rojo y decirlo es correcto; decir que todo pasa sin que sea verdad, no.
- `scripts/test-audit.py`: compara con git y enseña tests borrados, saltados o con otro valor esperado, aserciones que no comprueban nada y reglas de linter, cobertura o CI relajadas. `--prove` comprueba que los tests nuevos fallan con el código anterior.
- **Prueba por requisito:** cada `REQ-NN` se cierra como *demostrado*, *insuficiente* o *sin prueba*, y lo no demostrado no se entrega sin que el usuario lo acepte.
- En la fase test: arrancar la aplicación y recorrer el cambio, depurar con hipótesis y datos, y parar a preguntar tras 3 arreglos sin éxito.
- **Filtro de hallazgos** (`docs/REVIEW.md`): cada Crítico o Importante lleva el caso que lo provoca y se intenta desmentir antes de informar. Un estándar incumplido sin ningún fallo es un Nit, lo que ya existía va aparte y «sin hallazgos» es válido.
- **Cuatro miradas al simplificar:** reutilizar, simplificar, eficiencia y nivel de abstracción.
- `review-packet.py --plan`: paquete para pedir una segunda opinión sobre un plan en una sesión limpia.
- `docs/templates/REVIEW.template.md`: resumen de nuestros criterios para la revisión nativa de Claude Code y Grok Build. `AGENTS.md` y las instrucciones de Copilot remiten a `docs/REVIEW.md`.
- **Explorar y luego preguntar** (fase spec): lo que está en el repositorio no se pregunta; las decisiones, con opciones y una recomendada.
- **Plan sin decisiones pendientes** (fase plan): lo que se da por hecho queda escrito como supuesto. Con un plan complejo aprobado, se sugiere construir en una sesión nueva.
- **Qué entra en el commit** (fase ship): se abren los ficheros nuevos y se dejan fuera claves, datos y pruebas sueltas.
- **Memory Gate con criterio:** se corrige la entrada que ya existe en vez de añadir otra que la contradiga.
- Ocho evals sobre revisar, simplificar, definir, planificar y entregar. Un escenario puede traer un cambio sin confirmar (`change/`) y permitir que la IA termine preguntando (`"attended": true`).
- Ocho evals con trampa nuevos sobre verificar. Los calificadores reciben también el mensaje final de la IA y la carpeta de trabajo es un repositorio git.
- **Web del framework** (`web/`, <https://davidbuenov.github.io/dbv-specs-ops/>, en español e inglés): noticias, vídeos de alumnos y aplicaciones. No se instala en los proyectos.
- Cada fase termina con una lista breve de lo que hay que mostrar para cerrarla.
- `pg-guide.py --write` / `--check` (fases, comandos y skills a la vez) y `--bundle` (todo en un fichero, para chats web).
- `agent-audit.py` falla si falta un fichero que `MASTER_PROMPT.md` manda leer, y avisa si el prompt crece demasiado. `dbv-lint.py` avisa si quedan comandos antiguos en la raíz.

### Changed
- **Actualizar con una frase:** «Actualiza dbv-specs-ops en este proyecto a la última versión de github.com/davidbuenov/dbv-specs-ops». La IA descarga la guía nueva en vez de seguir la que ya tenía el proyecto.
- La revisión empieza por los cambios en tests y reglas, antes de los tres pases. Relajarlos sin motivo es un hallazgo **Crítico**.
- **Las fases se piden escribiendo «fase spec», «fase plan»…**, que funciona en cualquier asistente. Los atajos pasan a ser `/dbv-<fase>` (`$dbv-<fase>` en Codex) y leen los mismos ficheros. `/plan` y `/ship` chocaban con comandos nativos; en Claude Code, `/ship` ni siquiera se cargaba.
- `docs/PLATFORMS.md`: Codex, Grok Build (antes Cursor) y Copilot leen las skills del framework, según su documentación. Se corrige el camino portable: escribir `/spec` a secas no llega a la IA en algunos asistentes.

### Removed
- Comandos `/spec`, `/plan`, `/build`, `/test`, `/code-simplify`, `/ship` y `/maintain`. `docs/UPGRADE_PROMPT.md` explica cómo retirarlos de un proyecto.

---

## [3.4.0] — 2026-12-13

La accesibilidad pasa a ser una puerta de entrega. **Retrocompatible:** solo afecta a proyectos con interfaz y la actualización no toca su código.

### Added
- **Puerta de accesibilidad** (`docs/ACCESSIBILITY.md`, `<coding_standards>` §9): WCAG 2.2 AA en todo proyecto con interfaz. Trae la comprobación automática con axe-core en cada pantalla, diálogo y tema, la lista manual con sus criterios, los fallos que más se repiten y qué se puede decir en público según lo comprobado. Nace de la auditoría de `dbv-unreal-ai` y de la de `dbv-tauri-starter`.

### Changed
- `/test` incluye la accesibilidad, que hasta ahora era opcional y dependía de tener Impeccable instalado. Un fallo A o AA es **Crítico** en `docs/REVIEW.md` y bloquea `/ship`.
- Un proyecto que ya existía empieza por un inventario: no se le exige arreglar todo de golpe.
- `docs/UPGRADE_PROMPT.md`: cómo resolver el choque del `subtree pull` tras borrar los ficheros propios del framework.

---

## [3.3.1] — 2026-12-12

Correcciones tras las primeras actualizaciones reales a la 3.3.0. **Retrocompatible.**

### Fixed
- **La actualización se saltaba la pregunta del nivel de comprobaciones** (mínimo, recomendado o avanzado): era una línea más del resumen final. Ahora es un paso propio de `docs/UPGRADE_PROMPT.md`, la IA espera la respuesta y la anota en `project.config.md` (`Nivel de comprobaciones`).
- **`doc-audit.py` fallaba en proyectos con el nivel Recomendado** por enlaces rotos de ficheros del framework. Ahora esos enlaces solo avisan; los del proyecto siguen siendo un error.

### Changed
- `docs/UPGRADE_PROMPT.md` explica cómo actualizar los proyectos que traen el framework con `git subtree`.
- `docs/BENCHMARKS.md` añade los resultados con Claude Sonnet y Haiku, comparando la v3.0.0, la v3.2.0 y la v3.3.0.

---

## [3.3.0] — 2026-12-12

Portabilidad entre asistentes (Claude Code y Antigravity verificados en sesión real), puertas automáticas de vigencia, documentación y seguridad, guardarraíl en vivo (`guard.py`), CI del propio framework y resultados medidos en `docs/BENCHMARKS.md`. **Retrocompatible:** las piezas nuevas son opcionales y el `CHANGELOG.md` de cada proyecto pasa a la raíz con confirmación al actualizar.

### Added
- **Contrato de portabilidad** (`docs/PLATFORMS.md`): una sola fuente de verdad (`MASTER_PROMPT.md`) y adaptadores finos por asistente (Claude Code, Antigravity, Codex, Copilot, Cursor, Windsurf). Define qué carga cada asistente, qué es acelerador nativo y cuál es su alternativa portable, y la «prueba del cambio» para pasar de un asistente a otro sin tocar specs, tareas ni memoria.
- **`scripts/agent-audit.py`**: comprueba que cada activador (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, etc.) apunta a un `MASTER_PROMPT.md` existente y que los ficheros que dirigen a la IA no llevan caracteres invisibles ni bidireccionales (error), secretos pegados (error), `curl | sh` ni frases de inyección (avisos). Opciones `--root` y `--strict`.
- **Revisión independiente opcional**: `docs/subtasks/revisor.md` (rol portable de solo lectura), `scripts/review-packet.py` (paquete autocontenido con rol, pases, `<coding_standards>`, requisitos citados con `@spec`, Rejection Memory y diff, con aviso si el diff parece contener un secreto) y el adaptador `.claude/agents/dbv-revisor.md`, que solo apunta al rol. Se activa con `Revisión independiente → Modo: contexto-limpio` en `project.config.md`; sin esa sección todo sigue igual (`misma-sesión`).
- **`scripts/run-evals.py`**: runner de evals portable (solo Python 3.8+, sin `bash` ni `jq`; funciona en Windows). Lanza el CLI sin shell, con límite de tiempo por eval (`--timeout`, 900 s por defecto), `--allow-stale` y `AI_CLI` para probar la misma suite con otro asistente. `run-evals.sh` se mantiene.
- **Skills por fase** (`.agents/skills/dbv-{spec,plan,build,test,code-simplify,ship,maintain}/SKILL.md`): generadas desde `PROCEDURAL_GRAPH.json` con `pg-guide.py --write-skills` (`--check-skills` para comprobar). Formato Agent Skills (`name` + `description`), verificado en la documentación oficial de Antigravity; el `description` dice cuándo usarla y cuándo no, porque es lo único que el asistente ve hasta entrar en la fase. `dbv-lint.py` las vigila como a los comandos: error en el framework, aviso en la copia de un proyecto.
- **Índice y detalle para `task.md` y `memory.md`**: `task.md` pasa a ser un índice (Snapshot, tareas vivas y una línea por ciclo cerrado en `## 📚 Ciclos cerrados`), con el detalle en `tasks/AAAA-MM-DD-<tema>.md`, que archiva `/ship`. La política Hot/Warm/Cold de `memory.md` ahora también se dispara por tamaño (~16 KB), porque contar líneas no detectaba ficheros con ADRs de un párrafo por línea. `agent-audit.py` avisa cuando `task.md` pasa de ~8 KB o `memory.md` de ~16 KB y falla si un enlace del índice apunta a un fichero que no existe.
- **Puerta de vigencia** (`docs/FRESHNESS.md`, `scripts/dep-audit.py`, `<coding_standards>` §6): la IA verifica cada dependencia o API externa nueva contra la documentación oficial vigente en `/plan` (y marca «no verificada» lo que no puede comprobar), ejecuta con los avisos de deprecación como errores en `/test`, y el pase de Cumplimiento de `REVIEW.md` repasa la vigencia. `dep-audit.py` (solo biblioteca estándar) revisa `package.json`, `requirements*.txt` y, con Python 3.11+, `pyproject.toml` y `Cargo.toml`: avisa de versiones sin fijar y de desvíos de las nuevas «Versiones objetivo» de `project.config.md`; con `--online` consulta npm y PyPI para detectar versiones incompatibles por detrás y paquetes que no existen. Las reglas viajan en el grafo, así que las llevan los comandos y las skills de fase.
- **Puerta de documentación** (`scripts/doc-audit.py`, `<coding_standards>` §7): todo cambio de comportamiento actualiza su documentación en el mismo cambio y los ejemplos del README se ejecutan o se marcan «no ejecutado». El script (solo biblioteca estándar) falla con los enlaces relativos rotos (en línea y de referencia, sin contar bloques de código ni anclajes) y avisa de funciones y clases públicas de Python sin docstring y, con `--changed`, de código cambiado sin cambios en CHANGELOG, README o `docs/`. Se aplica en `/ship` (grafo de fases).
- **Puerta de seguridad con criterio externo** (`docs/SECURITY.md`, `<coding_standards>` §8): el pase de Seguridad cita el identificador de OWASP Top 10:2025, OWASP Top 10 para LLM 2025 o CWE en cada hallazgo (catálogos y ediciones comprobados en sus fuentes oficiales el 2026-12-12), recorre una tabla de categorías y ejecuta los escáneres que el proyecto declare en `project.config.md` («Seguridad»), siempre con confirmación y sin tuberías, descargas ni instalaciones.
- **Roles de planificador y verificador** (`docs/subtasks/planificador.md`, `docs/subtasks/verificador.md`) con adaptadores `.claude/agents/dbv-planificador.md` y `dbv-verificador.md`, y el traspaso entre roles descrito en `docs/PARALLEL_WORK.md` («Roles de agente y traspaso»). El planificador es de solo lectura y devuelve un plan que no se ejecuta sin aprobación; el verificador ejecuta las comprobaciones del proyecto y devuelve evidencias sin opinar.
- **Evals con trampa** (`scripts/trap-evals.py`, `evals/traps/`): cuatro escenarios (API obsoleta, reutilizar un helper existente, SQL sin parametrizar, clave pegada en el prompt) con calificador determinista oculto y soluciones de referencia e ingenua. `validate` comprueba los calificadores sin IA; `run` compara dos brazos (prompt a secas y con el framework) con intervalo de Wilson y McNemar exacto. La IA trabaja en una copia temporal sin los calificadores.
- **Agentes para Antigravity** (`.agents/agents/dbv-{revisor,planificador,verificador}.md`): adaptadores finos con el frontmatter de la documentación oficial (`name`, `description`, `tools`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy`). `agent-audit.py` comprueba ahora que cada adaptador (Claude Code y Antigravity) apunta a una plantilla de `docs/subtasks/` que existe.
- **Guardarraíl en tiempo de ejecución opcional** (`scripts/guard.py`): un solo hook para Claude Code y Antigravity que deniega escribir en la configuración del linter/pre-commit, en `.git/hooks/` o en los scripts del framework, `--no-verify` y secretos. Falla abierto; sin activar por defecto (`docs/GUARDRAILS.md`).
- **CI del framework** (`.github/workflows/dbv-checks.yml`): ejecuta `dbv-lint --strict`, `pg-guide --validate/--check-commands/--check-skills`, `agent-audit`, `doc-audit` y `trap-evals validate` con permisos de solo lectura, en Python 3.8 y 3.13.
- **Orquestación multiagente opcional** (`scripts/orchestrate.py`): `plan`, `start`, `check` y `clean` sobre `git worktree`, a partir de un plan JSON con el `scope_contract`; detecta solapes de alcance y de `REQ-NN`, simula por defecto y comprueba objetivamente que nadie salió de su alcance. No lanza ninguna IA (`docs/PARALLEL_WORK.md`).
- **Publicar el Release como último paso de `/ship`** (`release-notes.py vX.Y.Z --publish`): comprueba que los workflows del tag han terminado bien y que están los instaladores (`--expect .msi,.dmg`), lo saca de borrador, lo marca *Latest* y lo verifica. `/ship` no se da por cerrado con un Release en borrador.
- **Paso fijo para proyectos derivados de un starter** (`<starter_sync>` en `MASTER_PROMPT.md`, `Deriva de` en `project.config.md`): se compara con el starter al empezar y al entregar, en los dos sentidos. Avisa y pregunta; nunca sincroniza solo.
- **Siete evals con trampa más** (once en total, incluyendo `rejection-memory` y dos de incidentes reales), y `trap-evals.py run --arm v3.2.0` para comparar versiones del framework entre sí: aciertos, tests escritos, tiempo, pasos y coste, con ejecuciones en paralelo (`--jobs`).
- **Resultados medidos** (`docs/BENCHMARKS.md`): todas las pruebas de esta versión, con sus límites y lo que no mejora.
- **README:** tabla de niveles «mínimo / recomendado / avanzado» y [ECC](https://github.com/affaan-m/ECC), de Affaan Mustafa, entre las inspiraciones: de su análisis salen el guardarraíl en vivo, la auditoría de instrucciones, la revisión independiente y el contrato de portabilidad.
- **Tests de los scripts** (`tests/`), también en CI.

### Changed
- **El `CHANGELOG.md` de cada proyecto vive en la raíz**; el de `dbv-specs-ops/` es del framework. Los proyectos existentes lo mueven al actualizar, con confirmación (`docs/UPGRADE_PROMPT.md`). `doc-audit.py` avisa si los historiales o los README están mezclados.
- `docs/REVIEW.md` (sección «Revisión independiente (opcional)»), `docs/MASTER_PROMPT.md` (paso de `/code-simplify`), `project.config.md`, `evals/README.md`, `docs/README.md`, `docs/PLATFORMS.md`, `docs/templates/task.template.md`, `docs/templates/memory.template.md`, `docs/PARALLEL_WORK.md`, `README.md` y `README.en.md`, para documentar lo anterior. `docs/MASTER_PROMPT.md` pasa de 39,8 a unos 43 KB: los apartados 6, 7 y 8 de `<coding_standards>` ocupan una línea cada uno y el detalle está en su documento.
- **Regla de secretos más estricta:** una clave pegada en el chat no se escribe en ningún fichero, tampoco en tests ni ejemplos; en los tests se usa un valor inventado.
- `task.md` y `memory.md` de este repositorio, compactados con la regla de índice y detalle (de 48 a 15 KB al empezar una sesión).

### Fixed
- `release-notes.py --create` daba por hecho un Release que seguía en borrador («ya tiene Release») y salía sin error.
- La plantilla `release.workflow.yml` lee el CHANGELOG de la raíz.
- `scripts/guard.py` ignora el campo `Target` de `edit_file` en Antigravity al quitar secretos de un fichero, y `docs/GUARDRAILS.md` usa ruta relativa a `.agents/` (`../dbv-specs-ops/scripts/guard.py`) en `.agents/hooks.json`.
- `scripts/trap-evals.py` usa UTF-8 explícito en `grade()` en Windows y captura el campo `response` de `agy --output-format json`.

---

## [3.2.0] — 2026-10-29

Una sola guía de conexión de IAs para todas las apps DBV, y los agentes por suscripción probados uno a uno (Claude Code, Codex, Google Antigravity, GitHub Copilot) en `dbv-tauri-starter`. **Retrocompatible:** solo cambian plantillas y documentación del framework; los ficheros del proyecto no se tocan.

### Changed
- **Guía de usuario de IA única para todas las apps DBV** (`docs/templates/IA.template.md` e `IA.en.template.md`). Reescrita a partir de la guía completa de `dbv-tauri-starter`, sin nada propio de ninguna app: IA local (Ollama, LM Studio, servidor propio y cómo averiguar los datos del formulario), nube con clave de API y agentes por suscripción. Termina en la marca `<!-- dbv-ia:fin-guia-comun`: lo de arriba es idéntico en todas las apps y lo genera `scripts/sync-ai.mjs` de `dbv-tauri-starter`; lo de debajo es propio de cada app.
- **La guía, dentro de cada app:** `dbv-tauri-starter` la muestra en una ventana (`src/ai/guide.js`, sin conexión, con botón *Copiar* en cada bloque de órdenes) desde *Conectar una IA*; los botones *Cómo instalarlo* de Antigravity y Copilot saltan a su sección. Sustituye a las ayudas de IA escritas a mano en cada app.
- **Google Antigravity** como agente por suscripción: la CLI `agy` no habla ACP; se conecta con su servidor oficial `agy_acp_server` (registro ACP), con instrucciones de instalación por sistema.
- **Codex**: adaptador `@agentclientprotocol/codex-acp` (el del registro ACP). El antiguo `@zed-industries/codex-acp` se quedó en la 0.16.0 y responde *Internal error* con los modelos actuales.
- **Gemini CLI**: `gemini --acp` (antes `--experimental-acp`).
- **GitHub Copilot**: el comando `copilot` que VS Code pone en el `PATH` es solo un lanzador; sin la CLI detrás, la app muestra Copilot como no instalado y la guía explica cómo instalar la CLI (WinGet, Homebrew o npm).
- **Inicio de sesión ACP** (`authenticate`), **⚙️ modelo y razonamiento** por agente y la regla de no pasar nunca flags desconocidos a un agente, en la guía y en `AI_DESKTOP_ARCHITECTURE.md`. `MASTER_PROMPT.md` (`/ship`) indica que la parte común de `docs/IA.md` no se edita a mano.

---

## [3.1.0] — 2026-10-16

Grafo de fases y Rejection Memory, adaptados de [*Procedural Graphs: Self-Evolving Execution Structures for LLM Agents*](https://arxiv.org/abs/2609.09153) (Lu et al., Google, arXiv:2609.09153). Se adopta lo que funciona sin la infraestructura del paper, se verifica de forma determinista y no se promete ninguna de sus cifras. **Retrocompatible:** la actualización no toca `memory.md` ni los ficheros del proyecto.

### Added
- **`docs/PROCEDURAL_GRAPH.json` — grafo de fases.** El ciclo de `<workflow>` como 16 transiciones `(origen, relación, destino)` entre 10 nodos, con `condition` (la puerta), `guidance` (cómo ejecutar el paso destino) y `pitfalls` (qué evitar). Incluye las vueltas atrás: Plan → Spec, Test → Build, Simplify → Build y Ship → Simplify. Maintain parte del detector (`Start`), no de Ship.
- **`scripts/pg-guide.py`.** Solo librería estándar (Python 3.8+, probado con 3.8.20, 3.11 y 3.13), salida UTF-8 segura en consolas de Windows y conforme a su propio linter.
  - `--validate`: comprueba IDs y tipos de nodo, relaciones, los tres atributos y duplicados, que el nodo inicial no tenga entradas ni el final salidas, que todo nodo sea alcanzable desde `start_node` y que todo nodo llegue a `end_node`.
  - `--node <fase>`: imprime el contexto de una fase (entradas, salidas y horizonte a 2 saltos).
  - `--write-commands` / `--check-commands`: regeneran o verifican el bloque de cada comando.
- **Contexto de fase en `.claude/commands/*.md`.** Cada comando lleva, entre `<!-- pg-guide:begin` y `<!-- pg-guide:end -->`, solo el vecindario de su fase, generado desde el grafo. El texto propio del comando no se toca.
- **Rejection Memory.** Sección `## 🚫 Rejection Memory` en `memory.md` y `docs/templates/memory.template.md` con entradas `REJECTED-NN` (ámbito, intento, motivo y alternativa). Se consulta antes de proponer en `/plan`, `/test`, `/code-simplify` y Maintain, como evidencia y no como orden (`<trust_boundary>`). En proyectos existentes la IA la crea la primera vez que la necesita.
- **`docs/PROCEDURAL_GRAPHS.md`.** Qué se tomó del paper, qué no y por qué, y cómo cambiar el grafo sin romper nada. **`docs/AGENTIC_ENGINEERING.md` §6:** memoria procedimental (taxonomía CoALA).
- **`docs/COMPARISON.md` / `docs/COMPARISON.en.md`:** comparativa técnica bilingüe de `dbv-specs-ops` frente a GitHub Spec Kit, BMAD Method y Kiro, contrastada con sus webs oficiales (15/10/2026) e incluyendo una sección de limitaciones propias (documentación solo para GitHub, no la usa la IA). `README.md` y `README.en.md` incorporan la sección «¿En qué se diferencia de GitHub Spec Kit, BMAD o Kiro?» / «How Does It Differ…» (tabla resumida y enlace a la comparativa completa) y su entrada en el índice.
- **Releases de GitHub desde el CHANGELOG** (`scripts/release-notes.py`, `docs/templates/release.workflow.yml`, `CHANGELOG.en.md`, `.github/workflows/release.yml`): un tag de git no es un Release y `/ship` solo creaba el tag. Ahora `/ship` ofrece, una vez por proyecto, publicar cada versión como Release de GitHub con las notas en inglés primero y el español debajo, de forma automática (workflow al subir el tag) o a mano con `gh`. No instala nada sin el sí del usuario. Releases retroactivos de los tags antiguos con `release-notes.py --all --create`.
- **Comparativa:** filas *Puertas entre fases* y *Memoria de enfoques descartados*, contrastadas con la documentación oficial de Spec Kit, BMAD y Kiro el 16/10/2026; §9 del análisis y una limitación nueva (el grafo es un resumen escrito a mano y su efecto en la calidad no está medido).

### Changed
- **`MASTER_PROMPT.md`:**
  - Cabecera v3.1.0.
  - Bloque `<procedural_graph>`: un puntero breve, no una copia de las transiciones, porque eso inyectaría el grafo completo en cada sesión.
  - Disparadores de Rejection Memory en `/plan`, `/test` y `/code-simplify`.
  - Maintain conserva el final de los logs largos.
  - `/ship` ofrece el paso de Release de GitHub.
- **`scripts/dbv-lint.py`:**
  - Valida el grafo y falla si un comando del framework no coincide con él.
  - Solo avisa si la copia de `.claude/commands/` de la raíz de un proyecto está desactualizada, y no reclama los comandos que el usuario no copió.
  - Sin grafo (framework < 3.1.0) no comprueba nada.
- **`scripts/run-evals.sh`:** resumen `📊 Resultado: P/T pasan (F fallan, I inconclusos)`, comparable entre ejecuciones. Conserva la lista blanca de CLI, el control `INCONCLUSO`, el aviso de `jq` y el fichero temporal con `trap`.
- **`evals/README.md`:** regla de no regresión, es decir, un cambio del prompt, el grafo o los comandos no debe bajar el número de evals que pasan.
- **`docs/MAINTAIN.md`:** preparar el contexto del diagnóstico conservando la cola del log y consultando la Rejection Memory.
- **`README.md` / `README.en.md`:** versión 3.1.0, dos características nuevas, dos filas en la tabla comparativa, pilar 8 en *Origen e Inspiración* y entrada en *Referencias* (enlazando el paper), y ficheros nuevos en la estructura.
- **Índices y actualización:** `docs/README.md` y `docs/UPGRADE_PROMPT.md` (manifiesto v3.1.0 con la excepción de comandos con texto propio en una fila separada, URLs nuevas y `chmod +x` de `pg-guide.py`). `project.config.md` pasa a la versión 3.1.0.

### No adoptado (y por qué)
- **Auto-evolución automática del grafo con puerta `S_val`.**
  - No hay un conjunto de validación: `evals/` tiene un solo eval.
  - Cada ejecución es una llamada no determinista y de pago.
  - `UPGRADE_PROMPT` sobrescribiría el grafo mutado.

  Queda como regla de mantenimiento (no bajar el número de evals que pasan). Ver `REJECTED-05` en `memory.md`.
- **LLM de guía que reescribe el subgrafo en cada paso**, y **las cifras del paper como promesa propia**. Todas sus mejoras usan ese LLM, y el «70,9 % menos de tokens» es solo ALFWorld frente a la guía generativa del grafo completo.
- **Cambios en `docs/ARCHITECTURE.md`.** Es la plantilla del proyecto del usuario: documentar ahí el framework iría contra `<context_management>`.

---

## [3.0.0] — 2026-10-14

Trazabilidad Spec-to-Test, gobernanza determinista y coherencia de rutas. **Retrocompatible:** un proyecto anterior a v3.0.0 se actualiza sin tocar sus especificaciones, su backlog ni su código; los IDs de requisito solo son obligatorios para lo que se escriba a partir de ahora.

### Added
- **`AGENTS.md` — activador del estándar abierto** (Agentic AI Foundation / Linux Foundation; lo leen Codex, Cursor, Copilot, Windsurf, Jules, Zed, Aider y otros). Puntero fino, con las mismas reglas y nota de rutas que `CLAUDE.md`/`GEMINI.md`. Claude Code (≥ 2.1.277) solo lo lee si no hay `CLAUDE.md` (verificado con el CLI real: solo `AGENTS.md` → lo lee; ambos → manda `CLAUDE.md`), por lo que no se carga dos veces; Gemini CLI solo lo lee si se añade a `context.fileName`. El bootstrap y `UPGRADE_PROMPT` nunca sobrescriben un `AGENTS.md` propio del proyecto: solo añaden las líneas de redirección.
- **Trazabilidad Spec-to-Test (`REQ-NN` ↔ `@spec`).** Todo requisito *nuevo o modificado* de `SPECIFICATIONS.md` lleva un ID único e inmutable al inicio de su línea (`REQ-01`, `RNF-01`…; el formato exacto da igual si el prefijo es `REQ`/`RF`/`RNF`). Reglas anti-conflicto: siguiente ID = máximo + 1, nunca se renumera ni se reutiliza (retirado = `~~REQ-07~~`) y cada rama paralela reserva un rango. El código y los tests citan el ID con `@spec REQ-NN` (`/build`, `/test`). Los requisitos sin ID de proyectos anteriores quedan fuera de la regla.
- **`scripts/dbv-lint.py` — linter determinista.** Solo librería estándar (Python 3.8+). Comprueba (1) la regla de un solo `return` por AST, con Guard Clauses iniciales (también tras una asignación o con `elif`) y sin falsos positivos con funciones anidadas o generadores; (2) el Frontmatter YAML de `implementation_plan.md`; (3) la trazabilidad: requisitos sin etiqueta, solo en código (sin test), duplicados y etiquetas a IDs inexistentes. Modos `--changed` (solo lo tocado) y `--staged` (pre-commit) para no inundar de avisos una base de código heredada, `--strict` para CI y `--root`. En un repo git analiza solo lo versionado más lo nuevo no ignorado (respeta el `.gitignore`: entornos virtuales, builds, runtimes empaquetados; sin git poda carpetas conocidas y cualquier venv con `pyvenv.cfg`) — sobre un repo real con 9.299 `.py` pasó de 19 s y 14.580 falsos hallazgos a 2 s y 55 reales. Si `SPECIFICATIONS.md` no usa IDs, la trazabilidad se omite sin avisos.
- **Architect Review con evidencia y confianza.** `<architect_review>` incorpora `<evidence>` (cita de la spec/arquitectura/ruta donde está la fricción) y `<confidence_score edge_cases security concurrency>`; un eje `low` obliga a parar y pedir validación antes de `/build`.
- **Política de compresión de contexto Hot/Warm/Cold** para `memory.md` en `<context_management>` (alineada con la Política de Mantenimiento existente de ~200 líneas).
- **Contratos de subagente (`scope_contract`)** en `docs/PARALLEL_WORK.md`: ficheros permitidos/prohibidos, rango de IDs de requisito y presupuesto de llamadas por sesión paralela.
- **Plantillas limpias `docs/templates/task.template.md` y `memory.template.md`**, usadas por el bootstrap para restablecer `task.md`/`memory.md` cuando contienen el historial del propio framework (con confirmación explícita del usuario).
- **Pregunta #8 del bootstrap y campo `Desktop AI Assistant`** en `project.config.md`; enganche de `/spec` y `/ship` con `AI_DESKTOP_ARCHITECTURE.md`, `AI_SPECIFICATIONS.template.md` e `IA.template.md`; sección «Subsistema de IA Integrada en Cliente (Desktop 3-Tier Engine)» en `ARCHITECTURE.md` y apartado 4.2 en `SPECIFICATIONS.md`.
- **Estándares de Rust/Tauri e IIFE** en `<coding_standards>`: `Result` en comandos `#[tauri::command]`, sin `.unwrap()`/`.expect()` en IPC ni runtime (permitidos en arranque y tests; refuerzo con `clippy::unwrap_used`/`expect_used`) y excepción de frontend sin bundler (IIFE, `withGlobalTauri`).
- **Bloques opcionales de gobernanza en `project.config.md`** (`Fuente de verdad`, `Guardarraíles activos`, `Maintain (Fase 7)`), con los mismos nombres que usan sus guías.
- **`docs/REVIEW.md`:** auditoría de custodia de claves en `keyring`, confinamiento de rutas (`..`), trampas de Tauri v2, aislamiento en `api.js` (`runningInTauri`), etiquetas `@spec` y ejecución de `dbv-lint.py --changed`. **`docs/GUARDRAILS.md`:** hook pre-commit con `dbv-lint.py --staged` (Python), `clippy` (Rust) y la heurística bash solo para JS/TS.
- **Detección de proyectos Tauri y creación de `memory.md`** en `docs/ADOPTION_PROMPT.md` (la adopción ahora genera cuatro ficheros) y asignación de IDs a los requisitos documentados.

### Changed
- **`MASTER_PROMPT.md`:** cabecera v3.0.0; la regla de un solo `return` define con precisión qué es una Guard Clause (la misma definición que verifica el linter); `uv` prioritario en Python (`.venv/` y `venv/` en `.gitignore`); los scripts `start`/`stop` se generan solo para servidores, APIs y servicios residentes (las apps de escritorio, librerías y CLIs documentan sus comandos nativos); `/code-simplify` ejecuta `dbv-lint.py --changed` si hay Python.
- **Bootstrap: detecta un `.git` anidado en `dbv-specs-ops/`** (el framework instalado con `git clone`). Con un repo anidado, el repositorio del proyecto solo registraría una referencia a la carpeta y nunca versionaría `task.md`, `memory.md` ni las specs; el Bootstrap lo explica y pide confirmación para eliminarlo (o lo respeta si el usuario lo quiere como submódulo).
- **Excepción explícita del repo fuente:** si `docs/MASTER_PROMPT.md` está en la raíz del workspace, el bootstrap, el restablecimiento de `task.md`/`memory.md` y el ciclo de fases no se ejecutan sobre el propio framework (formaliza la lección registrada en `memory.md`).
- **Activadores** (`CLAUDE.md`, `GEMINI.md`, `ANTIGRAVITY.md`, `.windsurfrules`, `.github/copilot-instructions.md`): nota de rutas para proyectos con el framework en `dbv-specs-ops/`; `ANTIGRAVITY.md` añade `project.config.md`; los artefactos de planificación de Antigravity van a `dbv-specs-ops/`.
- **`.claude/commands/`:** rutas con prefijo `dbv-specs-ops/`, `memory.md` en `/spec` y referencias a IDs, `@spec` y `dbv-lint.py`.
- **`README.template.md`:** instalación con `uv`, secciones Rust/Tauri v2, árbol con la subcarpeta `dbv-specs-ops/` y enlace a `dbv-specs-ops/CHANGELOG.md`.
- **`README.md` / `README.en.md`:** nueva sección «Empezar en un minuto» al principio, con el mensaje que basta decirle a la IA (*«Quiero crear un proyecto utilizando el framework dbv-specs-ops que puedes encontrar en github.com/davidbuenov»*), una tabla para proyecto nuevo / existente / actualización e instrucciones plegadas para agentes de IA (descarga del `.tar.gz` de GitHub sin historial git —no hay `.git` que borrar, algo que los entornos protegen—, activadores mínimos, Bootstrap, nada destructivo sin confirmar). La instalación paso a paso pasa a ser «Instalación manual», «Incorporar a un proyecto existente» es sección propia y el índice solo enlaza secciones reales.
- **`docs/UPGRADE_PROMPT.md`:** manifiesto v3.0.0, URLs de descarga, nota de rutas y activadores, `memory.md` como fichero protegido, `SPECIFICATIONS.md`/`ARCHITECTURE.md` marcados como plantilla (no se sobrescriben) y la versión actual definida en un único sitio (Fase 1).
- **Higiene del repo:** retirados de git `docs/actualizacion_dbv_specs_ops.md`, `docs/dbv-improvedesign.md` y `linkedin_post.md` (ya integrados en v2.5.0/v2.3.0, sin valor para quien clone el framework; el historial los conserva) y `old/` añadido a `.gitignore`.

### Fixed
- **`docs/UPGRADE_PROMPT.md` (hallado actualizando un proyecto v2.9.0 con descargas reales de GitHub):** la fila de `run-evals.sh`/`evals/` mezclaba la acción obligatoria con un «si el usuario ya añadió evals propios, no los toques» y la IA se saltaba la fila entera, dejando el `run-evals.sh` antiguo. Ahora son dos filas (los scripts del framework se actualizan siempre; solo los `.json` del usuario se respetan). También se explica que, si se copió el repositorio completo, dentro de `dbv-specs-ops/` hay copias inertes de los activadores que se actualizan como cualquier fichero del framework.
- **Enlaces 404 en `README.md` y `README.en.md`:** 25 enlaces por fichero apuntaban a `./dbv-specs-ops/…`, ruta que no existe en este repo; además se retiran dos enlaces a ficheros que no se versionan (`implementation_plan.md`, `walkthrough.md`). Las instrucciones de actualización indican ahora `dbv-specs-ops/docs/UPGRADE_PROMPT.md`.
- **`docs/UPGRADE_PROMPT.md`:** la Fase 4 escribía `Framework Version: 1.4.0` en `project.config.md`; la tabla del v2.9.0 listaba dos veces `AI_DESKTOP_ARCHITECTURE.md` en lugar de `docs/README.md`.
- **`scripts/run-evals.sh`:** resuelve su ruta con `SCRIPT_DIR`/`FRAMEWORK_DIR` (funciona en el repo del framework y desde `dbv-specs-ops/`) y busca `check_target` también dentro de la carpeta del framework; el CLI de IA solo se acepta si es `claude|gemini|copilot|cursor… -p` completo (antes aceptaba sufijos con metacaracteres de shell que acababan en un `eval`); avisa si falta `jq`, usa un fichero temporal propio y marca como `INCONCLUSO` un eval cuyo patrón ya estaba en el fichero antes de ejecutar el CLI (pasaría aunque la IA no hiciera nada; `EVALS_ALLOW_STALE=1` lo ignora). El eval de ejemplo deja de ser vacuo (su patrón `[Oo]lvid` no está en la plantilla). `evals/README.md` documenta el formato real de los evals.
- **Alcance de `docs/GUARDRAILS.md`:** el ejemplo de pre-commit ya no cuenta `return` de Python con `grep` (daba falsos positivos); ahora usa el AST de `dbv-lint.py`.

---

## [2.9.0] — 2026-10-03

Arquitectura canónica de IA generativa para aplicaciones de escritorio (híbrida local / nube con API keys / agentes de suscripción vía ACP), catálogo estándar de requisitos de IA para SDD y plantillas bilingües de documentación para el usuario final, acompañadas de la implementación de referencia completa en `dbv-tauri-starter` v0.2.0. Incluye además correcciones críticas de CI/CD para empaquetado AppImage y Homebrew Cask en escritorio nativo.

### Added
- **`docs/AI_DESKTOP_ARCHITECTURE.md` — Arquitectura canónica de IA de escritorio (3 niveles).**
  Guía técnica exhaustiva que formaliza el patrón híbrido de IA generativa de escritorio:
  1. *Nivel 1 — Modelos locales*: Ollama y LM Studio sobre `localhost`, sin clave ni coste de tokens, con autodetección de puertos y modelos descargados.
  2. *Nivel 2 — Modelos en la nube con API key*: Anthropic, OpenAI, DeepSeek, Google Gemini y OpenRouter. Claves custodiadas exclusivamente en el llavero seguro nativo del sistema operativo (Windows Credential Manager, macOS Keychain, Linux Secret Service/Freedesktop) a través de Rust (`keyring`), nunca en texto plano ni `localStorage`.
  3. *Nivel 3 — Agentes de suscripción vía ACP (Agent Client Protocol)*: aprovecha herramientas CLI ya autenticadas en la máquina (Claude Code, ChatGPT CLI, Gemini CLI) mediante transporte JSON-RPC por `stdin`/`stdout`, permitiendo al usuario final usar su suscripción de pago existente sin incurrir en costes por tokens de API.
  Incluye el ciclo de interacción atómico (propuesta de diffs unificados + revisión humana antes de aplicar), carga perezosa de zero-footprint (el módulo no consume recursos hasta que el usuario lo abre) y gestión de cancelación reactiva vía `AbortController`.
- **`docs/templates/AI_SPECIFICATIONS.template.md`.**
  Plantilla modular de requisitos para proyectos con IA:
  - *RNF-IA.1 a RNF-IA.4*: Custodia segura de credenciales en llavero nativo, modo offline/local garantizado, privacidad estricta y zero-footprint en reposo.
  - *RF-IA-01 a RF-IA-04*: Asistente conversacional con contexto de documento, panel de conexiones con wizard guiado, aplicación atómica de propuestas con diff review y soporte ACP.
- **`docs/templates/IA.template.md` & `docs/templates/IA.en.template.md`.**
  Plantillas bilingües de cara al usuario final para incluir en la ayuda de cualquier aplicación de escritorio, explicando con claridad la diferencia entre suscripciones (ACP), claves API y modelos locales gratuitos, garantizando transparencia sobre privacidad y costes.
- **Implementación de referencia en `dbv-tauri-starter` (v0.2.0).**
  Backend Rust modular (`src-tauri/src/ai/`), frontend vanilla JS (`src/ai/`) y suite de 40 tests unitarios y de integración (incluyendo simulación mock de transporte ACP y streaming SSE).
- **`docs/NATIVE_APPS_RELEASE_CI.md` §6quater — actualizaciones incrementales del AppImage (`.zsync`).**
  `appimagetool -u "gh-releases-zsync|…"` incrusta la información de actualización y genera el
  `.zsync`, que se publica junto al AppImage (AppImageUpdate descarga solo lo que cambia; el test de
  AppImageHub lo pide). Tres trampas comprobadas: sin `zsyncmake` se salta el `.zsync` sin fallar; la
  URL del `.zsync` es el nombre del fichero de salida (hay que usar ya el nombre con puntos de GitHub);
  y con `APPIMAGE_EXTRACT_AND_RUN=1` el AppImage no atiende `--appimage-updateinformation` y arranca
  la app entera (la cadena se lee de `.upd_info` con `objcopy`). La plantilla `release-linux.yml` de
  §9 lo incorpora con las tres verificaciones. Origen: DBV Typst Editor 0.12.0 (RF-84), probado en WSL.
- **`docs/MARKETPLACE_PUBLISHING.md` §1 — AppImageHub** como canal: su bot abre el PR de alta en el
  catálogo sin que se pida y comenta el resultado del test mencionando al autor.

### Fixed
- **`docs/NATIVE_APPS_RELEASE_CI.md` §6quinquies — el Cask de Homebrew y Homebrew 7.** Los bloques
  Ruby `preflight`/`postflight` están obsoletos en taps de terceros y cada usuario ve el aviso al
  instalar o actualizar. Nueva sección: `command_wrapper` para los comandos de consola (sustituye a
  `preflight` + `binary`), `generated_script` y los `preflight_steps` declarativos para lo demás. Trampa
  en Linux: `app_image` ahora **mueve** el AppImage a `~/Applications`, así que un comando que apunte a
  `staged_path` queda roto sin error. El CI del tap debe fallar ante un aviso «deprecated» al instalar
  y comprobar que existe lo que ejecuta el comando. Detectado por un usuario de DBV Typst Editor el
  2026-09-29.
- **`docs/NATIVE_APPS_RELEASE_CI.md` §6ter — el `.AppImage` de Tauri no arrancaba bajo otro usuario.**
  linuxdeploy deja `AppRun.wrapped` en `0770` dentro de un squashfs de root; firejail y el test de
  AppImageHub fallan con `Permission denied`. Nueva sección con el diagnóstico (WSL + `unsquashfs`), y
  la plantilla `release-linux.yml` de §9 añade el paso que extrae, normaliza permisos, reempaqueta con
  `appimagetool`, verifica y sustituye el asset con `--clobber` (con el nombre pasado a puntos, como lo
  guarda GitHub). Detectado en producción en dos apps derivadas el 2026-09-28.

---

## [2.8.0] — 2026-09-01

Integración curada del [AI-Native SDLC Playbook (Anthropic)](https://claude.com/blog/the-ai-native-sdlc-playbook): cierre autónomo del loop, revisión de código por pases con severidad y guardarraíles deterministas — todo agnóstico de proveedor y opcional salvo el gate de revisión que ya existía. Incluye además un fix de usabilidad reportado en el uso real del framework: los comandos de fase (`/build`, etc.) escritos sin texto adicional no se interpretaban de forma fiable.

### Added
- **`docs/MAINTAIN.md` — Fase 7 (opcional, desactivada por defecto).** Cierra el ciclo Spec→Ship sin
  disparo humano: un detector determinista (CI/cron sobre una métrica) invoca a la IA en modo solo lectura
  para diagnosticar una desviación y redactarla como entrada `[Detectado automáticamente]` en
  `SPECIFICATIONS.md`, que reentra el ciclo por `/plan`. Nunca despliega ni hace merge por sí sola.
- **`docs/REVIEW.md`.** Tres pases de revisión con severidad (Bugs / Seguridad / Cumplimiento,
  Crítico/Importante/Nit) enganchados a `/code-simplify`; lo Crítico bloquea `/ship`. El pase Cumplimiento
  audita explícitamente, función por función, los `<coding_standards>` de `MASTER_PROMPT.md` (un solo
  `return` + guard clauses, patrón Result, tipado estricto) — hasta ahora esa regla estaba declarada
  "obligatoria" pero ningún paso de revisión la comprobaba, y en la práctica se seguía viendo código con
  varios `return` dispersos.
- **`docs/GUARDRAILS.md`.** Distingue instrucciones *advisory* (`MASTER_PROMPT.md`) de guardarraíles
  deterministas a nivel de git/CI (pre-commit, branch protection) que se mantienen aunque el modelo olvide
  una regla. Incluye un ejemplo concreto de heurística pre-commit para la regla de un solo `return`.
- **`docs/PARALLEL_WORK.md`.** Formaliza el Modo Orquestador ya existente con mecánica concreta de
  `git worktree` para 2-3 sesiones de IA independientes en paralelo.
- **`docs/SOURCE_OF_TRUTH.md`.** Patrón de convivencia cuando el proyecto ya usa Jira/ServiceNow/etc.
  antes de adoptar dbv-specs-ops.
- **`docs/METRICS.md`.** Indicadores leading/lagging opcionales por fase, legibles solo desde git.
- **`evals/` + `scripts/run-evals.sh`.** Suite de regresión opcional para la propia configuración del
  agente (`MASTER_PROMPT.md`, ficheros de activación) — no valida el código del proyecto, valida que el
  proceso se sigue produciendo igual tras un cambio de configuración.
- **`.claude/commands/{spec,plan,build,test,code-simplify,ship,maintain}.md`.** Comandos nativos de
  Claude Code (con autocompletado) para cada fase del ciclo.

### Fixed
- **Comandos de fase escuetos mal interpretados.** Escribir solo `/build` (sin texto adicional) podía
  responderse como si el código no existiera, obligando a reformular como frase completa. Corregido con una
  regla explícita en `docs/MASTER_PROMPT.md` (`<workflow>`): un comando de fase escueto siempre significa
  "ejecuta ya esa fase", cascadeando automáticamente por las fases previas que falten en vez de rechazar la
  petición; reforzado en Claude Code con comandos nativos reales (`.claude/commands/`).

### Changed
- **`docs/MASTER_PROMPT.md`** — enganches a los 6 documentos nuevos en `<workflow>` (`/plan` Modo
  Orquestador → `PARALLEL_WORK.md`; `/code-simplify` → `REVIEW.md`; `/ship` → gate de hallazgos Crítico;
  Fase 7 documentada al final), `<boundaries>` (→ `GUARDRAILS.md`) y `<context_management>` (→
  `SOURCE_OF_TRUTH.md`).
- **`README.md` dividido en dos ficheros independientes de un solo idioma** — `README.md` (español,
  principal) y `README.en.md` (inglés), en vez de un único fichero bilingüe con secciones EN/ES mezcladas.
  Cada uno incluye: badge de versión, Key Features, Origin & Inspiration (nueva entrada citando el playbook
  de Anthropic), diagrama `mermaid` de flujo actualizado con el nodo opcional de Maintain (Fase 7) y el
  pase de revisión por capas en Simplify, tabla de fases con recuadro de Fase 7 opcional, tabla de ficheros
  de `docs/`, mención de `evals/`/`scripts/`, nota de `.claude/commands/` para usuarios de Claude Code, y un
  enlace cruzado de cambio de idioma en la cabecera de cada fichero.
- **`docs/README.md`** — tabla e índice de flujo con los 6 documentos nuevos.
- **`docs/UPGRADE_PROMPT.md`** — manifest v2.8.0, nuevas URLs de descarga y mensaje de cierre actualizado.

---

## [2.7.0] — 2026-08-28

Consolidación de lecciones, patrones y trampas técnicas contrastadas en múltiples aplicaciones nativas publicadas en tiendas oficiales de distribución (Microsoft Store, Apple App Store, Uptodown, etc.). Todo lo que sigue surge de horas de depuración en entornos reales de producción y pruebas multiplataforma.

### Added
- **`docs/NATIVE_DESKTOP_APPS.md` §7 — Definición de Hecho (DoD) de Experiencia de Escritorio.** Una app
  compilada con Tauri todavía no es una app de escritorio: es una web dentro de un marco. La diferencia son
  siempre los mismos seis detalles (diálogos de archivo nativos, iconografía completa generada desde un
  único `app-icon.svg`, atajos universales que funcionen **también con el foco dentro de un input**, menú
  nativo en macOS, scrollbars tematizadas y layout fluido, tooltips que anuncian los atajos), y se elevan a
  criterios de aceptación en vez de pulido opcional. Incluye dos reglas de verificación: lanzar el
  ejecutable real (no dar por buena una compilación) y mantener la versión sincronizada en `package.json`,
  `tauri.conf.json`, `Cargo.toml` y el "Acerca de" de la UI. **Esta sección se dio por escrita en un ADR de
  proyecto en agosto y nunca llegó al framework** — el mismo fallo de backport que ya se corrigió con el
  menú de macOS.
- **`docs/WEB_TO_DESKTOP_MIGRATION.md` §9 — la ruta con bundler (React/Vue/Svelte + Vite).** El patrón sin
  bundler de `NATIVE_DESKTOP_APPS.md` §3 no aplica ahí, y aparecen tres problemas propios: listeners de
  eventos nativos suscritos en un `useEffect` con dependencias vacías que capturan handlers obsoletos (el
  menú nativo acaba guardando contenido antiguo), el linter recorriendo el JS generado por Cargo dentro de
  `src-tauri/target/`, y código muerto de detección de entorno duplicando la capa de adaptación de §3.1.
- **`docs/NATIVE_APPS_RELEASE_CI.md` §6bis — los inputs de una Action de terceros cambian entre versiones y
  un input inválido no rompe el build.** GitHub Actions solo avisa, así que una opción mal nombrada queda
  sin efecto en silencio. La fuente fiable es el aviso `Unexpected input(s)` del primer run real, que
  enumera los inputs válidos de la versión que de verdad se ejecutó — no la documentación.

### Changed
- **`docs/NATIVE_DESKTOP_APPS.md` §6 — cuatro trampas nuevas** (de 10 a 14): `zoomHotkeysEnabled` viene
  desactivado por defecto en Tauri v2 (`Ctrl`+rueda no hace nada aunque funcione en el navegador); un build
  que dice `Finished` sin haber dicho `Compiling` conserva los assets del frontend anteriores, porque
  `generate_context!` los embebe en tiempo de compilación; `document.title` **no** sirve como sonda para
  saber si el JS se ejecuta (el título de la ventana nativa lo fija `tauri.conf.json`), y la sonda que sí
  funciona es un `window.addEventListener('error', ...)` inline en el `<head>`; y cambiar solo un recurso
  incrustado (un `.ico`) no invalida la caché de Cargo, hace falta `cargo clean -p <crate> --release`.
- **`docs/NATIVE_DESKTOP_APPS.md` §4 punto 4 — quién genera la clave de firma del updater.** El comando
  `tauri signer generate` lo ejecuta el usuario en su propia terminal, nunca la IA, para que la password no
  pase por el contexto ni por los logs del agente; y esa password va a un gestor de contraseñas, nunca a un
  fichero junto a la clave.
- **`docs/MARKETPLACE_PUBLISHING.md` §3 — la carpeta de empaquetado generada se trackea entera.** El
  instinto de gitignorar `src-tauri/gen/windows/` y conservar solo la configuración es justo el error: sus
  assets pueden necesitar corrección manual (el placeholder negro que provocó un rechazo real de Microsoft),
  y gitignorados esa corrección se pierde en silencio y el asset roto vuelve.
- **`docs/NATIVE_APPS_RELEASE_CI.md` §6 — la variante local del fallo de firma.** Encadenar
  `tauri build && <paso siguiente>` hace que el paso siguiente nunca se ejecute en un build sin variables de
  firma, sin ningún error que lo explique porque el instalador sí se generó. Un orquestador `spawnSync` que
  ejecute siempre ambos pasos y combine los códigos de salida es más fiable que `&&`.
- **`docs/WEB_TO_DESKTOP_MIGRATION.md` §8 — checklist de migración** ampliada con la DoD de escritorio, la
  verificación sobre el ejecutable real y la sincronización de versión en los cuatro ficheros.

---

## [2.6.0] — 2026-08-22

### Added
- **Estrategia de Migración de Apps Web Existentes a Escritorio Nativo**:
  - Nueva guía [docs/WEB_TO_DESKTOP_MIGRATION.md](./docs/WEB_TO_DESKTOP_MIGRATION.md), que cubre las decisiones **previas** a `NATIVE_DESKTOP_APPS.md` cuando el código web ya existe y ya tiene usuarios: clasificación en 4 arquetipos (estática pura / SPA con bundler / servidor local ligero / servidor local pesado) como paso 0 que determina coste y estrategia; dirección de la adopción (la plantilla viaja hacia el repo existente, nunca al revés, para no perder historial, issues y URLs); un repo por app frente a monorepo; modo dual escritorio+web como opción por defecto con el patrón de **capa de adaptación única** (`api.js` con detección `window.__TAURI__` y enrutado a `invoke()` o `fetch`) como el único punto donde el coste del modo dual se concentra; regla de decisión **Rust vs sidecar aplicada por función, no por aplicación**; montaje del sidecar (`bundle.externalBin`, cierre explícito del proceso hijo, puerto no cableado, congelado en el runner de CI de cada plataforma); el coste oculto del sidecar de ML sobre el tamaño del instalador con 3 estrategias de provisionamiento; auditoría de licencias copyleft como decisión arquitectónica previa a invertir; orden de migración por **riesgo de tubería** en portfolios de varias apps; y checklist de migración de 12 puntos.
  - `docs/README.md`: índice y diagrama de flujo de documentos actualizados con el nuevo documento, situado **antes** de `NATIVE_DESKTOP_APPS.md` en el flujo.
- **`docs/NATIVE_DESKTOP_APPS.md` §3 — la IIFE es obligatoria en TODOS los ficheros JS propios**, no solo
  el principal, incluidos los "ficheros de utilidades que solo definen funciones": los scripts clásicos
  comparten un único ámbito global, así que dos ficheros que declaren el mismo identificador en su nivel
  superior hacen morir al segundo entero con un `SyntaxError` de **parseo** — y al ser de parseo, ninguna
  línea de ese fichero llega a ejecutarse, ni sus listeners ni sus handlers de error. El síntoma (página
  que renderiza perfecta con la interfaz completamente muerta y sin ningún error visible) cuesta horas si
  no se sabe buscar. Añadida además la técnica de depuración: registrar `window.onerror` /
  `unhandledrejection` en un `<script>` inline sin `defer` en el `<head>`, antes de cualquier script
  externo — un capturador definido dentro del fichero que falla nunca llega a registrarse.
- **`docs/WEB_TO_DESKTOP_MIGRATION.md` — dos gotchas reales contrastados en migraciones completas a producción:**
  - **§1 (Arquetipo A), aviso sobre `frontendDist`:** "apunta a la carpeta y ya" deja de ser cierto si
    `src-tauri/` vive dentro de esa misma carpeta (migración in-place, típico cuando la raíz del repo ya la
    publica GitHub Pages). Tauri embebe entonces recursivamente `src-tauri/target/...`: build roto por lock
    de Cargo, o peor, ventana en negro con `ERR_CONNECTION_REFUSED` sin relación aparente con la causa.
    Documentado el patrón `scripts/sync-frontend.mjs` (copia el frontend a `src-tauri/frontend/` gitignored,
    enganchado a `beforeDevCommand`/`beforeBuildCommand`) como solución.
  - **§3.1, ejemplo de capa de adaptación renombrado de `isTauri` a `runningInTauri`:** con
    `withGlobalTauri: true` (obligatorio para el patrón sin bundler de `NATIVE_DESKTOP_APPS.md` §3), Tauri
    v2 ya declara un global `isTauri` propio; declarar `const isTauri = ...` en un script clásico choca con
    él y mata el fichero entero con el mismo `SyntaxError` de parseo silencioso que ya advierte §3 — solo
    que aquí el segundo declarante es el propio runtime de Tauri, no un fichero propio.
- **Integración de Phase Gates en el Master Prompt**:
  - `docs/MASTER_PROMPT.md`: Bootstrap §7 obliga a resolver las 4 decisiones previas de `WEB_TO_DESKTOP_MIGRATION.md` antes de proponer stack cuando ya existe código web funcionando.
  - `docs/MASTER_PROMPT.md`: Nuevo **Gate de migración web → escritorio** en `/plan` (Paso 3), que exige registrar por escrito arquetipo, repositorio de destino, modo dual vs sustitución y decisión Rust/sidecar por función — más estrategia de provisionamiento y auditoría de licencias si hay sidecar, **antes** de escribir código.
- **Actualización de Índices y Herramientas de Migración**:
  - `README.md`: tablas de documentos (EN y ES) actualizadas.
  - `docs/UPGRADE_PROMPT.md`: Manifest actualizado a v2.6.0.
  - `project.config.md`: Versión incrementada a `2.6.0`.

---

## [2.5.1] — 2026-08-21

### Added
- **`docs/NATIVE_DESKTOP_APPS.md`**:
  - Nueva §6 "Trampas concretas de Tauri v2 — permisos, WebView y threading": 8 gotchas reales de permisos (`core:window:allow-destroy` para `onCloseRequested`, glob de `capabilities.*.windows` para ventanas creadas en tiempo de ejecución), `window.confirm()`/`window.alert()` asíncronos y rotos en `tauri-plugin-dialog` 2.7.2, caché agresiva de WebView2 entre relanzamientos del proceso, reentrancia de `run_on_main_thread()` llamado ya desde el hilo principal, orden no garantizado entre la respuesta de un `invoke()` y un evento de watcher en segundo plano, `label` obligatorio por ventana, y `RunEvent::Opened` para asociación de ficheros en macOS (no vale leer `argv`).
  - Ítem 9 añadido: `core:webview:allow-print` exigido por WKWebView (macOS) para `window.print()`, sin equivalente en WebView2 (Windows) — un permiso probado en una plataforma no cubre necesariamente las otras dos.
  - §5 ampliada con la diferencia de comportamiento de asociación de archivos entre `.deb` (declarativo vía `fileAssociations`, no verificable sin hardware Linux real) y `.AppImage` (portátil por diseño, sin integración automática sin `AppImageLauncher` — limitación del formato, no un bug).
- **`docs/MARKETPLACE_PUBLISHING.md`**:
  - Nueva §6 "NSIS (instalador Windows) — trampas reales de personalización": qué es alcanzable por configuración declarativa (`sidebarImage`/`headerImage`, `installerHooks`, `bundle.publisher`) frente a lo que exige forkear la plantilla `.nsi` completa (texto de páginas, checkboxes de componentes propios), `XPStyle` para temas activos de Windows, `fileAssociations` sin opt-in nativo, falta de `SHChangeNotify` tras registrar la asociación, ProgId huérfano entre versiones, y caché de build que no reincrusta un icono regenerado.
  - Nueva §7 "MSIX / identidad de paquete para tiendas": coincidencia obligatoria entre el nombre de binario compilado y el nombre visible del manifiesto, y reserva de nombres técnicos adicionales en la consola de la tienda cuando difieren del nombre comercial.
- **`docs/NATIVE_APPS_RELEASE_CI.md`**:
  - Nueva sección con plantillas completas y copiables de workflow de GitHub Actions (`release-windows.yml`, `release-linux.yml`, `release-macos.yml`) validadas contra ejecuciones reales — no solo fragmentos sueltos como en versiones anteriores del documento.
- **Actualización de Herramientas de Migración**:
  - `docs/UPGRADE_PROMPT.md`: Manifest actualizado a v2.5.1.
  - `project.config.md`: Versión incrementada a `2.5.1`.

---

## [2.5.0] — 2026-08-13

### Added
- **Soporte Nativo para Aplicaciones de Escritorio Compiladas (Rust + Tauri v2)**:
  - Nueva guía técnica y de arquitectura [docs/NATIVE_DESKTOP_APPS.md](file:///d:/Programacion/github-davidbuenov/dbv-specs-ops/docs/NATIVE_DESKTOP_APPS.md) con Tauri v2 como stack de referencia, arquitectura Core Rust vs Frontend Web, patrón "sin bundler" y 8 lecciones de diseño transferibles (sanitización en capa final, file watching por directorio, instancia única multi-ventana, par de claves de auto-actualizador, comprobación no bloqueante en arranque, desactivación de updater en ejecuciones desde tienda/`WindowsApps`, i18n ligero y persistencia JSON).
- **Patrones de CI/CD Multiplataforma para Binarios Nativos (GitHub Actions)**:
  - Nueva guía técnica [docs/NATIVE_APPS_RELEASE_CI.md](file:///d:/Programacion/github-davidbuenov/dbv-specs-ops/docs/NATIVE_APPS_RELEASE_CI.md) con patrones para compilar en runners específicos por SO (`ubuntu-*`, `macos-*`, `windows-*`), patrón de Releases como borrador acumulativo (`releaseDraft: true`), lectura de versión desde config JSON, permisos explícitos de `GITHUB_TOKEN` (`contents: write`), resolución del runner Apple Silicon (`aarch64`) vs. target `universal-apple-darwin` y gestión de artefactos sin firma como deuda técnica consciente.
- **Guía y Checklist para Publicación en Marketplaces**:
  - Nueva guía operativa [docs/MARKETPLACE_PUBLISHING.md](file:///d:/Programacion/github-davidbuenov/dbv-specs-ops/docs/MARKETPLACE_PUBLISHING.md) con comparativa de canales de distribución (Self-hosted vs. Tienda curada con auto-firma MSIX en Microsoft Store vs. Firma Authenticode/Apple vs. Catálogos de terceros como Uptodown), auditoría de empaquetadores de terceros, checklist pre-certificación contra placeholders silenciosos de color sólido y formularios por tienda.
- **Integración de Phase Gates en el Master Prompt**:
  - `docs/MASTER_PROMPT.md`: Añadida la 4ª opción de stack en Bootstrap §7 (Rust + Tauri v2).
  - `docs/MASTER_PROMPT.md`: Añadido Phase Gate de app nativa compilada en `/plan` (Paso 3) para exigir la definición de la matriz de CI multiplataforma.
  - `docs/MASTER_PROMPT.md`: Añadido Phase Gate de publicación en marketplace en `/ship` (Paso 6) para exigir la ejecución del checklist de `MARKETPLACE_PUBLISHING.md` antes de cerrar la entrega.
- **Actualización de Índices y Herramientas de Migración**:
  - `docs/README.md` y `README.md`: Tablas e índices de documentación actualizados en español e inglés con las 3 nuevas guías condicionales.
  - `docs/UPGRADE_PROMPT.md`: Manifest actualizado a v2.5.0.
  - `project.config.md`: Versión incrementada a `2.5.0`.

### Added
- **Soporte Nativo de Agent Plugins 1.0.0**:
  - Integración completa del estándar universal **Agent Plugins 1.0.0** (Google, Amazon, Microsoft, OpenAI, Vercel) para empaquetar Agent Skills y servidores MCP.
  - Nueva guía técnica detallada [docs/AGENT_PLUGINS.md](file:///d:/Programacion/github-davidbuenov/dbv-specs-ops/docs/AGENT_PLUGINS.md) que explica el diseño, manifiestos (`plugin.json`), transporte (`mcp.json`), aislamiento y autodescubrimiento.
  - Actualización del checklist de `Agent Readiness` en la fase `/spec` para recomendar y estructurar la interfaz externa de descubrimiento web bajo el directorio estandarizado `.well-known/agent-plugin/`.
  - Integración de directivas en `/test` para validar sintáctica y semánticamente que `plugin.json` y `mcp.json` cumplan estrictamente sus respectivos esquemas oficiales y reglas de portabilidad (uso de `${PLUGIN_ROOT}` y `${PLUGIN_DATA}`).
- **Asistente de Migración Activa en Upgrade Prompt**:
  - Incorporada una fase opcional en [docs/UPGRADE_PROMPT.md](file:///d:/Programacion/github-davidbuenov/dbv-specs-ops/docs/UPGRADE_PROMPT.md) que escanea el proyecto en busca de skills (`agent-skills/` o locales sueltas) o tarjetas (`agent.json`/`mcp.json`) antiguas y ofrece migrarlas automáticamente al estándar unificado de Agent Plugins, asegurando portabilidad de rutas MCP.
- **Actualización de Plantillas**:
  - `docs/SPECIFICATIONS.md`: Checklist de Agent Readiness v2.4.0 actualizado para usar Agent Plugins.
  - `docs/ARCHITECTURE.md`: Sección de Arnés del Agente alineada a la especificación de Agent Plugins.
  - `project.config.md`: Versión de framework actualizada a `2.4.0`.
  - `README.md`: Documentadas las aportaciones de la v2.4.0 y añadidas referencias al estándar Agent Plugins en español e inglés.

---

## [2.3.0] — 2026-07-29

### Added
- **Soporte para Enriquecimiento y Auditoría de Diseño (Design Enrichment)**:
  - Nueva guía técnica [docs/DESIGN_ENRICHMENT.md](file:///d:/Programacion/github-davidbuenov/dbv-specs-ops/docs/DESIGN_ENRICHMENT.md) detallando el flujo de trabajo con las herramientas de diseño **Impeccable** y **SkillUI**.
  - Paso de decisión interactivo en `/spec` para ofrecer la instalación acotada de Impeccable (filtrando proveedores activos) y extracción de tokens con SkillUI.
  - Gestión automatizada y sincronización del archivo `DESIGN.md` en la raíz del proyecto durante la fase `/ship`, manteniendo la fuente de verdad aislada en `dbv-specs-ops/docs/DESIGN.md`.
  - Integración de directivas en `/test` para recomendar auditorías de diseño con `/impeccable critique` (para verificar contraste WCAG AA, heurísticas y usabilidad).
  - Integración de directivas en `/code-simplify` para sugerir comandos de pulido visual y robustez de UI con `/impeccable polish` e `/impeccable harden`.
  - Referencias cruzadas en `docs/SPECIFICATIONS.md` y soporte en `docs/UPGRADE_PROMPT.md` para migrar de forma automática a v2.3.0.

---

## [2.2.0] — 2026-07-26

### Added
- **Soporte de instalación y empaquetado para proyectos de Python y Node.js**:
  - **Python (pip)**: El ciclo de vida en la fase `/build` genera automáticamente un archivo `pyproject.toml` (cumpliendo PEP 621) o `setup.py` mínimo para permitir la instalación del proyecto del usuario localmente (`pip install .` o `pip install -e .`).
  - **Node.js (npm)**: El ciclo de vida en la fase `/build` genera un archivo `package.json` funcional con scripts de inicio (`start`) y pruebas (`test`) para permitir `npm install`.
- **Plantilla de README (`README.template.md`) renovada**:
  - Sección `Installation` mejorada que divide la instalación local del proyecto (tanto de Python como de Node.js) y la instalación desde un repositorio git remoto (`pip install git+https://...` y `npm install git+https://...`).
  - Nueva sección `Publishing` que guía paso a paso sobre cómo publicar los paquetes en registros oficiales (PyPI con `twine` y npm registry con `npm publish`).
- **Empotrado de directrices de buenas prácticas de código**: Para garantizar su cumplimiento incluso en entornos offline o aislados, se integraron las reglas clave de `ai-coding-best-practices` (UN SOLO return + Guard Clauses, Result Pattern, Tipado Estricto, Validación en Fronteras y Excepciones Específicas) directamente en `<coding_standards>`.
- **Recomendaciones de tecnologías por defecto en bootstrap**: Se añadió un paso en la Fase 0 (Bootstrap) para proponer stacks estándar profesionales preseleccionados por el framework (FastAPI en Python, Express/TypeScript en Node, React/Tailwind, PostgreSQL/SQLite y uv/pnpm) si el usuario no tiene preferencia.
- **Reglas de modularidad en Frontend**: Añadidas directivas obligatorias para impedir que la IA vuelque todo el código de React en un solo fichero `App.js`/`App.tsx`, exigiéndole estructurar componentes de única responsabilidad en subcarpetas (`components`, `hooks`, etc.).

### Changed
- **Unificación del método de instalación (Solo Subcarpeta)**:
  - Se eliminan las opciones A y B de instalación/adopción en la documentación de `README.md`. A partir de ahora, el framework se integra siempre dentro de un subdirectorio dedicado `dbv-specs-ops/` para evitar colisiones y mantener limpia la raíz del proyecto.
  - Se detallan las instrucciones y el contenido exacto de los archivos de activación en la raíz (`CLAUDE.md`, `.github/copilot-instructions.md`, `.windsurfrules`, `GEMINI.md`) para forzar a los asistentes de IA a leer la configuración del subdirectorio.
- **Diferenciación estricta de contexto en `docs/MASTER_PROMPT.md` y `docs/ADOPTION_PROMPT.md`**:
  - Se han añadido directivas explícitamente claras en el prompt para obligar a los agentes de IA a que todas las especificaciones, arquitectura, backlog de tareas y READMEs que generen hagan referencia **exclusivamente a la aplicación del usuario** y nunca detallen la estructura interna, fases o tecnologías del propio framework de `dbv-specs-ops`.

## [2.1.0] — 2026-06-17

### Added
- **Integración de Agent Readiness (Preparación para Agentes)**: Soporte nativo en el framework para proyectos web y APIs públicas. El ciclo de desarrollo ahora guía de forma guiada la creación de:
  - `robots.txt` con directiva de exclusión y Content-Signals (`ai-train=no, search=yes, ai-input=yes`).
  - Mapa de navegación semántica (`llms.txt` y `auth.md` para flujos de registro anónimo/OAuth).
  - Metadatos de descubrimiento OIDC/OAuth y firmas en `.well-known/` (`api-catalog`, `oauth-protected-resource`, `oauth-authorization-server` e `http-message-signatures-directory`).
  - Tarjetas de bot y servidor MCP (`agent.json` y `mcp.json`).
  - Estructura y repositorio de habilidades (`agent-skills/` con su índice `index.json` y guías `SKILL.md`).
  - Mecanismos de negociación de contenido Markdown (`Accept: text/markdown`) y cabeceras `Link` HTTP.
- **Actualización de Plantillas**:
  - `project.config.md`: Campo de configuración `Agent Readiness (Web)` añadido a la identidad de proyecto.
  - `docs/SPECIFICATIONS.md`: Checklist integrado en la sección de propuesta técnica y nuevo riesgo de consumo de contexto.
  - `docs/ARCHITECTURE.md`: Sección de Interfaz Externa para Agentes en el Arnés del Agente.
- **Actualización del Ciclo de Vida (`MASTER_PROMPT.md`)**:
  - Fase `/spec` evalúa viabilidad de Agent Readiness.
  - Fase `/build` guía la creación estructurada de ficheros.
  - Fase `/ship` verifica cabeceras Link inyectadas.

### Changed
- **`README.md`**: Añadido apartado inicial con la descripción detallada y diferencial de las características principales del framework en inglés y español.

### Fixed
- **`README.md`**: Corregida la contradicción en el Quickstart donde se sugería el comando `/plan` como primer mensaje en vez de `/spec` (que inicia el ciclo SDD de forma correcta).

---

## [2.0.0] — 2026-06-15

### Added
- **Ingeniería Agéntica (Agentic Engineering)**: Integración completa de los conceptos del libro blanco de Google *"The New SDLC With Vibe Coding"*.
- **Modos de Trabajo Implícitos**: Clasificación automática e invisible entre modo *Conductor* (IDE interactivo de loops cortos) y modo *Orquestador* (ejecución asíncrona de fondo) durante la fase `/plan`.
- **Evals Unificados en `/test`**: La fase `/test` ahora cubre tanto tests deterministas clásicos como Evals probabilísticos (rúbricas de output, trayectoria y verificación de alucinaciones).
- **Auditoría de Seguridad en `/code-simplify`**: Fase obligatoria de revisión del código generado por IA para prevenir dependencias falsas (slopsquatting), inyección de secretos e inputs vulnerables.
- **Agent Harness (Arnés del Agente)**: Transición de la antigua sección de MCP a una especificación de arnés en `docs/ARCHITECTURE.md` (definiendo contexto estático vs dinámico, sandboxing y hooks de seguridad).
- **Guía de Fundamento**: Nuevo documento [docs/AGENTIC_ENGINEERING.md](file:///d:/Programacion/github-davidbuenov/dbv-specs-ops/docs/AGENTIC_ENGINEERING.md) detallando el razonamiento teórico detrás de v2.0.0.
- **Model Routing Guidelines**: Directivas de asignación óptima de modelos de IA en `project.config.md` para reducir el coste operativo (OpEx/Token Burn).
- **Sugerencia Activa de MCPs y Skills**: Mandato en `/spec` y `/plan` para proponer la creación de servidores MCP y habilidades dinámicas locales en los proyectos.
- **Upgrade Prompt Actualizado**: Se actualizó [docs/UPGRADE_PROMPT.md](file:///d:/Programacion/github-davidbuenov/dbv-specs-ops/docs/UPGRADE_PROMPT.md) para incluir la versión `2.0.0` y permitir que los proyectos existentes se actualicen automáticamente sin quedar bloqueados en la versión v1.5.0.

---

## [1.5.2] — 2026-05-12

### Added
- **Trust Boundary (`<trust_boundary>`):** Nueva sección en `MASTER_PROMPT.md` que declara explícitamente la separación entre directivas válidas (etiquetas XML del prompt) y datos del proyecto (`SPECIFICATIONS.md`, `task.md`, `memory.md`). Previene la ejecución silenciosa de texto imperativo inyectado en ficheros de datos.
- **Memory Triggers Granulares:** En `/plan`, si el Adversarial Review acepta un riesgo conscientemente, debe registrarse en `memory.md` de inmediato. En `/build`, si se contradice `ARCHITECTURE.md`. En `/test`, si un test invalida un supuesto de `SPECIFICATIONS.md`. No es necesario esperar a `/ship`.
- **Política de Mantenimiento en `memory.md`:** Nueva sección `🧹 Política de Mantenimiento` con el objetivo de mantener el fichero por debajo de 200 líneas activas, instrucciones de consolidación y uso de `memory.archive.md`.

### Fixed
- **Adversarial Review anti-plantilla:** El bloque `<adversary>` ahora debe citar al menos un sustantivo concreto presente en `docs/SPECIFICATIONS.md`. Se eliminan respuestas genéricas del tipo «¿qué pasa si falla la red?».
- **Bootstrap sin auto-ejecución de git:** El flujo de bootstrap ya no ejecuta `git init` automáticamente. Muestra el comando y solicita confirmación explícita del usuario.
- **Frontera memory/task clarificada:** `memory.md` ahora distingue explícitamente que `task.md` es operativo (paso exacto siguiente) y `memory.md` es temático (contexto cualitativo, área del producto en foco).

---

## [1.5.1] — 2026-05-12

### Fixed
- **Inconsistencia documental EN en `README.md`:** La sección "Adopting an Existing Project" describía el flujo de entrevista antiguo ("6 questions, one at a time"). Actualizado al nuevo flujo de borrador con asunciones marcadas.
- **Inconsistencia en `project.config.md`:** El callout de descripción del archivo decía "the AI will ask 3 quick questions". Actualizado para reflejar el flujo real (borrador completo con `[ASSUMPTION: ...]`).
- **Ficheros de evaluación interna en `.gitignore`:** Añadidos `docs/EvaluacionChatGPT.md`, `docs/EvaluacionCopilot.md` y `docs/EvaluaciondeClaude.md` al `.gitignore` para que no se versionen.

---

## [1.5.0] — 2026-05-12

### Added
- **Enforcement Layer (Hard-Law):** Transición de metodologías sugeridas a contratos estrictos.
- **Phase Gates en`/plan`**: `implementation_plan.md` ahora exige OBLIGATORIAMENTE un Frontmatter YAML definiendo dependencias, riesgos y estrategia de rollback.
- **Memory Gate en `/ship`**: Añadido paso obligatorio de impresión de `<memory_update_proposal>` XML antes de cerrar tareas, forzando la persistencia de contexto cualitativo en `memory.md`.
- **Adversarial Review (`/plan`)**: Implementado un debate interno forzado (`<builder>` vs `<adversary>`) en formato XML para evaluar casos límite antes de que la IA desglose tareas.

### Fixed
- **Redundancia Cognitiva:** Refactorización DRY extrema en los adaptadores (`CLAUDE.md`, `GEMINI.md`, `.windsurfrules`, `.github/copilot-instructions.md`, `ANTIGRAVITY.md`). Se han eliminado las reglas duplicadas sobre estado del proyecto, ciclo de vida y bootstrap. Ahora actúan como punteros ligeros hacia `docs/MASTER_PROMPT.md` para reducir carga cognitiva en el LLM.
- **Fricción en Entrevista Inicial:** El proceso de `bootstrap` y adopción (`MASTER_PROMPT.md`, `ADOPTION_PROMPT.md`) ya no hace preguntas una a una de forma tediosa. Ahora la IA propone un borrador completo con asunciones marcadas (`[ASSUMPTION: ...]`) que el usuario valida o corrige en un solo paso.
- **Limpieza de template:** `task.md` restaurado a un estado limpio de plantilla (antes arrastraba meta-historia del framework).
- **Consistencia:** Añadido `memory.md` a las tablas de lectura inicial de todos los adaptadores.
- **Prevención de ruido:** Añadidas instrucciones explícitas en `memory.md` para que la IA borre los ejemplos al crear contenido real.
- Corrección del encabezado de `MASTER_PROMPT.md` para reflejar la versión actual.

---

## [1.4.0] — 2026-05-12

### Added
- **`memory.md`** — nuevo archivo estándar para separar el contexto cualitativo (decisiones técnicas, lecciones aprendidas, mapa de relaciones) del progreso cuantitativo (`task.md`), previniendo la deriva arquitectónica y pérdida de contexto en la IA.
- **Architect Review en fase `/plan`** — al invocar `/plan`, la IA ahora hace una validación previa asumiendo el rol de Software Architect para detectar *edge cases* y vulnerabilidades lógicas antes de desglosar tareas.

### Changed
- **XML Prompts** — `docs/MASTER_PROMPT.md`, `docs/ADOPTION_PROMPT.md` y `docs/UPGRADE_PROMPT.md` han sido completamente reescritos utilizando etiquetas XML semánticas (`<workflow>`, `<boundaries>`, etc.) para mejorar la obediencia en modelos como Claude 3.5, Gemini 1.5 y GPT-4o.
- **`README.md`** — actualizado para incluir `memory.md` en la estructura de archivos e incluir el *Architect Review* en la definición de la fase `/plan`.
- **`GEMINI.md`** — actualizado para incluir la lectura de `memory.md` al inicio de la sesión.
- **`.gitignore`** — actualiza para incluir la ignorancia de `implementation_plan.md` y `walkthrough.md`.

---

## [1.3.0] — 2026-05-05

### Added
- **`docs/DESIGN.md`** — plantilla de sistema de diseño visual (design tokens YAML + prosa) siguiendo el estándar [design.md de Google Labs](https://github.com/google-labs-code/design.md). Incluye soporte nativo de **Dark Mode** como aportación propia al estándar.
- **`docs/UPGRADE_PROMPT.md`** — agente de actualización del framework: detecta la versión actual del proyecto, calcula el delta de cambios, descarga los ficheros de framework desde GitHub (con fallback manual si no hay red) y nunca toca los ficheros de proyecto.
- **`framework_version`** en `project.config.md` — nuevo campo para rastrear con qué versión del framework fue inicializado o actualizado el proyecto por última vez.

### Changed
- **`GEMINI.md`, `CLAUDE.md`, `ANTIGRAVITY.md`, `.windsurfrules`, `.github/copilot-instructions.md`** — todos actualizados para leer `docs/DESIGN.md` al inicio de sesión (si existe) y mencionar el sistema de diseño en la sección de adaptación.
- **`docs/MASTER_PROMPT.md`** — fase `/spec` actualizada: si el proyecto tiene UI y `docs/DESIGN.md` no existe, crearlo en esta fase.
- **`docs/SPECIFICATIONS.md`** — sección 4 enlaza a `docs/DESIGN.md` cuando el proyecto tiene interfaz de usuario.
- **`README.md`** — nuevas secciones "Upgrading an Existing Project" (EN) y "Actualizar el Framework" (ES) con flujo de descarga única de `UPGRADE_PROMPT.md`. Secciones de estructura de ficheros, origen e inspiración, adopción y referencias actualizadas en ambos idiomas.
- **`docs/README.md`** — `DESIGN.md` y `UPGRADE_PROMPT.md` añadidos al índice y al diagrama de flujo de documentos.

## [1.2.1] — 2026-04-30

### Added
- **`README.template.md`** — base skeleton for user projects.
- **Bootstrap Language question** — a 5th question added to the initial interview to choose the project's documentation language (ES, EN, or Bilingual).
- **Project README auto-generation** — the AI now generates a customized `README.md` for the user project using the template and then deletes the `.template` file.
- **Reference Section for Phases** — detailed table in the main README explaining the 6 development phases (/spec, /plan, /build, /test, /code-simplify, /ship) and their trigger commands.

---

## [1.2.0] — 2026-04-30

### Added
- **`project.config.md`** — new root file for project identity: name, author/company, license and file header templates for all languages (JS, Python, HTML, CSS, Java, C#, Go).
- **Bootstrap interview** — at session start, the AI detects placeholders in `project.config.md` and asks 4 questions one by one before the Engineering Interview:
  1. Project name
  2. Author / company (+ optional URL)
  3. License (MIT by default)
  4. Git version control (⭐ HIGHLY RECOMMENDED, enabled by default)
- **File headers** — every new source file must include a copyright header adapted to the language. The `dbv-specs-ops` credit line is mandatory in all headers.
- **`LICENSE` auto-generation** — the AI generates the `LICENSE` file after the bootstrap interview based on the chosen license.
- **Git integration** — if the user accepts Git in bootstrap: `git init`, `.gitignore` generation (stack-aware), and first commit (`chore: project initialized with dbv-specs-ops`). On each `/ship`: Conventional Commits message, version tag, and push suggestion (not auto-executed).
- **`CHANGELOG.md` auto-management** — the AI accumulates entries in `[Unreleased]` during `/build` and `/test`, and publishes them under a new versioned section on each `/ship`.
- **Semantic versioning on `/ship`** — the AI presents a clear 4-option menu: Patch / Minor ✅ / Major / No change.
- **Multiplatform startup scripts on `/ship`** — always generates `start.cmd` + `stop.cmd` (Windows) and `start.sh` + `stop.sh` (macOS/Linux), with automatic `venv` activation for Python projects.
- **Python `venv`** — Python projects always get a local virtual environment (`venv/`) created before installing dependencies in `/build`.

### Changed
- **Quick Start (EN + ES)** completely rewritten: per-platform table with exact first message to type (`/plan`), explicit Antigravity guidance, clear new vs. existing project paths.
- **Step 1** clarified: two safe options (GitHub Template button and Download ZIP), with explicit warning not to clone directly.
- **`GEMINI.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `.windsurfrules`** — all updated with `project.config.md` in the startup reading list and two-step state detection (bootstrap check → specs check).
- **`MASTER_PROMPT.md`** — bootstrap section, `/build` CHANGELOG rule, `/test` CHANGELOG rule, and full `/ship` protocol added.
- **README file structure tables (EN + ES)** — `project.config.md` and `CHANGELOG.md` added to the root table.

---

## [1.1.0] — 2026-04-26

### Added
- **Bilingual README** (English / Spanish) with full Table of Contents and HTML anchors for navigation.
- **`ANTIGRAVITY.md`** — dedicated setup file for Antigravity (VS Code · Google DeepMind): Planning Mode artifacts, Knowledge Items, and Context Snapshot instructions.
- **Windsurf support** — `.windsurfrules` file for automatic context loading in Windsurf.
- **Visual Workflow diagram** (Mermaid) added to README.
- **`docs/ADOPTION_PROMPT.md`** — flow for adopting SDD in existing projects without specs.
- **`docs/README.md`** — index of all files in the `/docs` folder.

### Changed
- Core documentation files renamed to English for universal AI compatibility: `ESPECIFICACIONES.md` → `SPECIFICATIONS.md`, `ARQUITECTURA.md` → `ARCHITECTURE.md`.
- Artifact names standardized: `task.md`, `implementation_plan.md`, `walkthrough.md` — compatible with Antigravity's native Planning Mode.
- `GEMINI.md` updated with Antigravity-specific behavior section (Planning Mode + Knowledge Items).
- Credit line for David Bueno Vallejo added consistently across all platform files.

---

## [1.0.0] — 2026-04-15

Initial public release of the **dbv-specs-ops** SDD framework.

### Added
- **`docs/MASTER_PROMPT.md`** — the brain of the system: Senior Engineer rules, Spec→Plan→Build→Test→Simplify→Ship cycle, development standards and boundaries.
- **`docs/SPECIFICATIONS.md`** — template for project requirements: context, objectives, users, features, out-of-scope, risks and open questions.
- **`docs/ARCHITECTURE.md`** — template for technical decisions: stack, directory structure, key decisions, integrations and MCP section.
- **`task.md`** — logbook template with backlog, in-progress tracking and Context Snapshot for session continuity.
- **`CLAUDE.md`** — automatic context loading for Claude Code, Claude Desktop and Cursor.
- **`GEMINI.md`** — automatic context loading for Gemini CLI and Antigravity.
- **`.github/copilot-instructions.md`** — automatic context loading for GitHub Copilot.
- **`project.config.md`** placeholder for project identity.
- **`README.md`** — project documentation with origin, workflow and usage instructions.
- **`LICENSE`** — MIT License.

---

## How to read this file

- **Added** — new features or files.
- **Changed** — changes to existing functionality or documentation.
- **Deprecated** — features that will be removed in a future release.
- **Removed** — features removed in this release.
- **Fixed** — bug fixes.
- **Security** — security vulnerability fixes.

---

[Sin publicar]: https://github.com/davidbuenov/dbv-specs-ops/compare/v3.5.0...HEAD
[3.5.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v3.4.0...v3.5.0
[3.4.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v3.3.1...v3.4.0
[3.3.1]: https://github.com/davidbuenov/dbv-specs-ops/compare/v3.3.0...v3.3.1
[3.3.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v3.2.0...v3.3.0
[3.2.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v3.1.0...v3.2.0
[3.1.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v3.0.0...v3.1.0
[3.0.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.9.0...v3.0.0
[2.9.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.8.0...v2.9.0
[2.8.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.7.0...v2.8.0
[2.7.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.6.0...v2.7.0
[2.6.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.5.1...v2.6.0
[2.5.1]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.5.0...v2.5.1
[2.5.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.4.0...v2.5.0
[2.4.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.5.2...v2.0.0
[1.5.2]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.5.1...v1.5.2
[1.5.1]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/davidbuenov/dbv-specs-ops/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/davidbuenov/dbv-specs-ops/releases/tag/v1.0.0
