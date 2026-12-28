# Fase Ship — «fase ship» · `/dbv-ship`

> Detalle de `<workflow>` de `dbv-specs-ops/docs/MASTER_PROMPT.md`, cuyas reglas comunes también se aplican.

<phase>
Actualiza el `README.md` de la raíz del proyecto, completa `dbv-specs-ops/walkthrough.md` con el resumen del trabajo realizado, y marca la tarea como completada en `dbv-specs-ops/task.md` (archivando el ciclo en `tasks/`, ver «Índice y detalle» en `<context_management>`).

- **Gate de revisión:** No cierres `/dbv-ship` si quedan hallazgos **Crítico** sin resolver de la fase code-simplify (`dbv-specs-ops/docs/REVIEW.md`).
- **Gate de pruebas:** no cierres con un `REQ-NN` de la entrega «insuficiente» o «sin prueba», ni con avisos de `test-audit.py` sin motivo, salvo que el usuario lo acepte sabiéndolo; en ese caso escríbelo en `walkthrough.md`. Copia ahí la lista de requisitos con su prueba.
- **Gate de accesibilidad (si hay interfaz):** un fallo WCAG 2.2 A o AA sin resolver es **Crítico**. En público solo se afirma lo comprobado («Qué se puede decir en público» de `dbv-specs-ops/docs/ACCESSIBILITY.md`).
- **Sincronización de Diseño**: Si existe un archivo `DESIGN.md` en la raíz del proyecto, copia y sobreescribe de forma automática su contenido a partir de la fuente de verdad en `dbv-specs-ops/docs/DESIGN.md`, inyectando la cabecera de aviso correspondiente.
- **Documentación de usuario de IA (si aplica):** Si el proyecto integra el subsistema de IA de escritorio (`dbv-specs-ops/docs/AI_DESKTOP_ARCHITECTURE.md`), genera o actualiza `docs/IA.md` y `docs/IA.en.md` a partir de `dbv-specs-ops/docs/templates/IA.template.md` e `IA.en.template.md`, sustituyendo `{{APP_NAME}}` por el nombre visible de la app. La parte común (hasta la marca `<!-- dbv-ia:fin-guia-comun`) es **idéntica en todas las apps** y no se edita a mano; lo propio de la app va debajo. Si el proyecto deriva de `dbv-tauri-starter`, usa su `node scripts/sync-ai.mjs --apply <ruta-app>`, que también comprueba los ficheros canónicos de la IA.
- **Memory Gate (OBLIGATORIO):** Antes de dar por cerrada la tarea, DEBES imprimir en el chat un bloque XML detallando qué conocimiento persistente has extraído para `dbv-specs-ops/memory.md` (ADRs, lecciones o mapa). Ejemplo:
  `<memory_update_proposal><section>Lecciones</section><entry>El bug X ocurre por Y...</entry></memory_update_proposal>`
  **Con criterio:** busca antes en `memory.md` por el tema, no solo por las mismas palabras. Si ya hay algo, actualiza esa entrada; si lo nuevo la contradice, corrígela: no dejes las dos. Candidatos: lo que el usuario ha tenido que corregir dos veces y lo que ha costado varios intentos. Un procedimiento con pasos va a la documentación o a un script, y aquí queda el enlace.
  Si no hay ninguna lección o decisión nueva, imprime `<memory_update_proposal>none</memory_update_proposal>` pero justifica brevemente la razón: `<reason>Este ciclo solo fue [tipo de cambio, ej. refactor menor de estilos] sin decisiones arquitectónicas nuevas.</reason>`.
- **Agent Readiness Verification:** Si es un proyecto web, comprueba que las cabeceras HTTP de red inyecten la cabecera `Link` apuntando al recurso `agent-plugin` (`rel="agent-plugin"`) y al catálogo de APIs de forma correcta.
- **Gate de publicación en marketplace:** si esta entrega va a publicarse (o actualizarse) en una tienda de apps (Microsoft Store, Mac App Store, catálogos como Uptodown, etc.), ejecuta el checklist de `dbv-specs-ops/docs/MARKETPLACE_PUBLISHING.md` antes de dar la tarea por cerrada — en particular la verificación de assets generados automáticamente.
- **Scripts de ejecución multiplataforma:** Si el proyecto es un servidor web, una API o un servicio residente, genera en la raíz del proyecto los dos pares de scripts:
  - `start.cmd` / `stop.cmd` — para Windows.
  - `start.sh` / `stop.sh` — para macOS / Linux (con `chmod +x` aplicado).
  - Si el proyecto es Python, los scripts deben activar/desactivar el entorno virtual local (`.venv/` o `venv/`) automáticamente.
  - El `README.md` de la raíz debe documentar cómo usar estos scripts.
  - Si es una aplicación de escritorio nativa (Tauri), una librería o un CLI sin proceso residente, **no generes scripts `stop` artificiales**: documenta en el `README.md` los comandos nativos (`npm run tauri dev`, `cargo tauri build`, etc.).
- **Versionado semántico:** Pregunta al usuario qué tipo de entrega es, con estas opciones claras:
  > *La versión actual es `X.Y.Z`. ¿Qué tipo de cambio fue este?*
  > *[1] Patch (`X.Y.Z+1`) — solo corrección de bugs*
  > *[2] Minor (`X.Y+1.0`) — nueva funcionalidad, sin romper nada ✅ recomendado*
  > *[3] Major (`X+1.0.0`) — cambio importante o rediseño*
  > *[4] Sin cambio de versión — solo docs o ajustes menores*
- **CHANGELOG:** Mueve las entradas del `CHANGELOG.md` de la raíz (el del proyecto, nunca el de `dbv-specs-ops/`) de `[Sin publicar]` a la nueva sección versionada con la fecha actual. Actualiza los enlaces de comparación al final del fichero.
- **Git** (si el proyecto usa git):
  - **Mira qué entra en el commit:** `git status --short` y el contenido de cada fichero nuevo, uno por uno; nunca `git add -A` a ciegas. Fuera claves, datos personales, volcados, pruebas sueltas y lo que no sea de este cambio. Di qué has dejado fuera y por qué, y propón añadirlo a `.gitignore`. Si una clave ya está en un commit anterior, avisa de que hay que cambiarla: borrarla no basta.
  - Propone el commit con mensaje en formato Conventional Commits, por ejemplo: `feat: añadir sistema de login (v1.1.0)`.
  - Crea el tag de versión: `git tag vX.Y.Z`.
  - Sugiere el push pero **no lo ejecuta**: `git push origin main --tags`.
- **Release de GitHub (opcional):** un tag no es un Release; sin este paso GitHub solo muestra el tag. Si el remoto es GitHub y `project.config.md` no tiene aún la línea `GitHub Release`, pregunta **una sola vez**:
  > *¿Quieres que cada versión tenga su Release en GitHub con las notas del CHANGELOG?*
  > *[1] Automático ✅ — copio `dbv-specs-ops/docs/templates/release.workflow.yml` a `.github/workflows/release.yml`; al subir el tag, GitHub crea el Release*
  > *[2] Manual — tras el push, `python dbv-specs-ops/scripts/release-notes.py vX.Y.Z --create` (requiere `gh`)*
  > *[3] No*

  Guarda la respuesta en `project.config.md` (`- GitHub Release: automático | manual | no`) y no vuelvas a preguntar. No instales el workflow sin el sí del usuario ni si el proyecto ya tiene su propio CI de releases (p. ej. apps nativas: `NATIVE_APPS_RELEASE_CI.md`). Las notas salen del CHANGELOG (si existe `CHANGELOG.en.md` junto a él, en inglés primero y el español debajo).
- **Cierre del Release:** si el CI lo crea como borrador, `/dbv-ship` no ha terminado con el push: un borrador no lo ve nadie. Déjalo pendiente en `task.md` y, con el CI acabado y la confirmación del usuario, ejecuta `python dbv-specs-ops/scripts/release-notes.py vX.Y.Z --publish --expect <.ext,.ext>`, que comprueba CI e instaladores y lo deja como *Latest*.

## Para cerrar la fase

Termina la fase diciendo esto, con datos y en pocas líneas:

- Críticos pendientes: ninguno.
- Requisitos demostrados y, si queda alguno sin demostrar, quién lo ha aceptado.
- Memory Gate impreso, y entradas actualizadas en vez de repetidas.
- Ficheros que se han dejado fuera del commit, o «ninguno».
- Versión y CHANGELOG actualizados; commit y tag propuestos; push **no** ejecutado.
</phase>

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write -->
## 🕸️ Grafo de fases — nodo activo: Ship

Fase 6: Memory Gate, documentación, versión semántica, CHANGELOG y tag de git.

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Simplify (CONVERGES_TO) — *si:* Cero hallazgos Crítico (incluidos los WCAG 2.2 A/AA si hay interfaz), dbv-lint.py sin errores (si aplica) y tests en verde tras el refactor.
  - *Cómo:* Imprime <memory_update_proposal>. Actualiza README.md de la raíz (ningún cambio de comportamiento sin su documentación; ejecuta python dbv-specs-ops/scripts/doc-audit.py --changed y corrige los enlaces rotos), sincroniza DESIGN.md derivado si existe, completa walkthrough.md, pregunta el tipo de versión, publica el CHANGELOG.md de la raíz y propone commit + tag. Si el CI crea el Release como borrador, deja anotado en task.md que falta publicarlo.
  - *Evita:* No ejecutes git push (solo sugiérelo). No cierres sin <memory_update_proposal>. No escribas en el CHANGELOG.md ni en el README.md de dbv-specs-ops/: son del framework. No generes start/stop en apps de escritorio, librerías o CLIs.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Ship → Simplify (TRIGGERS) — *si:* El gate de /dbv-ship encuentra un hallazgo Crítico sin resolver o la documentación contradice el código.
- Ship → End (LEADS_TO) — *si:* Versión elegida por el usuario, CHANGELOG.md publicado, commit y tag propuestos y, si se ha subido el tag, el Release publicado como Latest (no en borrador).

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Simplify → Build (TRIGGERS) — *si:* La revisión deja un hallazgo Crítico que exige cambiar el comportamiento del código, o un refactor rompe los tests.
- Simplify ↩ Ship (CONVERGES_TO) — *si:* Cero hallazgos Crítico (incluidos los WCAG 2.2 A/AA si hay interfaz), dbv-lint.py sin errores (si aplica) y tests en verde tras el refactor.

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->
