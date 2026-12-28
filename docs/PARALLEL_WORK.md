# ⚡ PARALLEL_WORK.md — Trabajo Paralelo (Modo Orquestador)

> Formaliza y da la mecánica concreta al "Modo Orquestador" que ya existe en el framework, usando únicamente `git worktree` — disponible en cualquier instalación de git, sin depender de ninguna IA concreta.

## El patrón

1. Divide el trabajo en tareas que **no tocan los mismos ficheros**. Usa `implementation_plan.md` (fase Plan) para identificar qué tareas son independientes; las que comparten fichero van en secuencia, en la misma sesión.
2. Cada tarea independiente recibe su propio `git worktree`, en su propia rama:

```bash
git worktree add ../proyecto-feature-auth feature-auth
git worktree add ../proyecto-fix-rate-limit fix-rate-limit
```

3. Abre una sesión de tu asistente de IA por cada worktree (dos terminales, dos ventanas, o dos pestañas — es indiferente qué IA uses en cada una, incluso pueden ser IAs distintas si el framework ya es multi-IA).
4. Empieza con 2-3 sesiones en paralelo como máximo. El límite real no es técnico, es cuánto puedes revisar tú con calidad — añade sesiones solo mientras la revisión no se acumula.
5. Al terminar cada tarea, se cierra por el ciclo normal (`/dbv-test` → `/dbv-code-simplify` → `/dbv-ship` o merge a rama principal) y se elimina el worktree:

```bash
git worktree remove ../proyecto-feature-auth
```

## Subtareas acotadas ("subagentes" agnósticos)

Para trabajo repetitivo dentro de **una misma** sesión (verificar que la app arranca, revisar un diff, buscar en el código sin llenar el contexto principal), define la subtarea como una plantilla de prompt reutilizable, no como una función de una plataforma concreta:

```markdown
# Ejemplo mínimo de una plantilla (el verificador real está en docs/subtasks/verificador.md)
Rol: verificador, solo lectura.
Instrucción: arranca la app, ejercita el comportamiento cambiado y los dos
flujos vecinos más próximos. Reporta qué ejecutaste, qué viste, y cualquier
comportamiento que no coincida con implementation_plan.md. No corrijas nada,
solo informa.
```

Cada plataforma decide cómo invocarlo (subagente nativo si lo soporta, o simplemente pegar la plantilla como un prompt nuevo dentro de la sesión). El fichero markdown es la parte portable; el mecanismo de invocación no lo es, y no hace falta que lo sea.

## Roles de agente y traspaso (opcional)

El framework trae tres roles ya escritos como plantillas portables en `docs/subtasks/`. No hay un rol «implementador»: quien construye es tu sesión principal, que es la única que escribe código.

| Fase | Rol | Plantilla | Qué recibe | Qué devuelve |
| --- | --- | --- | --- | --- |
| `/dbv-plan` | Planificador (solo lectura) | `planificador.md` | Los `REQ-NN`, arquitectura, memoria | Plan con aceptación, vigencia y riesgos |
| `/dbv-build` | Sesión principal | — | El plan aprobado | Código y tests |
| `/dbv-test` | Verificador (ejecuta, no opina) | `verificador.md` | El cambio y los comandos del proyecto | Tabla de evidencias |
| `/dbv-code-simplify` | Revisor independiente (solo lectura) | `revisor.md` | El paquete de `review-packet.py` | Hallazgos con severidad |

**Traspaso por texto, sin infraestructura.** Cada rol devuelve su resultado con un formato fijo; la sesión principal lo guarda donde ya vive cada cosa: el plan en `implementation_plan.md` (tras aprobarlo el usuario) y la verificación en `walkthrough.md`. El rol siguiente lee ese fichero. Así cualquier asistente, o una persona, puede hacer cualquiera de los pasos.

En Claude Code, `.claude/agents/dbv-{planificador,verificador,revisor}.md` los cargan como subagentes; el adaptador solo apunta a la plantilla. En los demás, pega la plantilla en una sesión nueva. Ninguno es obligatorio: sin ellos el ciclo funciona igual.

## Contratos de delegación y Scope Lock (evitar colisiones)

Cada sesión paralela o subagente recibe al empezar un contrato que acota qué puede tocar. Pégalo (o inyéctalo) como primer mensaje de la sesión:

```yaml
scope_contract:
  worktree: "../proyecto-feature-auth"
  allowed_files: ["src/auth/**", "tests/auth/**"]
  forbidden_files: ["src/core/**", "dbv-specs-ops/docs/MASTER_PROMPT.md"]
  req_id_range: "REQ-20..REQ-29"
  max_tool_calls_budget: 40
```

- `allowed_files` / `forbidden_files`: si la tarea exige tocar algo fuera de `allowed_files`, la sesión se detiene y lo consulta en vez de ampliar el alcance por su cuenta.
- `req_id_range`: los IDs nuevos que esta sesión puede crear en `SPECIFICATIONS.md`. Evita que dos ramas inventen el mismo `REQ-NN`; si aun así ocurre, `dbv-lint.py` avisa de IDs duplicados al hacer el merge.
- `max_tool_calls_budget`: tope de llamadas a herramientas antes de reportar y pedir instrucciones.

El contrato es *advisory*: lo cumple la IA si recuerda hacerlo. Para que `forbidden_files` sea difícil de saltar, respáldalo con `CODEOWNERS` o con un pre-commit que rechace esas rutas (ver `docs/GUARDRAILS.md`).

## Orquestación asistida (opcional): `scripts/orchestrate.py`

Para proyectos grandes con varias tareas independientes, el script automatiza lo mecánico del patrón anterior sin lanzar ninguna IA: crea los worktrees, escribe el encargo de cada sesión y, al final, **comprueba objetivamente** que nadie se salió de su alcance. Solo Python estándar y `git`. Empieza con 2-3 trabajadores.

Escribe un plan en JSON (`orchestration.json`), con los mismos campos que el `scope_contract`:

```json
{"base": "main",
 "workers": [
   {"id": "auth", "branch": "feature-auth", "task": "Implementa REQ-20..REQ-22",
    "allowed_files": ["src/auth/**", "tests/auth/**"], "forbidden_files": ["src/core/**"],
    "req_id_range": "REQ-20..REQ-29", "max_tool_calls_budget": 40}]}
```

```bash
python dbv-specs-ops/scripts/orchestrate.py plan  orchestration.json            # valida: solapes de alcance y de REQ-NN, ramas, rutas
python dbv-specs-ops/scripts/orchestrate.py start orchestration.json            # simula
python dbv-specs-ops/scripts/orchestrate.py start orchestration.json --execute  # git worktree add + brief.md por trabajador
python dbv-specs-ops/scripts/orchestrate.py check orchestration.json            # ¿algún fichero fuera de allowed_files o en forbidden_files?
python dbv-specs-ops/scripts/orchestrate.py clean orchestration.json --execute  # git worktree remove (sin forzar; no borra ramas)
```

- Cada trabajador es una carpeta `../<repositorio>-<id>` en su propia rama. El `brief.md` (su primer mensaje, con el contrato de alcance) queda en `<git-dir>/dbv-orchestrate/<id>/`, fuera de los worktrees, para no ensuciar ninguna rama.
- Tú abres una sesión del asistente que quieras en cada carpeta y le pegas el `brief.md`. En Antigravity, `invoke_subagent` ofrece además `workspace: branch` (worktree git aislado por subagente); no se ha probado en una sesión real.
- `check` sale con código 1 si hay ficheros fuera de alcance: hazlo antes de cada merge. El solape entre trabajadores se detecta de forma conservadora (por prefijos de ruta), así que un falso aviso se arregla afinando los patrones.
- El rol de integrador sigues siendo tú: el script no hace merge. Anota en `task.md` qué worktrees están activos.

## Gobernanza

Registra en `task.md` qué worktrees están activos, a qué tarea corresponden y su `scope_contract`, para que cualquier persona (o IA) que retome el proyecto sepa qué hay en vuelo.
