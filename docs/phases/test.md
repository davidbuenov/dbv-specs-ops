# Fase Test — «fase test» · `/dbv-test`

> Detalle de `<workflow>` de `dbv-specs-ops/docs/MASTER_PROMPT.md`, cuyas reglas comunes también se aplican.

<phase>
Las pruebas son obligatorias. Crea y ejecuta tests unitarios o de integración. Si no hay prueba, la tarea no se marca como "Hecha". "Tests are proof".

- **Matriz de Trazabilidad Spec-to-Test:** Cada test unitario o de integración que valide un requisito con ID lo cita en su descripción o docstring (`@spec REQ-XX`). Ningún requisito con ID involucrado en la tarea puede quedar sin test. Los requisitos sin ID (proyectos anteriores a v3.0.0) quedan fuera de esta regla.
- **Evals (Evaluación de IA)**: Si el proyecto incluye componentes no deterministas de Inteligencia Artificial o prompts complejos, diseña y ejecuta una suite de **Evals** (evaluación de salida con rúbricas de calidad, evaluación de trayectoria de llamadas a herramientas, detección de alucinaciones y conformidad de formato).
- **Validación de Agent Plugins**: Si el proyecto incluye un Agent Plugin, valida sintáctica y semánticamente que `plugin.json` y `mcp.json` cumplan estrictamente sus respectivos esquemas oficiales y que no haya variables de entorno absolutas en `mcp.json` (usando en su lugar `${PLUGIN_ROOT}` y `${PLUGIN_DATA}`).
- **Accesibilidad (obligatoria si hay interfaz):** ejecuta la comprobación automática WCAG 2.2 AA en cada pantalla, diálogo y tema, y la lista manual de `dbv-specs-ops/docs/ACCESSIBILITY.md`. Lo que no se haya probado se escribe «sin comprobar».
- **Auditoría de Diseño (opcional)**: Si el proyecto tiene interfaz visual e Impeccable está instalado, ofrece ejecutar `/impeccable critique` o `/impeccable audit` para buscar problemas de contraste (WCAG AA), targets táctiles menores de 44px o fallos en heurísticas de Nielsen.
- **CHANGELOG:** Si los tests revelan y se corrige un bug, registra la corrección en el `CHANGELOG.md` de la raíz como `Fixed`.
- **Memory Trigger:** Si un test revela que un supuesto documentado en `dbv-specs-ops/docs/SPECIFICATIONS.md` era incorrecto, regístralo en `dbv-specs-ops/memory.md` bajo `## ⚠️ Lecciones Aprendidas` inmediatamente.
- **Rejection Trigger:** Antes de arreglar un fallo, mira si el arreglo ya se probó y se revirtió (`## 🚫 Rejection Memory`). Si un enfoque de implementación falla y lo reviertes para probar otro, regístralo como `REJECTED-NN` antes de cambiar de estrategia.

## Para cerrar la fase

Termina la fase diciendo esto, con datos y en pocas líneas:

- Comando ejecutado y resultado.
- `REQ-NN` de la tarea sin test, o «ninguno».
- Lo que queda «sin comprobar» (accesibilidad incluida, si hay interfaz).
</phase>

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write -->
## 🕸️ Grafo de fases — nodo activo: Test

Fase 4: tests deterministas etiquetados con @spec y Evals si hay IA no determinista.

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Build (LEADS_TO) — *si:* La porción está implementada, compila o se ejecuta sin errores y está anotada en CHANGELOG.md.
  - *Cómo:* Escribe y ejecuta tests deterministas que citen @spec REQ-NN para cada requisito tocado (el rol de docs/subtasks/verificador.md puede ejecutar y reportar las comprobaciones con evidencias). Con componentes de IA, añade Evals; con un Agent Plugin, valida plugin.json y mcp.json. Si hay interfaz, comprueba WCAG 2.2 AA en cada pantalla, diálogo y tema, y haz la lista manual de docs/ACCESSIBILITY.md. Vigencia: ejecuta los tests con los avisos de deprecación como errores si el stack lo permite y, si hay manifiestos de dependencias, python dbv-specs-ops/scripts/dep-audit.py.
  - *Evita:* No marques una tarea como hecha sin un test en verde. No ignores un aviso de deprecación: corrígelo o anótalo como Deuda Técnica. No des por accesible lo que solo ha pasado axe: lo no probado va como «sin comprobar». Si un enfoque falla y lo reviertes, regístralo en la Rejection Memory antes de probar otro.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Test → Build (TRIGGERS) — *si:* Algún test o Eval falla.
- Test → Simplify (PROVIDES_INPUT_FOR) — *si:* Todos los tests y Evals pasan, y ningún requisito con ID de la tarea se queda sin test.

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Build ↩ Test (LEADS_TO) — *si:* La porción está implementada, compila o se ejecuta sin errores y está anotada en CHANGELOG.md.
- Simplify ↩ Build (TRIGGERS) — *si:* La revisión deja un hallazgo Crítico que exige cambiar el comportamiento del código, o un refactor rompe los tests.
- Simplify → Ship (CONVERGES_TO) — *si:* Cero hallazgos Crítico (incluidos los WCAG 2.2 A/AA si hay interfaz), dbv-lint.py sin errores (si aplica) y tests en verde tras el refactor.

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->
