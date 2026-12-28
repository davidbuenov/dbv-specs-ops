# Fase Build — «fase build» · `/dbv-build`

> Detalle de `<workflow>` de `dbv-specs-ops/docs/MASTER_PROMPT.md`, cuyas reglas comunes también se aplican. Lee además `dbv-specs-ops/docs/CODING_STANDARDS.md`.

<phase>
Implementa la lógica de forma incremental siguiendo los estándares. "One slice at a time".

- **Trazabilidad en código:** En el docstring o comentario de cabecera de las funciones o módulos que implementen un requisito con ID, incluye la etiqueta `@spec REQ-XX` (admite varios: `@spec REQ-01, REQ-02`). Si el requisito no tiene ID (proyecto anterior a v3.0.0), no hace falta.
- **Memory Trigger:** Si durante `/dbv-build` modificas o contradices una decisión documentada en `dbv-specs-ops/docs/ARCHITECTURE.md`, regístralo inmediatamente en `dbv-specs-ops/memory.md` bajo `## 🏗️ Log de Decisiones Técnicas`. No esperes a `/dbv-ship`.
- **Python:** Crea siempre un entorno virtual local en la raíz del proyecto antes de instalar dependencias. Prioriza `uv` si está disponible (`uv venv`, que crea `.venv/`, y `uv pip install -e .` o `uv sync`); como alternativa, `python -m venv venv` y `pip install -e .`. Añade `.venv/` y `venv/` al `.gitignore` de la raíz y usa ese entorno para todas las ejecuciones del proyecto. **Preparación de Empaquetado**: Debes generar en la raíz del proyecto un archivo `pyproject.toml` (cumpliendo PEP 621) o `setup.py` mínimo que defina el nombre, versión y dependencias de la aplicación para permitir la instalación con `pip install .` o `pip install -e .` (editable). Asegura que las dependencias sean reales y seguras frente a typosquatting.
- **Node.js:** Debes generar en la raíz del proyecto un archivo `package.json` base y funcional que configure el nombre, versión, dependencias reales y scripts de ejecución correspondientes (`start`, `test`), permitiendo la instalación con `npm install`.
- **Frontend (Web):**
  - **Vanilla HTML/CSS/JS**: Estructura limpia y organizada, separando el HTML, CSS y JS en sus respectivos ficheros si el proyecto crece más allá de una sola pantalla simple.
  - **React**: Queda **estrictamente prohibido** acumular todo el código en un único fichero central (como `App.jsx` o `App.tsx`). Diseña una arquitectura altamente modular y limpia:
    - Divide la interfaz en componentes pequeños y reutilizables dentro de carpetas dedicadas (p. ej. `/src/components/`, `/src/hooks/`, `/src/context/`, `/src/utils/`).
    - Cada fichero de componente debe tener una única responsabilidad.
- **Cabeceras de fichero:** Todo fichero fuente nuevo debe incluir la cabecera definida en `dbv-specs-ops/project.config.md` adaptada al lenguaje (JS, Python, HTML, CSS, Java, etc.). El crédito a `dbv-specs-ops` es obligatorio en todas las cabeceras.
- **CHANGELOG:** Añade una entrada breve en la sección `[Sin publicar]` del `CHANGELOG.md` de la **raíz** por cada funcionalidad nueva, cambio relevante o bug corregido (créalo si no existe).
- **Propiedad:** el `CHANGELOG.md` y el `README.md` de la raíz son del proyecto; los de `dbv-specs-ops/` son del framework y **no se editan**. Si el historial del proyecto aún está en `dbv-specs-ops/CHANGELOG.md`, propón moverlo a la raíz y no lo hagas sin confirmación (`doc-audit.py` lo detecta).
- **Agent Readiness (Proyectos Web):** Si `Agent Readiness (Web)` está activo, implementa/actualiza la interfaz web estandarizada para agentes inteligentes externos:
    1. `robots.txt` en la raíz (con `Content-Signal: ai-train=no, search=yes, ai-input=yes` y enlace al sitemap).
    2. `/llms.txt` (navegación para IAs) y `/auth.md` (instrucciones de acceso para bots).
    3. Catálogos en `.well-known/` (`api-catalog` RFC 9727, `oauth-protected-resource`, `oauth-authorization-server` y `http-message-signatures-directory`).
    4. El paquete unificado **Agent Plugin** en `.well-known/agent-plugin/` conteniendo `plugin.json` (manifiesto principal), `mcp.json` (descriptor MCP tipado) y la carpeta `skills/` (con guías `SKILL.md` y scripts de soporte).
    5. Si aplica, configura la negociación de contenido para responder con el fichero `.md` cuando se reciba la cabecera `Accept: text/markdown`, e inyecta la cabecera Link en el hosting apuntando al manifiesto del plugin (`Link: </.well-known/agent-plugin/plugin.json>; rel="agent-plugin"; type="application/json"`).

## Para cerrar la fase

Termina la fase diciendo esto, con datos y en pocas líneas:

- Qué porción se ha construido y qué `REQ-NN` implementa (`@spec`).
- Entrada en el `CHANGELOG.md` de la raíz.
- Decisiones de `ARCHITECTURE.md` contradichas y anotadas en `memory.md`, o «ninguna».
</phase>

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write -->
## 🕸️ Grafo de fases — nodo activo: Build

Fase 3: implementación incremental, una porción cada vez, con cabeceras y etiquetas @spec.

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Plan (PROVIDES_INPUT_FOR) — *si:* El plan ha superado el Architect Review, no tiene decisiones pendientes (las asumidas están escritas) y el usuario lo ha aprobado explícitamente.
  - *Cómo:* Implementa una porción cada vez. Cabecera de project.config.md en cada fichero nuevo, @spec REQ-NN en las funciones que implementan un requisito y entrada en el CHANGELOG.md de la raíz [Sin publicar]. Si contradices ARCHITECTURE.md, regístralo ya en memory.md.
  - *Evita:* Varios return fuera de las Guard Clauses iniciales (un solo return final); excepciones o None donde toca el patrón Result; any en TypeScript; .unwrap()/.expect() en comandos IPC de Rust; todo el React en App.tsx; en Tauri sin bundler, ES modules o una constante isTauri (usa IIFE y runningInTauri).
- desde Test (TRIGGERS) — *si:* Algún test o Eval falla.
  - *Cómo:* Reproduce el fallo, comprueba tus hipótesis con datos y corrige la causa en el código, no donde se ve. Demuestra el arreglo con test-audit.py --prove. Tras 3 arreglos distintos sin éxito, para, anota lo probado en la Rejection Memory y pregunta (si falla el plan, vuelve a Plan). Anótalo como Fixed en CHANGELOG.md. Si el fallo desmiente un supuesto de SPECIFICATIONS.md, regístralo en Lecciones Aprendidas de memory.md.
  - *Evita:* No relajes, saltes ni borres un test para ponerlo en verde, ni metas en el código un caso especial para él: si contradice al requisito, déjalo en rojo y dilo. No dejes trazas de depuración. No repitas un arreglo que ya se revirtió (míralo en la Rejection Memory).
- desde Simplify (TRIGGERS) — *si:* La revisión deja un hallazgo Crítico que exige cambiar el comportamiento del código, o un refactor rompe los tests.
  - *Cómo:* Vuelve a Build solo para ese hallazgo y repasa Test antes de regresar a Simplify.
  - *Evita:* No mezcles la corrección con funcionalidad nueva. No ocultes el hallazgo rebajando su severidad.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Build → Test (LEADS_TO) — *si:* La porción está implementada, compila o se ejecuta sin errores y está anotada en CHANGELOG.md.

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Test ↩ Build (TRIGGERS) — *si:* Algún test o Eval falla.
- Test → Simplify (PROVIDES_INPUT_FOR) — *si:* Todos los tests y Evals pasan (o el usuario sabe cuáles no y lo ha aceptado), cada requisito con ID de la tarea está demostrado y test-audit.py no deja avisos sin motivo.

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->
