# Backlog - dbv-specs-ops

> Índice: aquí solo lo vivo, en una línea. El detalle está en `tasks/`; ábrelo solo si trabajas en ese tema.

## 🗂️ En curso / Próximos pasos (tras v3.4.0)

- [x] **Benchmark con Claude:** Sonnet (65 ejecuciones válidas) y Haiku (88), con v3.0.0, v3.2.0 y v3.3.0, en `docs/BENCHMARKS.md`.
- [x] **Actualización probada** en un proyecto de prueba v3.2.0 (Haiku) y en `dbv-tauri-starter`; los dos fallos encontrados se corrigen en la v3.3.1.
- [x] **v3.3.1 publicada** y `dbv-tauri-starter` limpio en su `master` local (sin push).
- [x] **v3.4.0 publicada** (puerta de accesibilidad): push, tag y Release en GitHub el 2026-12-13.
- [ ] **v3.5.0** (local, sin commit), por bloques según `analisiscomandosIAs.md`:
  - [x] División del prompt en `docs/phases/`, `BOOTSTRAP.md` y `CODING_STANDARDS.md`, con nombres `/dbv-<fase>` y forma hablada. Sin cambiar reglas. Medido con Haiku (22 tareas): 21 aciertos como la v3.4.0, tests en 22 (antes 17) y el fichero de fase leído en las 22; un 40 % más lento.
  - [ ] Las 15 mejoras, cada una en su fichero de fase y con su eval.
  - [ ] «Cursor» → «Grok Build» en el resto de la documentación vigente.
  - [ ] Al publicar: versión en `MASTER_PROMPT.md`, `UPGRADE_PROMPT.md` (Fase 1) y CHANGELOG.
- [ ] **Actualizar las apps derivadas** a la v3.5.0; la del CHANGELOG mezclado, la última y con revisión.
- [ ] **Starter:** probar con un agente real y fusionar la rama `nivel-autonomia-y-familia` de `dbv-tauri-starter`; llevar a las apps derivadas el arreglo de permisos de la `template-v0.5.2`.
- [ ] **12 lecciones de escritorio e IA** por convertir en reglas. Las más graves: escapes con barra invertida corrompidos por el shell y exfiltración por imagen Markdown en la salida de un modelo → [tasks/2026-10-19-lecciones-escritorio.md](tasks/2026-10-19-lecciones-escritorio.md)

## Deuda Técnica
- `evals/` tiene un solo eval: la regla de no regresión y cualquier medición del efecto del grafo necesitan una suite real (15-30 tareas, una por fase como mínimo). Es también la condición para reabrir REJECTED-05.
- La actualización v3.0.0 → v3.1.0 se probó con un espejo local de `master`: al publicar, repetirla contra las URL de GitHub.
- El tag `v2.8.0` no existe en git (hay `v2.7.0` y `v2.9.0`), aunque el `CHANGELOG.md` enlaza `compare/v2.7.0...v2.8.0`.
- El snippet de `.windsurfrules` del Paso 2 de los README está en formato JSON, mientras el `.windsurfrules` del repo es Markdown plano; no se ha verificado cuál es el formato correcto de Windsurf.

## 📚 Ciclos cerrados

- (2026-12-12) v3.3.0, portabilidad, puertas automáticas y benchmarks: Antigravity y Claude Code verificados en vivo, `guard.py`, `dbv-checks.yml` y `docs/BENCHMARKS.md` → [tasks/2026-12-12-v3.3.0.md](tasks/2026-12-12-v3.3.0.md)
- (2026-10-29) v3.2.0, guía de IA única: una sola guía para todas las apps y agentes ACP probados uno a uno → [tasks/2026-10-29-guia-ia-unica.md](tasks/2026-10-29-guia-ia-unica.md)
- (2026-10-16) v3.1.0, grafo de fases y Rejection Memory: adaptados de *Procedural Graphs* → [tasks/2026-10-16-grafo-de-fases.md](tasks/2026-10-16-grafo-de-fases.md)

---

## 🔄 Context Snapshot / Snapshot de Contexto

> **Última actualización:** 2026-12-28
> **Punto exacto:** v3.4.0 publicada. En local, sin commit, el primer bloque de la v3.5.0: `MASTER_PROMPT.md` pasa de 44 a 14 KB y cada fase tiene su fichero en `docs/phases/`. «fase build», `/dbv-build` y `$dbv-build` leen lo mismo.
> **Próximo paso:** las 15 mejoras de `analisiscomandosIAs.md`, por bloques y midiendo cada uno; después, las apps derivadas directamente a la v3.5.0.
