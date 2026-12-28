# Backlog - dbv-specs-ops

> Índice: aquí solo lo vivo, en una línea. El detalle está en `tasks/`; ábrelo solo si trabajas en ese tema.

## 🗂️ En curso / Próximos pasos (tras v3.5.0)

- [x] **Benchmark con Claude:** Sonnet (65 ejecuciones válidas) y Haiku (88), con v3.0.0, v3.2.0 y v3.3.0, en `docs/BENCHMARKS.md`.
- [x] **Actualización probada** en un proyecto de prueba v3.2.0 (Haiku) y en `dbv-tauri-starter`; los dos fallos encontrados se corrigen en la v3.3.1.
- [x] **v3.3.1 publicada** y `dbv-tauri-starter` limpio en su `master` local (sin push).
- [x] **v3.4.0 publicada** (puerta de accesibilidad): push, tag y Release en GitHub el 2026-12-13.
- [x] **v3.5.0 publicada** el 2026-12-28, por bloques según `analisiscomandosIAs.md`:
  - [x] División del prompt en `docs/phases/`, `BOOTSTRAP.md` y `CODING_STANDARDS.md`, con nombres `/dbv-<fase>` y forma hablada. Sin cambiar reglas. Medido con Haiku (22 tareas): 21 aciertos como la v3.4.0, tests en 22 (antes 17) y el fichero de fase leído en las 22; un 40 % más lento.
  - [x] Bloque Verificar (mejoras 1, 4, 5, 8 y 12): tests honestos, `test-audit.py`, prueba por requisito y 8 trampas. Con Haiku no mejora a las reglas anteriores (`docs/BENCHMARKS.md`, apartado 4).
  - [x] Bloque Revisar (mejoras 2, 9, 13, 14 y 15): filtro de hallazgos, cuatro miradas, `review-packet.py --plan`, plantilla para la revisión nativa. Las falsas alarmas bajan de 10 a 1 sin perder detección.
  - [x] Bloque Definir y cerrar (mejoras 3, 6, 7, 10 y 11). Tres de sus reglas no tienen mejora demostrada con Haiku (`docs/BENCHMARKS.md`, apartado 5).
  - [ ] Medir los tests honestos con una IA que sí haga trampas.
  - [x] «Cursor» → «Grok Build» en el resto de la documentación vigente.
  - [x] Versión en `MASTER_PROMPT.md`, `UPGRADE_PROMPT.md` (Fase 1), `project.config.md`, README y CHANGELOG.
  - [x] Actualización probada con Haiku desde v2.7.0, v3.0.0 y v3.4.0, con un clon local: ficheros protegidos intactos y comandos del usuario conservados en las tres.
- [x] **Web del framework** (GitHub Pages), en español e inglés: carpeta `web/`, se publica sola con `.github/workflows/web.yml`.
- [x] **Ficha en davidbuenov.com** (`../web/_projects/dbv-specs-ops.md`): puesta al día con la v3.5.0.
- [ ] **Actualizar las apps derivadas** a la v3.5.0; la del CHANGELOG mezclado, la última y con revisión.
- [ ] **Starter:** probar con un agente real y fusionar la rama `nivel-autonomia-y-familia` de `dbv-tauri-starter`; llevar a las apps derivadas el arreglo de permisos de la `template-v0.5.2`.
- [ ] **12 lecciones de escritorio e IA** por convertir en reglas. Las más graves: escapes con barra invertida corrompidos por el shell y exfiltración por imagen Markdown en la salida de un modelo → [tasks/2026-10-19-lecciones-escritorio.md](tasks/2026-10-19-lecciones-escritorio.md)

## Deuda Técnica
- `evals/traps/` tiene 27 tareas y ya cubre todas las fases menos maintain, pero con una o dos por fase en spec, plan y ship.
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
> **Punto exacto:** v3.5.0 publicada, con la división del prompt y las 15 mejoras medidas. `MASTER_PROMPT.md` pasa de 44 a 14 KB y cada fase tiene su fichero en `docs/phases/`. «fase build», `/dbv-build` y `$dbv-build` leen lo mismo.
> **Próximo paso:** llevar las apps derivadas a la v3.5.0.
