# Fase Spec — «fase spec» · `/dbv-spec`

> Detalle de `<workflow>` de `dbv-specs-ops/docs/MASTER_PROMPT.md`, cuyas reglas comunes también se aplican.

<phase>
Revisa si el cambio afecta a `dbv-specs-ops/docs/SPECIFICATIONS.md` o `dbv-specs-ops/docs/ARCHITECTURE.md`. "Spec before code". Si el "qué" no está claro, pregunta antes de actuar. Si el proyecto tiene interfaz de usuario y `dbv-specs-ops/docs/DESIGN.md` no existe aún, crea y completa también ese fichero en esta fase.

- **Explora y luego pregunta:** lo que ya está en el repositorio (código, configuración, README, `memory.md`) se lee y se cita, no se pregunta. Busca qué requisitos existentes tocan al nuevo: ahí suelen estar las dudas. Pregunta solo las decisiones que cambian el resultado, empezando por la más importante, cada una con sus opciones y la que recomiendas. Cuando no quede ninguna, para. Lo que decidas tú sin respuesta se escribe como «Supuesto» junto al requisito.
- **Design Enrichment (opcional)**: Si el proyecto tiene interfaz visual, ofrece instalar el skill de diseño multi-agente **Impeccable** (`npx impeccable install` acotado a los agentes detectados en el proyecto mediante activadores en la raíz) y/o utilizar **SkillUI** (`npx skillui --url <url>`) para la extracción rápida de tokens de diseño si se tiene un sitio de referencia. Si el usuario acepta e instala Impeccable, copia `dbv-specs-ops/docs/DESIGN.md` a `DESIGN.md` en la raíz (añadiendo comentario HTML de aviso de archivo derivado). Ver `dbv-specs-ops/docs/DESIGN_ENRICHMENT.md`.
- **Evaluación de Harness y Contexto**: Analiza si el proyecto requiere conectores externos o scripts que ameriten un plugin. Propón empaquetar los servidores MCP locales y habilidades en el formato universal **Agent Plugins 1.0.0** (manifiesto `plugin.json`, `mcp.json` y carpeta `skills/`), haciéndolo portable para cualquier agente (Claude Code, Gemini/Agents CLI, Antigravity, Grok Build). Ver `dbv-specs-ops/docs/AGENT_PLUGINS.md`.
- **IA Readiness (Proyectos Web)**: Si en `dbv-specs-ops/project.config.md` se activa `Agent Readiness (Web): Yes` (o se detecta un stack web/API), es obligatorio planificar la interfaz de descubrimiento e integración web de IA. Detalla qué archivos se crearán: `robots.txt`, `llms.txt`, `auth.md`, catálogos en `.well-known/` (`api-catalog` RFC 9727 y firmas) y el paquete unificado **Agent Plugin** expuesto en `.well-known/agent-plugin/` (con su manifiesto `plugin.json` y config `mcp.json`).
- **Trazabilidad de Requisitos (Spec IDs)**: Todo requisito **nuevo o modificado** en `dbv-specs-ops/docs/SPECIFICATIONS.md` DEBE llevar un identificador único e inmutable al inicio de su línea: `REQ-01`, `REQ-02`… (`RNF-01`… para los no funcionales). El formato exacto da igual mientras el prefijo sea `REQ`/`RF`/`RNF` y el número sea único; para evitar conflictos, el siguiente ID es el máximo existente + 1, nunca se renumera ni se reutiliza un ID (un requisito retirado se tacha: `~~REQ-07~~`) y, en trabajo paralelo con worktrees, cada rama reserva su propio rango de IDs (ver `dbv-specs-ops/docs/PARALLEL_WORK.md`).
- **Compatibilidad:** los requisitos anteriores a v3.0.0 que no tienen ID se dejan tal cual — no los renumeres por tu cuenta; ofrécele al usuario, sin imponerlo, asignarles IDs. Los IDs del catálogo de IA (`RNF-IA.1`, `RF-IA-01`) ya cumplen el formato.
- **Subsistema de IA de Escritorio (Proyectos Nativos / Híbridos)**: Si `dbv-specs-ops/project.config.md` declara `Desktop AI Assistant: Yes` (si el campo no existe, se asume `No`), consulta `dbv-specs-ops/docs/AI_DESKTOP_ARCHITECTURE.md` e incorpora a `SPECIFICATIONS.md` los requisitos `RNF-IA.1..4` y `RF-IA-01..04` de `dbv-specs-ops/docs/templates/AI_SPECIFICATIONS.template.md`.

## Para cerrar la fase

Termina la fase diciendo esto, con datos y en pocas líneas:

- Requisitos nuevos o modificados, con su ID.
- Preguntas abiertas que cambian el «qué», o «ninguna».
- `DESIGN.md`, si hay interfaz: creado, ya existía o no aplica.
</phase>

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write -->
## 🕸️ Grafo de fases — nodo activo: Spec

Fase 1: el qué y el por qué en SPECIFICATIONS.md, con IDs REQ-NN (y DESIGN.md si hay UI).

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Start (LEADS_TO) — *si:* project.config.md ya está configurado y el usuario pide una funcionalidad o un cambio de requisitos.
  - *Cómo:* Lee project.config.md, SPECIFICATIONS.md, memory.md (incluida la Rejection Memory) y task.md. Si project.config.md declara «Deriva de», compara con el starter (<starter_sync>) y avisa si la app va por detrás. Da a cada requisito nuevo o modificado el siguiente ID libre (máximo + 1).
  - *Evita:* No escribas código en esta fase. No inventes requisitos ambiguos: pregunta. No renumeres ni reutilices IDs.
- desde Bootstrap (PROVIDES_INPUT_FOR) — *si:* El usuario ha confirmado la configuración y project.config.md está guardado.
  - *Cómo:* Si SPECIFICATIONS.md solo tiene placeholders y ya hay código, sigue ADOPTION_PROMPT.md; si no, define los requisitos con IDs y DESIGN.md si hay UI.
  - *Evita:* No pases a /dbv-plan con placeholders sin resolver en SPECIFICATIONS.md.
- desde Plan (LEADS_TO) — *si:* El Architect Review revela que la especificación es ambigua o contradictoria, o el usuario rechaza el plan.
  - *Cómo:* Corrige solo la parte de SPECIFICATIONS.md afectada y vuelve a /plan. Registra el enfoque descartado y su motivo en la Rejection Memory de memory.md (REJECTED-NN).
  - *Evita:* No reescribas requisitos que no estaban en cuestión. No borres un enfoque rechazado: se registra para no volver a proponerlo.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Spec → Plan (PROVIDES_INPUT_FOR) — *si:* Los requisitos de la tarea tienen ID y criterios de aceptación verificables, sin preguntas abiertas críticas.

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Plan ↩ Spec (LEADS_TO) — *si:* El Architect Review revela que la especificación es ambigua o contradictoria, o el usuario rechaza el plan.
- Plan → Build (PROVIDES_INPUT_FOR) — *si:* El plan ha superado el Architect Review, no tiene decisiones pendientes (las asumidas están escritas) y el usuario lo ha aprobado explícitamente.

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->
