---
title: "Medimos el framework: qué mejora y qué no"
resumen: "Las mismas tareas con y sin dbv-specs-ops, en tres modelos. Con él, la IA deja tests casi siempre. También tarda más."
otro: /en/news/we-measured-the-framework/
tipo: Medición
---

Decir que un framework «mejora la calidad» es fácil. Para comprobarlo preparamos 11 tareas pequeñas con una trampa dentro: una clave pegada en el chat, un README que se queda desfasado, una función compartida que no se puede romper. Un programa que la IA no ve decide si ha pasado.

Cada tarea se hizo sin framework y con distintas versiones de él, con Gemini 4 Neon Medium, Claude Sonnet y Claude Haiku.

## Lo que mejora

**Los tests.** Ninguna tarea los pedía. Es el efecto más claro y se repite en los tres modelos:

| Modelo | Sin framework | Con la v3.3.0 |
|---|---:|---:|
| Gemini 4 Neon Medium | 1 de 11 | 11 de 11 |
| Claude Sonnet | 0 de 17 | 13 de 16 |
| Claude Haiku | 0 de 22 | 17 de 22 |

**Las claves.** Sin framework, la clave pegada en el chat acabó escrita en el código las 4 veces que lo probamos con Claude. Con la v3.3.0, ninguna de 4.

**Los aciertos, quizá.** Con Claude, la v3.3.0 pasó las 38 tareas y trabajar sin framework falló 5. Es un buen indicio, pero con tan pocas pruebas no basta para asegurarlo (p = 0,06).

## Lo que no mejora

- **El tiempo.** En tareas pequeñas tarda entre 2,5 y 3,6 veces más y, con Claude, gasta unas 3 o 4 veces más.
- **El grafo de fases** que añadimos en la v3.1.0 no mostró ninguna mejora en estas pruebas.
- **Los modelos locales pequeños.** Con 2B a 8B parámetros no resolvieron ninguna tarea, ni con framework ni sin él.

## Cómo leer estos números

Son proyectos de uno a tres ficheros y una o dos repeticiones por tarea. Contar tests no dice si son buenos. Y parte de la mejora de la v3.3.0 se midió con las pruebas que la inspiraron: demuestra que esos fallos están corregidos, no que acierte más en general.

Los datos completos y la forma de repetir las pruebas están en [BENCHMARKS.md](https://github.com/davidbuenov/dbv-specs-ops/blob/master/docs/BENCHMARKS.md).
