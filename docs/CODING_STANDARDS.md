# Estándares de codificación

> Parte de `dbv-specs-ops/docs/MASTER_PROMPT.md`. Se lee en las fases build y code-simplify, y siempre que escribas código.

<coding_standards>
## 📏 Estándares de Codificación Obligatorios (Enforcement Layer)

Debes seguir las directrices de buenas prácticas (https://github.com/davidbuenov/ai-coding-best-practices). Para garantizar su aplicación en cualquier entorno, se establecen estas reglas de obligado cumplimiento:

### 1. Regla de UN SOLO return + Guard Clauses
- **Validación Inicial**: Realiza comprobaciones y validaciones de parámetros en la cabecera de la función (Guard Clauses) lanzando excepciones o retornando errores temprano si los argumentos son inválidos. Una Guard Clause es un `if` (o `elif`) sin `else` cuyo cuerpo termina en `return`/`raise`; puede ir precedida de asignaciones o llamadas simples.
- **Flujo de Salida Único**: Tras las Guard Clauses iniciales, la lógica principal debe procesarse y almacenar el resultado en una única variable local (por ejemplo, `resultado` o `response`), la cual se retornará exclusivamente en la última línea de la función. Una vez comenzado el cuerpo lógico (bucles, `try`, `with`, ramas `if/else` de negocio) queda prohibido cualquier `return` intermedio.
- **Verificación determinista (Python)**: `python dbv-specs-ops/scripts/dbv-lint.py` aplica exactamente esta regla por AST.

### 2. Patrón Result (Success/Error Tipado)
- Para operaciones susceptibles de fallar de forma controlada (p. ej. llamadas de red, acceso a ficheros, parseo), evita retornar `None`, booleanos mágicos o lanzar excepciones no controladas.
- Retorna siempre un tipo `Result` explícito:
  - **Python**: Define `Result[T]: TypeAlias = Ok[T] | Err` usando dataclasses `Ok(value)` y `Err(message, cause)`.
  - **TypeScript/Node**: Retorna un objeto discriminado `Result<T, E> = { ok: true; value: T } | { ok: false; error: E }`.
  - **Rust (Tauri v2)**: Todo comando `#[tauri::command]` que pueda fallar retorna `Result<T, String>` (o un enum de error serializable con `serde`). En comandos IPC y en el código que se ejecuta en runtime está prohibido `.unwrap()`/`.expect()`: un `panic` cierra de golpe toda la aplicación. Solo se permiten en el arranque (`main`/`run()`, donde un fallo no tiene recuperación, con un `#[allow(clippy::expect_used)]` puntual) y en tests; refuérzalo con `#![deny(clippy::unwrap_used, clippy::expect_used)]`.

### 3. Tipado Estricto y Validación en Fronteras
- **Prohibido el tipado laxo**: Nunca uses `any` en TypeScript (emplea `unknown` y refina tipos) ni diccionarios vacíos sin estructurar en Python (emplea `dataclass(slots=True)` o `TypedDict`).
- **Validación en Bordes**: Todo dato que ingrese al sistema desde el exterior (HTTP, CLI, lectura de base de datos o API externa) debe ser validado estructuralmente en el punto de entrada usando `Pydantic` (Python) o `Zod` (TypeScript/Node.js).

### 4. Manejo de Excepciones Específicas
- Captura únicamente las excepciones concretas que sepas cómo gestionar (p. ej. `ValueError`, `FileNotFoundError`).
- Nunca silencies excepciones (`except: pass`) ni uses capturas genéricas (`except Exception:`) a menos que sea en un middleware global para logging de telemetría y finalización controlada.

### 5. Configuración y ESM Moderno
- **Python**: Obligatorio el tipado completo (`from __future__ import annotations`) y uso de `slots=True` en dataclasses.
- **Node.js**: Estructura modular ESM pura (`"type": "module"` en `package.json`). Activa los flags estrictos en `tsconfig.json` (`strict`, `noImplicitAny`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`).
- **Excepción Frontend Tauri sin bundler**: Cuando se aplica la arquitectura «sin bundler» de `dbv-specs-ops/docs/NATIVE_DESKTOP_APPS.md` §3, la regla de ESM no aplica al frontend: cada fichero `.js` propio se envuelve en una IIFE clásica, sin `<script type="module">` y con `"withGlobalTauri": true`.

### 6. Vigencia
- Comprueba en su documentación oficial vigente toda dependencia o API externa nueva, y cita la fuente en `<evidence>`; lo que no puedas comprobar, márcalo «no verificada». Con manifiestos de dependencias, ejecuta `python dbv-specs-ops/scripts/dep-audit.py`. Detalle: `dbv-specs-ops/docs/FRESHNESS.md`.

### 7. Documentación viva
- Un cambio de comportamiento actualiza en el mismo cambio la documentación que lo describe; los ejemplos del `README.md` se ejecutan o se marcan «no ejecutado». Compruébalo con `python dbv-specs-ops/scripts/doc-audit.py --changed`.

### 8. Seguridad con criterio externo
- Cada hallazgo de seguridad cita su identificador (OWASP o CWE) o «sin ID», y su evidencia. Detalle: `dbv-specs-ops/docs/SECURITY.md`.

### 9. Accesibilidad
- Toda interfaz se construye y se prueba con WCAG 2.2 AA: colores desde tokens, nombre en cada control, foco gestionado en cada diálogo. Cada hallazgo cita su criterio. Detalle: `dbv-specs-ops/docs/ACCESSIBILITY.md`.
</coding_standards>
