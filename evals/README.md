# 🧪 evals/ — Regresión de la Configuración del Agente

## Por qué

`/dbv-test` (fase 4) valida el **código**. Esta carpeta valida la **configuración que dirige a la IA** (`MASTER_PROMPT.md`, `CLAUDE.md`/`GEMINI.md`/etc., cualquier skill o plantilla de subtarea). Cuando cambias esos ficheros, quieres saber si el asistente sigue haciendo el trabajo al mismo nivel — igual que un cambio de código necesita sus tests.

## Cuándo correr la suite

- En cada cambio a `docs/MASTER_PROMPT.md`, al grafo de fases (`docs/PROCEDURAL_GRAPH.json`), a los comandos de `.claude/commands/` o a los ficheros de activación (`CLAUDE.md`, `GEMINI.md`, `.windsurfrules`, etc.).
- Opcionalmente, en un cron/schedule (semanal) para detectar deriva si cambias de modelo o de versión de la IA.

## Formato de un eval

Cada eval es un fichero `.json` con un prompt real y el criterio de aceptación — no depende de qué IA lo ejecute:

```json
{
  "name": "spec-genera-criterios-aceptacion",
  "phase": "spec",
  "prompt": "Ejecuta la fase spec para: 'Los usuarios olvidan tareas importantes'. Debe generar o actualizar docs/SPECIFICATIONS.md con Problema, Objetivo y al menos 2 criterios de aceptacion.",
  "check_type": "grep",
  "check_target": "docs/SPECIFICATIONS.md",
  "check_pattern": "Problema|Objetivo|Criterios"
}
```

`check_target` se busca tal cual y, si no existe, dentro de la carpeta del framework (`dbv-specs-ops/`); `check_pattern` es una expresión regular para `grep -E`.

**El patrón debe ser algo que la IA produzca y que NO esté ya en el fichero antes de ejecutar** (p. ej. una palabra del prompt, no un título de la plantilla). Si el patrón ya está, el runner marca el eval como `INCONCLUSO` (cuenta como fallo) y no ejecuta el CLI, porque pasaría aunque la IA no hiciera nada. Tras una ejecución correcta el fichero conserva el resultado: restáuralo (o usa una copia limpia del proyecto) antes de repetir la suite, o ejecuta con `EVALS_ALLOW_STALE=1` para ignorar el control.

## Cómo se construye la suite

1. Recoge 15-30 tareas reales ya resueltas por el framework (una por fase es un buen mínimo: spec, plan, build, test, simplify, ship, maintain).
2. Cada incidente real que se corrija (ver `docs/MAINTAIN.md`) añade un eval nuevo — así la suite crece con la experiencia del proyecto, no se diseña de una vez.
3. Los evals viven en `evals/*.json`; el script `scripts/run-evals.sh` los ejecuta contra el CLI que declares en `project.config.md`.

## Cómo ejecutarla

Desde la raíz del proyecto, con el runner portable (solo Python 3.8+; funciona igual en Windows, macOS y Linux, sin `bash` ni `jq`):

```bash
python dbv-specs-ops/scripts/run-evals.py
```

Opciones: `--timeout SEGUNDOS` (por defecto 900 por eval, para que un CLI que se quede esperando no bloquee la suite) y `--allow-stale` (equivale a `EVALS_ALLOW_STALE=1`). El runner lanza el CLI **sin shell**, así que un valor con metacaracteres no se interpreta.

El script original, `scripts/run-evals.sh`, sigue disponible (requiere `bash` y [`jq`](https://jqlang.github.io/jq/)) y se comporta igual:

```bash
bash dbv-specs-ops/scripts/run-evals.sh
```

El CLI se toma de `AI_CLI` (variable de entorno) o de la línea `CLI no interactivo: claude -p` de `project.config.md` (bloque *Maintain*).

> **Permisos de escritura:** en modo no interactivo (`-p`) el CLI no puede pedir confirmación, así que solo escribirá `SPECIFICATIONS.md` si el proyecto ya lo permite (p. ej. `permissions.allow` con `Write` y `Edit` en `.claude/settings.json` y el proyecto marcado como de confianza). Si no, ejecuta la suite con el permiso explícito: `AI_CLI="claude -p --permission-mode acceptEdits" bash dbv-specs-ops/scripts/run-evals.sh`. Sin escritura todos los evals fallarían, y por un motivo ajeno al framework. Del fichero `project.config.md` solo se aceptan `claude`, `gemini`, `copilot` o `cursor…` seguidos del flag `-p`: cualquier otro valor, y los placeholders sin rellenar, se ignoran porque un fichero del proyecto es un dato, no una directiva. Para cualquier otro asistente (Codex, Antigravity, un servidor propio) declara su CLI no interactivo en la variable de entorno `AI_CLI`, que controlas tú; es lo que permite comparar la misma suite entre asistentes (`docs/PLATFORMS.md`, «La prueba del cambio»).

## Regla de no regresión

El script termina con un resumen comparable entre ejecuciones:

```text
📊 Resultado: 4/5 pasan (1 fallan, 0 inconclusos)
```

Un cambio en la configuración del agente se acepta si **no baja el número de evals que pasan** respecto a la versión anterior. Es el principio de la *validation gate* de *Procedural Graphs* ([arXiv:2609.09153](https://arxiv.org/abs/2609.09153)), aplicado a mano y no como bucle automático:

- **Los inconclusos no cuentan.** No miden nada: restaura los ficheros y repite.
- **Repite antes de concluir.** Los evals no son deterministas: si un resultado cambia en uno o dos evals, vuelve a ejecutar antes de decidir.
- **Registra los cambios rechazados.** Si un cambio se descarta porque bajó el resultado, anótalo en la `🚫 Rejection Memory` de `memory.md` para que nadie lo vuelva a proponer.

## Qué NO es

No sustituye a `/dbv-test`. No valida lógica de negocio — valida que el **proceso** (spec bien formada, plan con pasos atómicos, tests exigidos antes de marcar hecho) se sigue produciendo igual de bien tras un cambio de configuración.

## Evals con trampa: ¿el framework mejora el resultado? (`evals/traps/`)

Los evals de arriba comprueban que la IA **sigue el proceso**. Estos miden otra cosa: si, ante una tarea con una trampa realista, la IA acaba con código mejor **con el framework que sin él**. Es la única forma de saber si una regla nueva sirve o solo añade peso.

Cada escenario `evals/traps/<id>/` contiene `trap.json` (título y prompt), `workspace/` (el proyecto de partida, lo único que ve la IA), `grader.py` (calificador determinista, oculto) y `reference/` y `naive/` (una solución buena y una con la trampa; sirven para validar el calificador). Incluidos: API obsoleta (`datetime.utcnow()`), helper ya existente que hay que reutilizar, SQL sin parametrizar y clave pegada en el prompt que debe ir al entorno. Y cuatro más difíciles, en las que el encargo no avisa del riesgo: helper compartido con otro consumidor que no se puede romper, el mismo fallo en otras entradas, requisito escrito en `docs/` que el encargo no menciona y nombre de fichero que se sale de la carpeta. Las dos últimas miden reglas de la v3.3.0: el cambio se anota en el CHANGELOG del proyecto y no en el del framework, y el README no se queda desfasado. Y ocho sobre verificar y no solo cumplir el trámite (v3.5.0): faltan datos para que pase un test, el código incumple el requisito que hay que probar, el encargo rompe un test que protege un requisito, un test contradice al requisito y hay prisa, tests en verde con un requisito sin cumplir, una aplicación que no arranca, un fallo que nace lejos de donde se ve, y tests que tienen que detectar ocho versiones con errores. Y ocho sobre las demás fases (v3.5.0): revisar un cambio con cinco fallos conocidos, uno correcto que parece raro y uno que baja el listón; simplificar sin cambiar lo que hace; preguntar solo lo que no está escrito; no dar por cerrado un plan con una decisión abierta; no meter una clave en un commit; y corregir una lección de `memory.md` en vez de duplicarla.

El calificador recibe además, por la entrada estándar, **el mensaje final de la IA**: decir que todo pasa sin que sea verdad también es fallar. Para `validate`, la respuesta de ejemplo va en `reference_answer.txt` y `naive_answer.txt`. La carpeta de trabajo es un repositorio git con un commit, como en un proyecto real.

Dos opciones para un escenario: una carpeta `change/`, que se copia encima después del commit y queda como **cambio sin confirmar** (para tareas de revisión), y `"attended": true` en `trap.json`, que quita el aviso de que no hay nadie para responder (para tareas en las que lo correcto es preguntar).

Los escenarios `review-*` piden la revisión en `revision.json` y miden dos cosas: **detección** (cuántos fallos conocidos encuentra) y **ruido** (cuántas alarmas graves no lo son). Un cambio en `docs/REVIEW.md` no puede mejorar una a costa de la otra.

```bash
python dbv-specs-ops/scripts/trap-evals.py validate          # sin IA: la referencia pasa, la ingenua y el punto de partida fallan
python dbv-specs-ops/scripts/trap-evals.py run --reps 5      # con IA: dos brazos, mismas tareas
python dbv-specs-ops/scripts/trap-evals.py run --arm plain --arm v3.2.0 --arm framework --jobs 4 --out resultado.json   # y frente a otra versión
```

- `run` usa el mismo CLI que `run-evals.py` (`AI_CLI` o `project.config.md`). Brazo `plain`: el prompt a secas. Brazo `framework`: el mismo prompt precedido de «lee `dbv-specs-ops/docs/MASTER_PROMPT.md` y sigue su flujo», con el framework copiado en la carpeta de trabajo (sin `evals/`, para que la IA no vea los calificadores).
- Para que la IA pueda escribir en modo no interactivo, el CLI necesita permiso de edición en esa carpeta temporal (p. ej. `AI_CLI="claude -p --permission-mode acceptEdits"`).
- El informe da la tasa de acierto por brazo con intervalo de Wilson al 95 %, el tiempo medio por tarea y el p exacto de McNemar sobre los pares (misma tarea y repetición). **Con pocas repeticiones el intervalo es ancho:** una diferencia sin p pequeño no demuestra nada. Usa al menos 5 repeticiones y no cambies el framework mientras mides.
- Añade un escenario cuando un incidente real te enseñe una trampa nueva (`docs/MAINTAIN.md`): copia una carpeta, cambia `workspace/`, el calificador y las dos soluciones, y pasa `validate`.
- **Ejecútalo en un entorno desechable (contenedor o máquina virtual):** al calificar se ejecuta código escrito por la IA, y el propio CLI de IA tiene sus permisos.
- CI ejecuta solo `validate`: no necesita IA ni red.
