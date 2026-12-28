# Fase Code-simplify — «fase code-simplify» · `/dbv-code-simplify`

> Detalle de `<workflow>` de `dbv-specs-ops/docs/MASTER_PROMPT.md`, cuyas reglas comunes también se aplican. Lee además `dbv-specs-ops/docs/CODING_STANDARDS.md` y `dbv-specs-ops/docs/REVIEW.md`.

<phase>
Una vez que el código funcione, refactoriza para reducir la complejidad y mejorar la legibilidad. "Clarity over cleverness".

- **Primero, el listón:** antes de los pases, revisa los cambios en tests, linter, CI y reglas («¿Se ha movido el listón?» de `dbv-specs-ops/docs/REVIEW.md`, con `test-audit.py`). Un refactor no cambia valores esperados.
- **Revisión por pases (obligatoria)**: Sigue los tres pases con severidad de `dbv-specs-ops/docs/REVIEW.md` — **Bugs**, **Seguridad** (incluye siempre: filtración de secretos, dependencias reales frente a *dependency confusion*/*slopsquatting*, sanitización y validación de entradas críticas) y **Cumplimiento** con `SPECIFICATIONS.md`/`implementation_plan.md`/`ARCHITECTURE.md` **y con `<coding_standards>` (`dbv-specs-ops/docs/CODING_STANDARDS.md`)** (revisa función por función: un solo `return` + guard clauses, patrón Result, tipado estricto). Resuelve todo hallazgo **Crítico** antes de continuar; registra lo **Importante** en `CHANGELOG.md`. Si Python 3.8+ está disponible, ejecuta además `python dbv-specs-ops/scripts/dbv-lint.py --changed` (solo lo que has tocado, para no inundar de avisos una base de código heredada): valida por AST la regla de un solo `return`, el Frontmatter de `implementation_plan.md` y la trazabilidad `@spec`. Sus errores son hallazgos de Cumplimiento que se corrigen al simplificar; sus avisos de trazabilidad son informativos.
- **Filtra antes de informar:** cada Crítico o Importante lleva el caso que lo provoca y aguanta un intento de desmentirlo; un estándar incumplido sin ningún fallo es un Nit («Antes de informar» de `REVIEW.md`). «Sin hallazgos» es válido.
- **Simplifica con cuatro miradas:** reutilizar, simplificar, eficiencia y nivel de abstracción («Simplificar» de `REVIEW.md`).
- **Revisión independiente (opcional)**: solo si `project.config.md` declara `Revisión independiente` → `Modo: contexto-limpio`; sigue `dbv-specs-ops/docs/REVIEW.md` § Revisión independiente.
- **Rejection Trigger:** Si un refactor rompe los tests o empeora una métrica y lo reviertes, regístralo como `REJECTED-NN` en `## 🚫 Rejection Memory` para que ninguna sesión posterior lo repita.
- **Refinamiento Visual (opcional)**: Si Impeccable está instalado, ofrece aplicar comandos como `/impeccable polish` o `/impeccable harden` para optimizar y asegurar la fidelidad visual y comportamiento robusto de la UI.

## Para cerrar la fase

Termina la fase diciendo esto, con datos y en pocas líneas:

- Avisos de `test-audit.py` y su motivo, o «ninguno».
- Los tres pases, con el recuento: `Críticos: N · Importantes: N · Nits: N`.
- Resultado de `dbv-lint.py --changed`, o por qué no se ha ejecutado.
- Qué se ha simplificado y con qué mirada, o «nada que simplificar».
- Tests en verde después del refactor.
</phase>

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write -->
## 🕸️ Grafo de fases — nodo activo: Simplify

Fase 5: revisión en tres pases (docs/REVIEW.md), dbv-lint.py y refactor de claridad.

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Test (PROVIDES_INPUT_FOR) — *si:* Todos los tests y Evals pasan (o el usuario sabe cuáles no y lo ha aceptado), cada requisito con ID de la tarea está demostrado y test-audit.py no deja avisos sin motivo.
  - *Cómo:* Haz los tres pases de docs/REVIEW.md (Bugs, Seguridad con identificador OWASP/CWE según docs/SECURITY.md y los escáneres que declare el proyecto, Cumplimiento con <coding_standards>) y, si hay Python, ejecuta dbv-lint.py --changed. Después refactoriza para dar claridad sin cambiar el comportamiento.
  - *Evita:* No añadas funcionalidad nueva. Si un refactor rompe tests y lo reviertes, regístralo en la Rejection Memory.
- desde Ship (TRIGGERS) — *si:* El gate de /dbv-ship encuentra un hallazgo Crítico sin resolver o la documentación contradice el código.
  - *Cómo:* Vuelve a la revisión por pases solo para resolver lo que bloquea la entrega.
  - *Evita:* No publiques una versión con un Crítico abierto.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Simplify → Build (TRIGGERS) — *si:* La revisión deja un hallazgo Crítico que exige cambiar el comportamiento del código, o un refactor rompe los tests.
- Simplify → Ship (CONVERGES_TO) — *si:* Cero hallazgos Crítico (incluidos los WCAG 2.2 A/AA si hay interfaz), dbv-lint.py sin errores (si aplica) y tests en verde tras el refactor.

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Build → Test (LEADS_TO) — *si:* La porción está implementada, compila o se ejecuta sin errores y está anotada en CHANGELOG.md.
- Ship ↩ Simplify (TRIGGERS) — *si:* El gate de /dbv-ship encuentra un hallazgo Crítico sin resolver o la documentación contradice el código.
- Ship → End (LEADS_TO) — *si:* Versión elegida por el usuario, CHANGELOG.md publicado, commit y tag propuestos y, si se ha subido el tag, el Release publicado como Latest (no en borrador).

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->
