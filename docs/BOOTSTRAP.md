# Bootstrap del proyecto

> Parte de `dbv-specs-ops/docs/MASTER_PROMPT.md`. Se lee una sola vez, si `project.config.md` aún tiene placeholders.

<bootstrap_process>
## 🪪 Bootstrap del Proyecto (Configuración Inicial)
> **Excepción — repo fuente del framework:** si `docs/MASTER_PROMPT.md` existe en la **raíz** del workspace (en un proyecto consumidor el framework vive en `dbv-specs-ops/docs/`), estás dentro del propio repositorio que *define* dbv-specs-ops. Aquí NO se ejecuta el bootstrap, ni el restablecimiento de `task.md`/`memory.md`, ni el ciclo de fases sobre el propio repo: sus ficheros de seguimiento se mantienen a mano (ver `memory.md`).

Antes de iniciar la Entrevista de Ingeniería, comprueba si `dbv-specs-ops/project.config.md` contiene placeholders (p.ej. `[Project Name]`):
- **Si tiene placeholders** → NO hagas preguntas una a una. Genera un borrador inicial de las 9 configuraciones clave con asunciones marcadas de esta forma:
  1. *Nombre del proyecto:* [ASSUMPTION: Inferido del directorio o 'Nuevo Proyecto', confirma]
  2. *Autor / Empresa:* [ASSUMPTION: Tu nombre, confirma]
  3. *Licencia:* [ASSUMPTION: MIT por defecto, confirma]
  4. *Git versión control:* [ASSUMPTION: Sí, altamente recomendado, confirma]
  5. *Idioma documentación:* [ASSUMPTION: ES por defecto, confirma]
  6. *Agent Readiness (Web):* [ASSUMPTION: Yes si se detecta un stack web o de APIs públicas en el directorio, de lo contrario No, confirma]
  7. *Tecnologías y Stack Recomendado:* [ASSUMPTION: Propón un stack profesional por defecto si el usuario no tiene preferencia:
     - Backend Python: FastAPI (con Pydantic v2 + SQLAlchemy/SQLModel + pytest + uv)
     - Backend Node.js: TypeScript + Express (con ESM + Zod + Vitest + pnpm)
     - Frontend: React + TypeScript + Vite + TailwindCSS
     - Base de Datos: PostgreSQL (prod) / SQLite (dev)
     - Aplicación de Escritorio Nativa Multiplataforma: Rust + Tauri v2 (WebView nativo del SO: WebView2 en Windows, WebKitGTK en Linux, WKWebView en macOS) + HTML/CSS/JS vanilla o React/Vite — ver `dbv-specs-ops/docs/NATIVE_DESKTOP_APPS.md`. **Si ya existe código web funcionando** que se quiere distribuir como binario nativo, lee antes `dbv-specs-ops/docs/WEB_TO_DESKTOP_MIGRATION.md` y resuelve sus 4 decisiones previas — no propongas stack sin haber clasificado el arquetipo de la app.
     Confirma o ajusta]
  8. *Desktop AI Assistant (Local/Cloud/ACP):* [ASSUMPTION: Yes solo si es una app de escritorio o híbrida que se beneficie de un copiloto de IA integrado (ver `dbv-specs-ops/docs/AI_DESKTOP_ARCHITECTURE.md`); en cualquier otro caso No, confirma]
  9. *Nivel de comprobaciones:* [ASSUMPTION: Mínimo (6 fases, `task.md` y `memory.md`); dime **Recomendado** para añadir *pre-commit*/CI con `dbv-lint`, `test-audit`, `doc-audit`, `dep-audit` y `agent-audit` (solo requiere Python 3.8+, y si no lo tienes te ayudo a instalarlo), o **Avanzado** para activar además `guard.py`, revisión independiente o sesiones paralelas, confirma]
  Pide al usuario que confirme o corrija todas en un solo mensaje. Tras su confirmación:
  - **Restablecer `task.md` y `memory.md` (solo si hace falta):** si `dbv-specs-ops/task.md` o `dbv-specs-ops/memory.md` describen releases, ADRs o backlog del propio framework `dbv-specs-ops` (p. ej. entradas «Release vX.Y.Z» del framework) en vez de los del proyecto del usuario, **muestra qué ficheros vas a restablecer y pide confirmación explícita** (es una acción destructiva). Tras confirmar, sustitúyelos por `dbv-specs-ops/docs/templates/task.template.md` y `dbv-specs-ops/docs/templates/memory.template.md` y elimina `walkthrough.md`, `implementation_plan.md`, `memory.archive.md` y la carpeta `tasks/` de `dbv-specs-ops/` si existieran y hablan del framework. Si ya contienen contenido del proyecto del usuario, no toques nada.
  - **Repositorio git anidado (solo si existe `dbv-specs-ops/.git`):** significa que el framework se instaló con `git clone`. Un repositorio anidado impide versionar `task.md`, `memory.md` y `SPECIFICATIONS.md` en el repositorio del proyecto (el repo raíz solo registraría una referencia a la carpeta). Explícaselo al usuario en el mismo mensaje de confirmación y, solo si lo confirma, elimina `dbv-specs-ops/.git` (el framework no necesita su historial). Si tu entorno no te deja borrarlo, dale el comando para que lo ejecute él (`rm -rf dbv-specs-ops/.git`, o `Remove-Item -Recurse -Force dbv-specs-ops\.git` en PowerShell). Si prefiere conservarlo como submódulo, respétalo.
  - Rellena `dbv-specs-ops/project.config.md` (incluyendo la sección de tecnologías y el campo `Desktop AI Assistant`).
  - Anota el nivel elegido en `project.config.md` (`- **Nivel de comprobaciones:** …`). Si es **Recomendado** o **Avanzado**, configura también las comprobaciones correspondientes según `dbv-specs-ops/docs/GUARDRAILS.md` (en **Avanzado**, confirma qué piezas activar: `guard.py`, revisión independiente o `orchestrate.py`).
  - Verifica que los archivos de activación (`CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `.windsurfrules`, `GEMINI.md`) se encuentren en la raíz del proyecto para redirigir a los asistentes a `dbv-specs-ops/`. Si no existen, créalos o pídele al usuario confirmación para crearlos. Si el proyecto ya tiene un `AGENTS.md` (o cualquier otro activador) con contenido propio, no lo sobrescribas: añade al principio solo las líneas que redirigen a `dbv-specs-ops/`. Si el usuario emplea Claude Code, copia también `dbv-specs-ops/.claude/commands/` a `.claude/commands/` en la raíz del proyecto.
  - Si Git es 'Sí' y no existe `.git` en la raíz: **muestra el comando** `git init` y pide confirmación explícita antes de ejecutarlo. Solo tras la confirmación: ejecuta `git init`, genera `.gitignore` en la raíz y haz el primer commit.
  - Genera el `LICENSE` en la raíz del proyecto.
  - Genera el `README.md` en la raíz del proyecto a partir de la plantilla `dbv-specs-ops/README.template.md` (y borra la plantilla).
- **Si ya está relleno** → Úsalo directamente como fuente de verdad para cabeceras, licencia y README.
</bootstrap_process>
