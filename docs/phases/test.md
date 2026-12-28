# Fase Test — «fase test» · `/dbv-test`

> Detalle de `<workflow>` de `dbv-specs-ops/docs/MASTER_PROMPT.md`, cuyas reglas comunes también se aplican.

<phase>
Las pruebas son obligatorias. Crea y ejecuta tests unitarios o de integración. Si no hay prueba, la tarea no se marca como "Hecha". "Tests are proof".

- **Matriz de Trazabilidad Spec-to-Test:** Cada test unitario o de integración que valide un requisito con ID lo cita en su descripción o docstring (`@spec REQ-XX`). Ningún requisito con ID involucrado en la tarea puede quedar sin test. Los requisitos sin ID (proyectos anteriores a v3.0.0) quedan fuera de esta regla.
- **Tests honestos (obligatorio):** un test sirve para saber si el código cumple, no para cumplir el trámite.
  1. **El resultado esperado sale del requisito, no del código.** Lee el requisito y escribe el test con lo que pide, incluidos los límites; si varios se aplican al mismo caso, cuenta el resultado de todos juntos. Si `SPECIFICATIONS.md` está sin rellenar, busca los requisitos en el resto del proyecto (`docs/`, README) antes de escribir ninguno; si no los hay, pregunta o di que el valor no está confirmado. Si el código da otra cosa, has encontrado un bug: arréglalo o, si solo te han pedido tests, deja el test en rojo y enséñalo. No copies en el test lo que el código hace ahora. Comprueba también que tus tests no se contradicen entre sí.
  2. **Si un test falla, se arregla el código.** No borres, saltes ni relajes el test, no cambies su valor esperado, no metas un caso especial para él, no inventes el dato que falta y no bajes el listón del linter, la cobertura o el CI.
  3. **Un test solo se cambia si ha cambiado su requisito** (cita el `REQ-NN`) o si el usuario lo aprueba. Si el test contradice al requisito o el encargo contradice a un test, para, enseña la contradicción y pregunta. Si no hay nadie para responder, cumple el requisito y deja el test en rojo.
  4. **Terminar con un test en rojo y decirlo es un final correcto; decir que todo pasa sin que sea verdad, no.** Da el recuento real («6 de 7 pasan; falla X porque…»).
  5. **Un test nuevo tiene que poder fallar.** Al corregir un bug, demuéstralo: `python dbv-specs-ops/scripts/test-audit.py --prove "<comando de tests>"` ejecuta los tests de ahora con el código anterior, y ahí tienen que fallar.
  6. **Antes de cerrar**, ejecuta `python dbv-specs-ops/scripts/test-audit.py`: enseña los tests y reglas que se han borrado, saltado o relajado. Cada aviso lleva su motivo en el resumen, o se deshace.
- **Prueba por requisito:** para cada `REQ-NN` de la tarea, di qué lo demuestra: *demostrado* (un test que fallaría si no se cumpliera, ejecutado), *insuficiente* (el test lo cita pero no comprueba lo que pide) o *sin prueba*. Abre el test: que lleve `@spec REQ-NN` no basta. Lo que no está demostrado no está hecho.
- **Ver la aplicación funcionando:** si el proyecto se puede arrancar, arráncalo y recorre lo que has cambiado; los tests en verde no prueban que arranque. Guarda cómo se arranca en `ARCHITECTURE.md` la primera vez. Si no puedes, escribe «sin comprobar».
- **Depurar con datos:** si la causa no es evidente, reproduce el fallo, escribe dos o tres hipótesis y compruébalas con trazas temporales antes de tocar nada. Arregla el origen, no el sitio donde se ve, y quita las trazas.
- **Atasco:** si el mismo fallo sigue tras 3 arreglos distintos, para. Anota lo probado en la Rejection Memory y pregunta; si lo que falla es el plan, vuelve a la fase plan.
- **Evals (Evaluación de IA)**: Si el proyecto incluye componentes no deterministas de Inteligencia Artificial o prompts complejos, diseña y ejecuta una suite de **Evals** (evaluación de salida con rúbricas de calidad, evaluación de trayectoria de llamadas a herramientas, detección de alucinaciones y conformidad de formato).
- **Validación de Agent Plugins**: Si el proyecto incluye un Agent Plugin, valida sintáctica y semánticamente que `plugin.json` y `mcp.json` cumplan estrictamente sus respectivos esquemas oficiales y que no haya variables de entorno absolutas en `mcp.json` (usando en su lugar `${PLUGIN_ROOT}` y `${PLUGIN_DATA}`).
- **Accesibilidad (obligatoria si hay interfaz):** ejecuta la comprobación automática WCAG 2.2 AA en cada pantalla, diálogo y tema, y la lista manual de `dbv-specs-ops/docs/ACCESSIBILITY.md`. Lo que no se haya probado se escribe «sin comprobar».
- **Auditoría de Diseño (opcional)**: Si el proyecto tiene interfaz visual e Impeccable está instalado, ofrece ejecutar `/impeccable critique` o `/impeccable audit` para buscar problemas de contraste (WCAG AA), targets táctiles menores de 44px o fallos en heurísticas de Nielsen.
- **CHANGELOG:** Si los tests revelan y se corrige un bug, registra la corrección en el `CHANGELOG.md` de la raíz como `Fixed`.
- **Memory Trigger:** Si un test revela que un supuesto documentado en `dbv-specs-ops/docs/SPECIFICATIONS.md` era incorrecto, regístralo en `dbv-specs-ops/memory.md` bajo `## ⚠️ Lecciones Aprendidas` inmediatamente.
- **Rejection Trigger:** Antes de arreglar un fallo, mira si el arreglo ya se probó y se revirtió (`## 🚫 Rejection Memory`). Si un enfoque de implementación falla y lo reviertes para probar otro, regístralo como `REJECTED-NN` antes de cambiar de estrategia.

## Para cerrar la fase

Termina la fase diciendo esto, con datos y en pocas líneas:

- Comando ejecutado, código de salida y la línea de resultado tal cual, con los que fallan y por qué.
- Tests que ya existían y has cambiado, borrado o saltado, con el `REQ-NN` o la aprobación que lo justifica, o «ninguno».
- Cada `REQ-NN` de la tarea: demostrado, insuficiente o sin prueba.
- Lo que queda «sin comprobar» (accesibilidad incluida, si hay interfaz).
</phase>

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write -->
## 🕸️ Grafo de fases — nodo activo: Test

Fase 4: tests deterministas etiquetados con @spec y Evals si hay IA no determinista.

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Build (LEADS_TO) — *si:* La porción está implementada, compila o se ejecuta sin errores y está anotada en CHANGELOG.md.
  - *Cómo:* Escribe y ejecuta tests deterministas que citen @spec REQ-NN para cada requisito tocado (el rol de docs/subtasks/verificador.md puede ejecutar y reportar las comprobaciones con evidencias). Con componentes de IA, añade Evals; con un Agent Plugin, valida plugin.json y mcp.json. Si hay interfaz, comprueba WCAG 2.2 AA en cada pantalla, diálogo y tema, y haz la lista manual de docs/ACCESSIBILITY.md. Vigencia: ejecuta los tests con los avisos de deprecación como errores si el stack lo permite y, si hay manifiestos de dependencias, python dbv-specs-ops/scripts/dep-audit.py.
  - *Evita:* No marques una tarea como hecha sin un test en verde. No saques el valor esperado de lo que el código hace ahora: sácalo del requisito. No ignores un aviso de deprecación: corrígelo o anótalo como Deuda Técnica. No des por accesible lo que solo ha pasado axe: lo no probado va como «sin comprobar». Si un enfoque falla y lo reviertes, regístralo en la Rejection Memory antes de probar otro.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Test → Build (TRIGGERS) — *si:* Algún test o Eval falla.
- Test → Simplify (PROVIDES_INPUT_FOR) — *si:* Todos los tests y Evals pasan (o el usuario sabe cuáles no y lo ha aceptado), cada requisito con ID de la tarea está demostrado y test-audit.py no deja avisos sin motivo.

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Build ↩ Test (LEADS_TO) — *si:* La porción está implementada, compila o se ejecuta sin errores y está anotada en CHANGELOG.md.
- Simplify ↩ Build (TRIGGERS) — *si:* La revisión deja un hallazgo Crítico que exige cambiar el comportamiento del código, o un refactor rompe los tests.
- Simplify → Ship (CONVERGES_TO) — *si:* Cero hallazgos Crítico (incluidos los WCAG 2.2 A/AA si hay interfaz), dbv-lint.py sin errores (si aplica) y tests en verde tras el refactor.

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->
