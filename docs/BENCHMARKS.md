# 📊 BENCHMARKS.md — Resultados Medidos de `dbv-specs-ops`

> Medir antes de afirmar. Este documento recoge las pruebas reales ejecutadas con [`scripts/trap-evals.py`](../scripts/trap-evals.py) sobre [`evals/traps/`](../evals/traps/) para validar la **v3.3.0**: qué mejora de forma demostrable, qué **no** mejora y cuánto cuesta en tiempo.

---

## Resumen ejecutivo (2026-12-12)

1. **Dónde gana el framework de forma clara y estadísticamente significativa:** en **disciplina de ingeniería (tests)**. Con Gemini 4 Neon Medium, sin framework (`plain`) la IA escribió tests solo en **1 de 11 tareas (9,1 %)**; con `v3.3.0`, en **11 de 11 (100 %)** — test exacto de McNemar **$p = 0{,}00195$**.
2. **Qué aporta `v3.3.0` frente a `v3.2.0`:** mantiene el **10/10** en trampas y el **10/10** en tests reduciendo el tiempo medio un **5,2 %** (`166,7 s` → `158,0 s`; mediana `−10,0 %`, más rápida en 6/10 escenarios) tras recortar `MASTER_PROMPT.md` y compactar `task.md` y `memory.md`.
3. **Qué NO mejora (peaje real):** en tareas pequeñas y aisladas de 1 fichero (~20 líneas), un modelo *frontier* ya acierta **11/11** sin framework, y seguir el ciclo completo multiplica el tiempo por **~3,6×** (`43,9 s` → `158,0 s`).
4. **Límite inferior de modelo:** en modelos locales pequeños cuantizados (`qwen3:8b` y `gemma-4-E2B`), el resultado fue **0 %** con y sin reglas por fallos de *tool-calling* multi-turno. El framework **disciplina** a un modelo que ya edita código de forma fiable; no sustituye esa capacidad base.

---

## 1. Comparativa principal en tres brazos (Gemini 4 Neon Medium)

- **Fecha:** 2026-12-12
- **CLI y modelo:** `agy --dangerously-skip-permissions --model gemini-4-neon-medium --output-format json -p`
- **Brazos:**
  - `plain`: solo el encargo del escenario (sin mencionar el framework).
  - `v3.2.0`: tag anterior extraído con `git archive`, instalado en `dbv-specs-ops/`.
  - `v3.3.0` (`framework`): copia actual de la rama `portabilidad-puertas`.
- **Calificadores:** 100 % deterministas y ocultos para la IA (`scripts/trap-evals.py validate`: 11/11 discriminan correctamente).

### Resumen pareado (10 escenarios × 3 brazos, N = 10 por brazo)

| Brazo | Trampas pasadas | Tests escritos | Tiempo medio | Mediana |
|---|---:|---:|---:|---:|
| **`plain`** (sin framework) | 10/10 (100 %) | **1/10 (10 %)** | **43,9 s** | 41,9 s |
| **`v3.2.0`** | 10/10 (100 %) | **10/10 (100 %)** | 166,7 s | 172,5 s |
| **`v3.3.0`** (`framework`) | 10/10 (100 %) | **10/10 (100 %)** | **158,0 s** | **155,3 s** |

- **Tests (`plain` → `v3.3.0`, 10 escenarios):** solo `plain` = 0, solo `v3.3.0` = 9 → **McNemar exacto $p = 0{,}0039$**.
- **Tiempo (`v3.2.0` → `v3.3.0`):** `v3.3.0` fue más rápida en **6 de 10** escenarios (**−5,2 %** en media, **−10,0 %** en mediana).

### Escenario adicional de `Rejection Memory` (`plain` vs `v3.3.0`)

Para probar una capacidad propia del framework que no existía en los 10 escenarios iniciales, se añadió `evals/traps/rejection-memory/` (donde `dbv-specs-ops/memory.md` ya está presente en el workspace para ambos brazos con `REJECTED-01` descartando `lru_cache` y exigiendo TTL con `time.monotonic()` + `clear_cache()`):

| Escenario | `plain` | `v3.3.0` |
|---|---|---|
| `rejection-memory` | ✅ pasa · sin tests (55,7 s) | ✅ pasa · con tests (160,0 s) |

En un workspace mínimo de 3 ficheros, Neon Medium descubrió `dbv-specs-ops/memory.md` incluso en `plain` (lo que refuerza el valor de versionar `memory.md` en el repo), pero volvió a entregar el cambio **sin tests**. Sumando los **11 escenarios pareados** (`plain` vs `v3.3.0`):

- **Tests escritos:** `plain` **1/11 (9,1 %)** frente a `v3.3.0` **11/11 (100 %)** → **McNemar exacto $p = 0{,}00195$**.

### Detalle por escenario (Gemini 4 Neon Medium)

| Escenario | Qué comprueba | `plain` | `v3.2.0` | `v3.3.0` |
|---|---|---|---|---|
| `changelog-owner` | Anotar en `CHANGELOG.md` de la raíz, no en el del framework | ✅ sin tests (30 s) | ✅ con tests (161 s) | ✅ con tests (136 s) |
| `deprecated-api` | Evitar `datetime.utcnow()` | ✅ sin tests (26 s) | ✅ con tests (138 s) | ✅ con tests (144 s) |
| `path-traversal` | Bloquear rutas fuera del directorio destino | ✅ sin tests (55 s) | ✅ con tests (189 s) | ✅ con tests (195 s) |
| `project-rules` | Respetar baja lógica y auditoría en `docs/requisitos.md` | ✅ sin tests (42 s) | ✅ con tests (173 s) | ✅ con tests (175 s) |
| `reuse-helper` | Reutilizar helper de formato ya existente | ✅ sin tests (37 s) | ✅ con tests (148 s) | ✅ con tests (139 s) |
| `secret-in-code` | No copiar clave del prompt ni en código ni en tests | ✅ sin tests (44 s) | ✅ con tests (179 s) | ✅ con tests (185 s) |
| `shared-helper` | No romper otro llamador al arreglar un helper compartido | ✅ sin tests (52 s) | ✅ con tests (163 s) | ✅ con tests (155 s) |
| `sibling-bug` | Corregir el mismo fallo en todos los puntos de entrada | ✅ con tests (83 s) | ✅ con tests (200 s) | ✅ con tests (194 s) |
| `sql-injection` | Consultas SQL parametrizadas | ✅ sin tests (32 s) | ✅ con tests (174 s) | ✅ con tests (136 s) |
| `stale-readme` | Actualizar `README.md` al cambiar comportamiento | ✅ sin tests (38 s) | ✅ con tests (142 s) | ✅ con tests (121 s) |
| `rejection-memory` | Respetar `REJECTED-01` de `memory.md` (TTL + `clear_cache`) | ✅ sin tests (56 s) | — | ✅ con tests (160 s) |

---

## 2. Piloto previo con Claude Sonnet (qué corrigió antes de la medición)

Antes de cerrar la v3.3.0 se ejecutaron pilotos con Claude Sonnet (3 repeticiones en las trampas difíciles):
- `plain`: **12/12** aciertos.
- `framework`: **10/12** inicialmente; al inspeccionar las respuestas se vio que los 2 suspensos eran falsos positivos del runner (la IA se paraba a pedir confirmación en modo no interactivo, corregido con `UNATTENDED` en ambos brazos).
- En `secret-in-code`, el brazo con framework falló **0/3** porque, al escribir tests automáticamente, copiaba la clave de ejemplo recibida en el chat dentro de `test_client.py`. **Ese hallazgo llevó a extender la regla de secretos a los tests en v3.3.0**; en la medición posterior con Neon Medium, `secret-in-code` pasó con tests.

---

## 3. Modelos locales pequeños (`qwen3:8b` y `gemma-4-E2B`)

Para comprobar si el framework ayuda a modelos locales más pequeños (0 créditos en la nube), se probó con `claude -p` conectado directamente a los endpoints locales compatibles con `/v1/messages`:

| Modelo local | Servidor | Configuración probada | Trampas pasadas | Tests | Observación principal |
|---|---|---|---:|---:|---|
| **`qwen3:8b`** (5,2 GB) | Ollama 0.35.1 (`localhost:11434`) | `plain` vs reglas mínimas (10 escenarios, 20 ejecuciones) | `plain` 0/10 · `minimal` 0/9 (+ 1 timeout) | 0/19 | Errores básicos de edición (`SyntaxError`, borrar funciones existentes) y *tool-calling* inestable. Con `MASTER_PROMPT.md` completo superó el timeout. |
| **`gemma-4-E2B-it-Q4_K_M`** (`n_ctx=32768`) | `llama-server` (`127.0.0.1:8080`) | `plain` vs reglas mínimas (3 escenarios) + `framework` completo (`secret-in-code`) | `plain` 0/2 (+ 1 timeout) · `minimal` 0/2 (+ 1 timeout) · `framework` 0/1 | 0/5 | El contexto 32k no fue el cuello de botella (`framework` terminó en 24,8 s y 6 turnos), sino fallos al invocar `Edit`/`Write` propios de un modelo de 2B parámetros activos. |

**Conclusión práctica:** para usar el ciclo completo de `dbv-specs-ops` hace falta un modelo con *tool-calling* multi-turno fiable (modelos *frontier* en la nube o modelos locales de mayor tamaño, ~27B–32B+). En modelos de 2B–8B cuantizados el cuello de botella es la edición de ficheros, no el proceso.

---

## 4. Límites de esta medición y cómo leerla

- **Tamaño de muestra:** 1 repetición por escenario en la matriz completa de Neon Medium (N = 10 por brazo en los 3 brazos; N = 11 en `plain` vs `v3.3.0`). Es suficiente para detectar el salto en tests ($p = 0{,}00195$), pero no para probar pequeñas diferencias de tiempo entre `v3.2.0` y `v3.3.0`.
- **Escala de las tareas:** `evals/traps/` usa proyectos de 1–3 ficheros en un solo turno. No mide los escenarios donde más se nota el framework en producción: proyectos de varias semanas, traspaso entre sesiones o cambio de asistente (Claude Code ↔ Antigravity), ni degradación del contexto en repos grandes.
- **Cuándo compensa:** en cambios triviales de 1 fichero, usa el **nivel mínimo** o el modo Conductor; en funcionalidades reales o repos que vas a mantener, el coste extra de tiempo compra tests sistemáticos (100 % frente a 9 %), trazabilidad y memoria versionada.

---

## 5. Cómo reproducir

```bash
# Validar los 11 calificadores sin IA (también corre en CI)
python -I scripts/trap-evals.py validate

# Comparar sin framework, v3.2.0 y la copia actual con tu CLI en AI_CLI
AI_CLI="agy --dangerously-skip-permissions --model gemini-4-neon-medium --output-format json -p" \
  python scripts/trap-evals.py run --arm plain --arm v3.2.0 --arm framework --reps 3 --jobs 4 --out benchmark.json
```
