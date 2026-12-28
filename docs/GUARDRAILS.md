# 🚧 GUARDRAILS.md — Guardarraíles Deterministas

## Por qué

`MASTER_PROMPT.md` da instrucciones que la IA **debería** seguir (control *advisory*). Pero ninguna instrucción en texto impide físicamente que un asistente se salte un paso si el contexto se degrada o el modelo cambia. Un guardarraíl determinista es un control que se ejecuta **fuera del razonamiento de la IA** — a nivel de git o de CI — y por tanto no depende de que el modelo "se acuerde".

Regla general: **una instrucción en `MASTER_PROMPT.md` es una skill (recomendación); un guardarraíl es el respaldo que la hace casi imposible de saltar.** No todas las reglas necesitan guardarraíl — resérvalo para lo que, si se salta, sea costoso arreglar (saltarse tests, tocar ficheros protegidos, borrar el changelog).

## Mecanismos agnósticos (no dependen de un proveedor de IA)

| Mecanismo | Qué garantiza | Coste de montarlo |
|---|---|---|
| **Git pre-commit hook** (`.git/hooks/pre-commit` o `pre-commit` framework) | Bloquea el commit si no hay test nuevo/actualizado para el fichero tocado, o si `CHANGELOG.md [Unreleased]` no se ha tocado | Bajo |
| **Branch protection / required checks** (GitHub, GitLab) | Impide el merge si el pipeline de CI no ha pasado `/dbv-test` | Bajo (config de plataforma) |
| **CI job dedicado** | Ejecuta lint/test/build en cada push y falla el pipeline si algo no pasa. El propio framework trae `.github/workflows/dbv-checks.yml` con sus validadores | Medio |
| **`.gitattributes` / CODEOWNERS** | Exige revisión humana en rutas protegidas (migraciones, infra) | Bajo |
| **`scripts/dbv-lint.py`** (en pre-commit o CI) | Aplica por AST la regla de un solo `return` en Python; opcionalmente comprueba Frontmatter del plan, trazabilidad `@spec` y que el grafo de fases sea válido y esté sincronizado con `.claude/commands/` | Bajo (solo Python 3.8+) |
| **`scripts/test-audit.py`** (en pre-commit o CI) | Enseña los tests borrados, saltados o con otro valor esperado y las reglas de linter, cobertura o CI cambiadas | Bajo (Python 3.8+ y git) |

### Tests honestos

Que los tests pasen no significa nada si se han cambiado para que pasen. `test-audit.py` lo saca a la luz sin depender de que la IA lo cuente:

```bash
python dbv-specs-ops/scripts/test-audit.py --staged                  # en el pre-commit: enseña, no bloquea
python dbv-specs-ops/scripts/test-audit.py --base origin/main --strict   # en la CI de un pull request: falla si hay algo que justificar
python dbv-specs-ops/scripts/test-audit.py --prove "npm test"        # al corregir un bug: los tests de ahora fallan con el código anterior
```

Hay cambios de tests legítimos (el requisito ha cambiado). Por eso `--strict` va mejor en un control que una persona pueda aceptar, como un *check* no obligatorio del pull request, y no en el pre-commit. En la CI, descarga el historial (`fetch-depth: 0` en `actions/checkout`).

**Límites:** Python se analiza por AST; los demás lenguajes, por líneas. No ve los valores esperados guardados en ficheros de datos ni juzga si un test es bueno. `--prove` copia el código anterior a una carpeta temporal: si tu proyecto necesita dependencias instaladas dentro de su carpeta (salvo `node_modules`), haz la comprobación a mano.

## Notas específicas por plataforma (opcional, no obligatorio)

Si el asistente usado sí soporta un mecanismo propio de enforcement, puede añadirse como capa extra — nunca como sustituto de lo anterior, porque solo cubre a esa IA concreta:

- **Claude Code** y **Antigravity**: soportan hooks que pueden bloquear una acción antes de ejecutarla. `scripts/guard.py` es un único script para los dos (sección siguiente).
- **GitHub Copilot / Grok Build (antes Cursor) / Windsurf / Gemini CLI**: no tienen un hook equivalente que este framework haya verificado; el guardarraíl real para estos vive en git/CI, como en la tabla de arriba.

## Ejemplo mínimo (pre-commit agnóstico)

```bash
#!/bin/bash
# .git/hooks/pre-commit
if git diff --cached --name-only | grep -q '\.py$\|\.ts$\|\.js$'; then
  if ! git diff --cached --name-only | grep -q 'test_\|\.test\.\|\.spec\.'; then
    echo "⚠️  Cambios de código sin test asociado en el mismo commit."
    echo "   Si es intencional, usa: git commit --no-verify"
    exit 1
  fi
fi
```

## Ejemplo: guardarraíl para la regla "un solo `return`"

Si en la práctica la IA sigue sin respetar de forma consistente `<coding_standards>` §1 de
`CODING_STANDARDS.md` (un solo `return` + guard clauses) aunque esté declarada "obligatoria", esa es
justo la señal de que ya no basta con un pase de revisión advisory (`docs/REVIEW.md`) — hace falta
un control que no dependa de que el modelo se acuerde.

**Python — linter por AST (recomendado): `scripts/dbv-lint.py`.** Parsea el AST real de cada función
y permite las Guard Clauses legítimas del inicio (también tras una asignación o un `elif`) sin falsos
positivos; solo usa la librería estándar (Python 3.8+):

```bash
#!/bin/bash
# .git/hooks/pre-commit — regla de un solo return en los .py preparados para el commit
PY=$(command -v python3 || command -v python) || exit 0   # sin Python no bloquea
"$PY" dbv-specs-ops/scripts/dbv-lint.py --staged || exit 1
```

`--staged` analiza solo los `.py` del commit, así que una base de código anterior a v3.0.0 no bloquea
nada que no toques. En CI puedes usar `python dbv-specs-ops/scripts/dbv-lint.py --strict`, que además
convierte en fallo los avisos de trazabilidad `@spec` y del Frontmatter del plan.

**Rust:** `#![deny(clippy::unwrap_used, clippy::expect_used)]` en `lib.rs`/`main.rs` más
`cargo clippy -- -D warnings` en CI prohíbe `.unwrap()`/`.expect()` (`<coding_standards>` §2).

**JavaScript/TypeScript (heurística, no AST — `dbv-lint.py` solo cubre Python):**

```bash
#!/bin/bash
# .git/hooks/pre-commit — cuenta 'return' por función en los ficheros staged (heurística, no AST)
for f in $(git diff --cached --name-only -- '*.js' '*.ts'); do
  [ -f "$f" ] || continue
  returns=$(grep -c '^\s*return\b' "$f")
  funcs=$(grep -cE '^\s*(function |async function |export function )' "$f")
  if [ "$funcs" -gt 0 ] && [ "$returns" -gt "$funcs" ]; then
    echo "⚠️  $f: más 'return' ($returns) que funciones detectadas ($funcs) — revisa la regla de un solo return + guard clauses."
  fi
done
```

Es un conteo por fichero, no un parser: puede dar falsos positivos en ficheros con muchas funciones
cortas legítimas, y falsos negativos si varias funciones comparten el exceso. Si el equipo necesita
precisión real en JS/TS, la alternativa correcta es una regla de lint por AST (un plugin de ESLint a
medida) que cuente los `return` de cada función individualmente y falle solo si hay más de uno fuera
de guard clauses tempranas.

## Guardarraíl en tiempo de ejecución (opcional): `scripts/guard.py`

Un script de hook, portable, que **deniega antes de ejecutar** tres cosas que una IA con el contexto degradado
tiende a hacer para «terminar»: (1) escribir en la configuración del linter o del pre-commit, en
`.git/hooks/`, en `dbv-specs-ops/scripts/` o en la propia configuración de hooks; (2) ejecutar
`git commit|push|... --no-verify`, `git commit -n` o `git -c core.hooksPath=...`; (3) escribir algo con forma de clave privada, clave de AWS, token de GitHub
o `sk-...`. Es una red de seguridad, no un límite: una IA decidida puede dar rodeos, y para eso siguen
estando git y el CI. No está activado por defecto.

**Claude Code** — `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell",
        "hooks": [{ "type": "command", "command": "python3 dbv-specs-ops/scripts/guard.py" }] }
    ]
  }
}
```

**Antigravity** — `.agents/hooks.json` (el hook se ejecuta con directorio de trabajo `.agents/`, por eso la ruta empieza por `../`, y se carga al iniciar una sesión nueva; en Windows usa `python` en vez de `python3`):

```json
{
  "dbv-guard": {
    "PreToolUse": [
      { "matcher": "write_file|edit_file|run_command",
        "hooks": [{ "type": "command", "command": "python3 ../dbv-specs-ops/scripts/guard.py", "timeout": 10 }] }
    ]
  }
}
```

- Entiende los dos formatos de entrada sin configurar nada: Claude Code deniega con salida 2 y el motivo en `stderr`; Antigravity, con `{"decision":"deny","reason":...}` por la salida estándar.
- **Falla abierto**: si no entiende la entrada o no carga sus patrones, deja pasar y avisa por `stderr`.
- Para permitir algo a propósito, quien maneja el asistente define `DBV_GUARD_ALLOW=config,no-verify,secrets` (o `all`) en su entorno. La IA no debe poder hacerlo por sí misma: el motivo del bloqueo ya se lo dice.
- Verificado en sesiones reales de Claude Code y de Antigravity (2026-12-12), además de la batería de pruebas en `tests/test_guard.py`.

## Dónde declararlo

Añade en `project.config.md`:

```markdown
## Guardarraíles activos
- Pre-commit: sí/no
- Linter dbv-lint.py (en /dbv-code-simplify): sí/no
- Branch protection en CI: sí/no
- Hooks nativos de plataforma (si aplica): <cuál y qué bloquea>
```
