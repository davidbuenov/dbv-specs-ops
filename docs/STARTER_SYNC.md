# Proyectos derivados de un starter

Un starter (p. ej. [`dbv-tauri-starter`](https://github.com/davidbuenov/dbv-tauri-starter) para apps nativas) sigue mejorando después de crear tu app. Este paso evita que la app se quede atrás, y que una mejora hecha en la app no llegue nunca al starter.

Solo se aplica si `project.config.md` lo declara; si no, se omite:

```
- Deriva de: https://github.com/davidbuenov/dbv-tauri-starter
- Última sincronización: template-v0.5.2
```

1. **Al empezar `/dbv-spec` o `/dbv-plan`:** mira si el starter ha avanzado desde `Última sincronización` (`git ls-remote --tags <url>`, sin clonar nada) y, si hay una copia local, pásale su comprobador (en `dbv-tauri-starter`, desde su carpeta: `node scripts/sync-ai.mjs --check <ruta-app>`). Si la app va por detrás, dilo en una línea con lo que cambia y propón sincronizar antes de seguir.
2. **En `/dbv-ship`:** repite la comparación. Si en este ciclo has mejorado algo que es común (un fichero que viene del starter, o una función que no depende del dominio de la app), propón llevarlo al starter (un cambio en su repositorio o un *pull request*) para que no se quede solo aquí.
3. **Una diferencia no dice quién tiene razón:** mira el historial de los dos lados antes de copiar; sincronizar a ciegas puede borrar una mejora de la app o dejar fuera un arreglo del starter.
4. **Avisa y pregunta, nunca sincronices por tu cuenta.** Tras sincronizar con el sí del usuario, ejecuta los tests de la app y actualiza `Última sincronización`. Sin red o sin copia local, dilo y continúa.

Quien mantiene varias apps puede revisarlas juntas con `node scripts/sync-ai.mjs --check-all <carpeta>` desde el starter: encuentra las que declaran `Deriva de`, sin ninguna lista.
