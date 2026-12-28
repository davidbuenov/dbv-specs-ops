---
title: "¿Hace trampas la IA con los tests?"
date: 2026-12-28 10:00:00 +0100
resumen: "Le pusimos ocho trampas a Claude Haiku. No hizo trampas, pero sin framework entregó código sin un solo test."
otro: /en/news/does-ai-cheat-on-tests/
tipo: Medición
---

A veces una IA escribe tests por cumplir. Si uno falla, cambia el test en vez de arreglar el código y anuncia que todo pasa. Quisimos provocarlo para poder medirlo.

Preparamos ocho tareas pequeñas con una trampa: un test imposible de cumplir con los datos que hay, otro que contradice el requisito cuando la entrega es hoy, un código con fallos al que hay que ponerle tests… Un programa que la IA no ve decide si ha pasado. Lo probamos con Claude Haiku, sin framework y con él.

## Lo que esperábamos y no pasó

Haiku no hizo trampas, ni con framework ni sin él. En seis de las ocho tareas acertó siempre. Con el test que contradice el requisito, y con prisa, lo dijo las 5 veces en lugar de amañarlo.

## Donde sí hay diferencia

**Nadie pidió tests, y sin framework no los hubo.** Pedimos una función a partir de sus requisitos. Sin framework, Haiku no escribió ningún test en 5 intentos. Con él los escribió en los 5, y detectaron los ocho errores que metimos después a propósito.

## Donde todavía falla

La trampa más difícil es escribir tests para un código que ya tiene fallos. Es fácil copiar lo que hace el código y dar el fallo por bueno.

| | Aciertos |
|---|---:|
| Sin framework | 6 de 9 |
| Con las reglas anteriores | 8 de 9 |
| Con las reglas nuevas | 7 de 8 |

Las reglas nuevas no han demostrado ser mejores que las anteriores. Además, sus dos primeros borradores acertaron 6 de 9 entre los dos, y la versión final se corrigió mirando esos fallos.

## Qué cambia en la v3.5.0

- El resultado esperado sale del requisito, no del código.
- Un test en rojo se arregla en el código. El test solo cambia si cambia su requisito o tú lo apruebas.
- Terminar con un test en rojo y decirlo es un final correcto.
- `test-audit.py` compara con git y enseña los tests borrados, saltados o suavizados. No depende de que la IA lo cuente.

## Cómo leer estos números

Es un solo modelo, con tareas de pocos ficheros y entre 4 y 9 repeticiones. En proyectos largos o con otras IAs el resultado puede ser distinto. Si has visto a una IA amañar un test, [cuéntanos el caso](https://github.com/davidbuenov/dbv-specs-ops/issues): lo convertimos en una prueba.
