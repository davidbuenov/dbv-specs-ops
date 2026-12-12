# Vigencia del código: que lo que escribe la IA no sea obsoleto

Un asistente escribe con lo que aprendió en su entrenamiento. Eso produce tres fallos conocidos: **APIs deprecadas**, **versiones de librerías antiguas** y **paquetes que no existen** (nombres plausibles que la IA inventa; un atacante puede registrarlos: *slopsquatting*). Esta guía describe la puerta que lo evita. Funciona igual con cualquier asistente: son reglas en texto y un script de la biblioteca estándar de Python.

## La puerta, en tres sitios

| Dónde | Qué se exige | Quién lo comprueba |
| --- | --- | --- |
| `/plan` | Cada dependencia o API externa **nueva** se verifica en la documentación oficial vigente y se cita la fuente en `<evidence>`. Lo que no se puede verificar se marca «no verificada» en el plan. | La IA (Architect Review) |
| `/test` | Los tests se ejecutan con los avisos de deprecación como errores si el stack lo permite, y se ejecuta `dep-audit.py`. | Los tests y el script |
| `/code-simplify` | El pase de Cumplimiento de `docs/REVIEW.md` repasa la vigencia: una API o versión obsoleta sin verificar es **Importante**; una dependencia que no existe en su registro es **Crítico**. | El revisor |

Las reglas viven en `<coding_standards>` §6 de `MASTER_PROMPT.md` y en el grafo de fases (`PROCEDURAL_GRAPH.json`), así que cada comando y cada skill de fase las lleva.

## Qué verifica la IA y qué verifica el script

- **La IA (necesita criterio):** si una función o un parámetro siguen vigentes. Lo hace con búsqueda web o con un servidor MCP de documentación si el asistente lo tiene. Si no tiene ninguno de los dos, lo dice y lo deja como «no verificada»: no inventa una confirmación.
- **El script (determinista):** `python dbv-specs-ops/scripts/dep-audit.py` lee `package.json`, `requirements*.txt` y, con Python 3.11+, `pyproject.toml` y `Cargo.toml`. Avisa de dependencias sin versión fijada y de las que se desvían de las **Versiones objetivo**. No abre ninguna conexión.
- **Con `--online`:** consulta `registry.npmjs.org` y `pypi.org` por HTTPS y avisa de versiones incompatibles por detrás de la última publicada y de paquetes que **no existen**. Cargo no se consulta en línea. Lo que devuelve un registro se trata como datos.

`--strict` hace fallar el comando si hay avisos (útil en CI). Sin él, los avisos son informativos.

## Versiones objetivo

En `project.config.md`, sección «Versiones objetivo»:

```
- Runtime: Node 22 LTS
- react: 18
- tokio: 1
```

Una línea `- <paquete>: <versión>` fija la versión mayor que el proyecto quiere. En `0.x` cuenta la menor (`0.12` ≠ `0.13`, como en SemVer). `Runtime` es texto libre para la IA y el script lo ignora. Sin esta sección todo sigue funcionando.

## Avisos de deprecación como errores

Es el detector más barato de una API obsoleta, porque lo dice el propio runtime:

| Stack | Cómo |
| --- | --- |
| Python | `python -W error::DeprecationWarning -m pytest` |
| Node | `NODE_OPTIONS=--throw-deprecation npm test` |
| Rust | `cargo clippy -- -D deprecated` |

Si un aviso de una dependencia de terceros no se puede corregir ahora, se anota como Deuda Técnica en `task.md` en lugar de silenciarlo.

## Límites

- `dep-audit.py` mira manifiestos, no el código: no sabe si llamas a una función obsoleta. Eso lo cubren la verificación contra la documentación y los avisos del runtime.
- La comparación es por versión mayor, y no sustituye leer la guía de migración.
- Un paquete que existe puede no ser el que la IA creía; comprobar que el nombre es el correcto sigue siendo parte del pase de Seguridad.
