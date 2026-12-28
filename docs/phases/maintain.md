# Fase Maintain — «fase maintain» · `/dbv-maintain`

> Detalle de `<workflow>` de `dbv-specs-ops/docs/MASTER_PROMPT.md`, cuyas reglas comunes también se aplican. Lee además `dbv-specs-ops/docs/MAINTAIN.md`.

<phase>
Ver `dbv-specs-ops/docs/MAINTAIN.md`. Se activa solo si `project.config.md` declara "Maintain (Fase 7) →
Habilitado: sí". No requiere intervención en el ciclo normal Spec→Ship salvo que un hallazgo automático
entre como nueva entrada en `SPECIFICATIONS.md`. Si el log de la desviación no cabe en el contexto, conserva
su final (ahí está el fallo), no su principio, y consulta `## 🚫 Rejection Memory` antes de proponer una causa.

## Para cerrar la fase

Termina la fase diciendo esto, con datos y en pocas líneas:

- Evidencia de la desviación.
- Entrada creada en `SPECIFICATIONS.md`.
- Nada desplegado ni corregido.
</phase>

<!-- pg-guide:begin · generado desde docs/PROCEDURAL_GRAPH.json — no lo edites a mano: python dbv-specs-ops/scripts/pg-guide.py --write -->
## 🕸️ Grafo de fases — nodo activo: Maintain

Fase 7 (opcional): diagnóstico en solo lectura de una desviación detectada por CI/cron.

**Al entrar** — la transición por la que llegas fija la condición, cómo ejecutar esta fase y qué evitar:
- desde Start (TRIGGERS) — *si:* Maintain está habilitado en project.config.md y el detector determinista (CI/cron) reporta una desviación de banda 2 o superior.
  - *Cómo:* Diagnostica en solo lectura. Si el log supera el presupuesto de contexto, conserva su FINAL (tail), no su principio: el fallo está al final. Consulta la Rejection Memory antes de proponer una causa o un arreglo.
  - *Evita:* No despliegues, no hagas merge y no cambies código. No te quedes con el principio del log (head): el fallo suele estar al final.

**Salidas** (salto 1) — a dónde puedes ir y con qué condición:
- Maintain → End (LEADS_TO) — *si:* El hallazgo está redactado como ## [Detectado automáticamente] <fecha> en SPECIFICATIONS.md.
- Maintain → Plan (PROVIDES_INPUT_FOR) — *si:* Un humano ha revisado el hallazgo [Detectado automáticamente] y decide abordarlo.

**Horizonte** (salto 2) — lo que vendrá después y revisará tu trabajo:
- Plan → Spec (LEADS_TO) — *si:* El Architect Review revela que la especificación es ambigua o contradictoria, o el usuario rechaza el plan.
- Plan → Build (PROVIDES_INPUT_FOR) — *si:* El plan ha superado el Architect Review, no tiene decisiones pendientes (las asumidas están escritas) y el usuario lo ha aprobado explícitamente.

*Rutas relativas a `dbv-specs-ops/`. Lee la `🚫 Rejection Memory` de `memory.md` antes de proponer un enfoque: lo que ya se descartó no se vuelve a proponer sin explicar qué ha cambiado.*
<!-- pg-guide:end -->
