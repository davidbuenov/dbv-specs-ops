# Backlog - dbv-specs-ops

> Índice: aquí solo lo vivo, en una línea. El detalle está en `tasks/`; ábrelo solo si trabajas en ese tema.

## ⏭️ En curso: v3.3.0 (rama `portabilidad-puertas`)

Detalle: [tasks/2026-12-12-v3.3.0.md](tasks/2026-12-12-v3.3.0.md). Regla para no engordar: nada nuevo sin un eval que lo justifique.

- [x] Verificar los scripts en real (`dep-audit --online`, `guard.py` en Claude Code, `orchestrate`) y corregir lo que fallaba.
- [x] Incidentes reales de `/ship`: Release en borrador y CHANGELOG mezclado, con tests en `tests/`.
- [x] Recortar `MASTER_PROMPT.md`, compactar `task.md` y `memory.md`, y extender la regla de secretos a los tests.
- [ ] **Medir** sin framework, v3.2.0 y v3.3.0, y publicar los resultados en `docs/BENCHMARKS.md`. Quitar lo que empeore.
- [x] **Antigravity:** probar skills de fase, agentes y `guard.py`; actualizar `docs/PLATFORMS.md` (verificados en sesión real; corregidos `Target` en `guard.py` y ruta `../` en `docs/GUARDRAILS.md`).
- [x] **GitHub Actions:** push de la rama y ver correr `dbv-checks.yml` (PR #1 en borrador: `validate (3.8)` y `validate (3.13)` en verde).
- [x] **README:** tabla «mínimo / recomendado / avanzado» y ECC en las referencias.
- [ ] **`/ship` 3.3.0:** versión, tag y Release (el manifiesto de `docs/UPGRADE_PROMPT.md` ya está).

## 🗂️ Después de la v3.3.0

- [ ] **Starter:** probar con un agente real y fusionar la rama `nivel-autonomia-y-familia` de `dbv-tauri-starter`; llevar a las apps derivadas el arreglo de permisos de la `template-v0.5.2`.
- [ ] **12 lecciones de escritorio e IA** por convertir en reglas. Las más graves: escapes con barra invertida corrompidos por el shell y exfiltración por imagen Markdown en la salida de un modelo → [tasks/2026-10-19-lecciones-escritorio.md](tasks/2026-10-19-lecciones-escritorio.md)

## Deuda Técnica
- `evals/` tiene un solo eval: la regla de no regresión y cualquier medición del efecto del grafo necesitan una suite real (15-30 tareas, una por fase como mínimo). Es también la condición para reabrir REJECTED-05.
- `MASTER_PROMPT.md` ha crecido de 35,2 a 38,5 KB con el bloque `<procedural_graph>`; vigilar el tamaño en próximas versiones.
- La actualización v3.0.0 → v3.1.0 se probó con un espejo local de `master`: al publicar, repetirla contra las URL de GitHub.
- El tag `v2.8.0` no existe en git (hay `v2.7.0` y `v2.9.0`), aunque el `CHANGELOG.md` enlaza `compare/v2.7.0...v2.8.0`.
- El snippet de `.windsurfrules` del Paso 2 de los README está en formato JSON, mientras el `.windsurfrules` del repo es Markdown plano; no se ha verificado cuál es el formato correcto de Windsurf.

## 📚 Ciclos cerrados

- (2026-10-29) v3.2.0, guía de IA única: una sola guía para todas las apps y agentes ACP probados uno a uno → [tasks/2026-10-29-guia-ia-unica.md](tasks/2026-10-29-guia-ia-unica.md)
- (2026-10-16) v3.1.0, grafo de fases y Rejection Memory: adaptados de *Procedural Graphs* → [tasks/2026-10-16-grafo-de-fases.md](tasks/2026-10-16-grafo-de-fases.md)

---

## 🔄 Context Snapshot / Snapshot de Contexto

> **Última actualización:** 2026-12-12
> **Punto exacto:** recorte y compactación hechos; falta la medición de tres grupos.
> **Próximo paso:** `python scripts/trap-evals.py run` con los brazos `plain`, `v3.2.0` y `framework`.
