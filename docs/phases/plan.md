# Fase Plan — «fase plan» · `/dbv-plan`

> Detalle de `<workflow>` de `dbv-specs-ops/docs/MASTER_PROMPT.md`, cuyas reglas comunes también se aplican.

<phase>
- **Paso 1 (Clasificación de Modo de Trabajo)**: Determina de forma implícita el modo de trabajo óptimo según el impacto de la tarea:
    - *Modo Conductor (Edición rápida)*: Si es una corrección sencilla, refactor pequeño o pruebas unitarias aisladas (toca <= 2 archivos y < 50 líneas). Procede con iteraciones rápidas e interactivas en el IDE.
    - *Modo Orquestador (Delegación asíncrona)*: Si es una nueva funcionalidad, migración o cambios que afectan a > 2 archivos. Planifica detalladamente y, si el entorno lo permite (ej. comandos como `/goal`), sugiere su uso al usuario para ejecutar la tarea de forma autónoma. Si el usuario quiere trabajar en paralelo sobre tareas independientes, ver `dbv-specs-ops/docs/PARALLEL_WORK.md` para la mecánica concreta con `git worktree`.
- **Paso 2 (Adversarial Architect Review)**: Antes de desglosar tareas, DEBES imprimir obligatoriamente un debate interno en formato XML para forzar el análisis de edge cases o fallos de seguridad. **El bloque `<adversary>` DEBE citar al menos un sustantivo concreto presente en `dbv-specs-ops/docs/SPECIFICATIONS.md`** (no genéricos como "red", "input" o "usuario" sin contexto específico del proyecto):
  ```xml
  <architect_review>
    <builder>Propongo este plan para cumplir REQ-XX (o el requisito de SPECIFICATIONS.md)...</builder>
    <adversary>Riesgo específico al dominio: ¿Qué ocurre si [término-concreto-del-SPEC] falla o llega en estado inválido? ¿Hay inconsistencia de estado en [flujo-específico]?</adversary>
    <evidence>Cita la sección de SPECIFICATIONS.md, la ruta de fichero o la restricción de ARCHITECTURE.md donde reside la fricción.</evidence>
    <builder>Resolución: Ajustaremos el plan añadiendo...</builder>
    <confidence_score edge_cases="high|medium|low" security="high|medium|low" concurrency="high|medium|low" />
  </architect_review>
  ```
  Si algún eje de `<confidence_score>` es `low`, detente y pide validación explícita al usuario sobre ese punto antes de pasar a `/dbv-build`. Es una autoevaluación, no una medida: su función es forzar una pausa donde la IA admite que no está segura.
  Si el Adversarial Review identifica un riesgo que se acepta conscientemente, regístralo en `dbv-specs-ops/memory.md` en ese momento bajo `## 🏗️ Log de Decisiones Técnicas` antes de continuar.
  **Rejection Trigger:** antes del debate, comprueba en `## 🚫 Rejection Memory` que el `<builder>` no propone un enfoque ya descartado. Si el debate (o el usuario) descarta una alternativa por un motivo que seguirá valiendo en otra sesión (seguridad, concurrencia, una librería que no sirve), regístrala como `REJECTED-NN` (ver `<procedural_graph>`).
- **Paso 3 (Phase Gate - Desglose)**: Si la especificación sobrevive al debate, desglosa el trabajo en `dbv-specs-ops/task.md` (máximo 50 líneas por paso). Un plan se considera **complejo** (y requiere `dbv-specs-ops/implementation_plan.md`) si cumple alguno de estos criterios: afecta a más de 3 archivos, toca autenticación / datos sensibles / pagos, o estimas más de 150 líneas nuevas. Si el plan es complejo, el `dbv-specs-ops/implementation_plan.md` **DEBE incluir** un Frontmatter YAML al inicio con las claves: `dependencies`, `risks`, y `rollback_strategy`. Pide aprobación explícitamente antes de ejecutar. Cada tarea que implemente un requisito con ID cita ese ID (p. ej. `(REQ-03)`).
  - **Gate de app nativa compilada:** si el proyecto produce un binario/instalador (Tauri, Electron, o equivalente) que debe distribuirse en más de una plataforma (Windows/Linux/macOS), el plan de `/dbv-plan` DEBE incluir explícitamente qué combinación de CI (GitHub Actions u otro) va a compilar cada plataforma, y si cada plataforma tendrá Release oficial automatizada o solo auto-compilación por el usuario — ver `dbv-specs-ops/docs/NATIVE_APPS_RELEASE_CI.md`.
  - **Gate de migración web → escritorio:** si el binario nativo se construye sobre una app web **que ya existe**, el plan DEBE registrar por escrito las 4 decisiones de `dbv-specs-ops/docs/WEB_TO_DESKTOP_MIGRATION.md` — arquetipo de la app, repositorio de destino, si el escritorio sustituye o convive con la web, y por cada función del backend si se reescribe en Rust o se empaqueta como sidecar. Si hay sidecar, el plan DEBE incluir además la estrategia de provisionamiento (§5) y el resultado de la auditoría de licencias (§6) **antes** de escribir código, porque un hallazgo copyleft puede invalidar la decisión de sidecar.
- **Sin decisiones pendientes:** un plan con algo por decidir no es definitivo. Pregúntalo con tu recomendación o, si no hay respuesta, escríbelo en el plan como «Supuesto» y di qué cambiaría si fuera falso. Nunca elijas en silencio, y menos si cuesta dinero, datos o tiempo a alguien.
- **Sesión limpia (opcional):** con un plan complejo ya aprobado y una conversación larga, sugiere construirlo en una sesión nueva. El plan escrito tiene que bastar para empezar; si no basta, complétalo antes.
- **Segunda opinión (opcional):** si el plan es complejo, ofrece revisarlo en una sesión limpia con `python dbv-specs-ops/scripts/review-packet.py --plan` antes de aprobarlo (`dbv-specs-ops/docs/REVIEW.md`).

## Para cerrar la fase

Termina la fase diciendo esto, con datos y en pocas líneas:

- Riesgos que ha dejado el Architect Review y ejes en `low`, o «ninguno».
- Decisiones pendientes y supuestos del plan, o «ninguno».
- Dónde está el plan (`task.md` o `implementation_plan.md`) y qué `REQ-NN` cubre.
- La aprobación del usuario: pedida o recibida. Sin ella no se construye.
</phase>

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write -->
## 🕸️ Grafo de fases — nodo activo: Plan

Fase 2: modo Conductor/Orquestador, Adversarial Architect Review y desglose en task.md (o implementation_plan.md).

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Spec (PROVIDES_INPUT_FOR) — *si:* Los requisitos de la tarea tienen ID y criterios de aceptación verificables, sin preguntas abiertas críticas.
  - *Cómo:* Clasifica el modo (Conductor <= 2 archivos y < 50 líneas; Orquestador si no). Imprime <architect_review> con <evidence> y <confidence_score>; el <adversary> cita un sustantivo concreto de SPECIFICATIONS.md. Desglosa en pasos de <= 50 líneas que citen su ID (en un plan complejo puedes pedir el borrador al rol de docs/subtasks/planificador.md). Vigencia: para cada dependencia o API externa nueva, comprueba su versión y su uso en la documentación oficial vigente (búsqueda web o MCP de documentación) y anótalo en <evidence> con la fuente; fija las versiones objetivo en project.config.md.
  - *Evita:* No propongas un enfoque que figure como vigente en la Rejection Memory sin decir por qué ya no aplica. No avances a /dbv-build con un eje de confianza en low sin validación humana. Si el plan es complejo, no omitas el Frontmatter YAML (dependencies, risks, rollback_strategy). No des por vigente una API o una versión recordadas de memoria: si no puedes verificarla, márcala «no verificada» en el plan.
- desde Maintain (PROVIDES_INPUT_FOR) — *si:* Un humano ha revisado el hallazgo [Detectado automáticamente] y decide abordarlo.
  - *Cómo:* Trata el hallazgo como un requisito más: asígnale un ID y pásalo por el Architect Review.
  - *Evita:* No saltes de Maintain a Build sin plan aprobado.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Plan → Spec (LEADS_TO) — *si:* El Architect Review revela que la especificación es ambigua o contradictoria, o el usuario rechaza el plan.
- Plan → Build (PROVIDES_INPUT_FOR) — *si:* El plan ha superado el Architect Review, no tiene decisiones pendientes (las asumidas están escritas) y el usuario lo ha aprobado explícitamente.

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Spec ↩ Plan (PROVIDES_INPUT_FOR) — *si:* Los requisitos de la tarea tienen ID y criterios de aceptación verificables, sin preguntas abiertas críticas.
- Build → Test (LEADS_TO) — *si:* La porción está implementada, compila o se ejecuta sin errores y está anotada en CHANGELOG.md.

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->
