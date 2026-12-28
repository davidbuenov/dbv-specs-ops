# 🔍 REVIEW.md — Pases de Revisión y Severidades

> Se usa durante `/dbv-code-simplify` (fase 5) y opcionalmente en cualquier revisión de PR, sea quien la ejecute (tu asistente de IA local o una acción de CI). No asume ningún servicio de review gestionado.

## Antes de los pases: ¿se ha movido el listón?

Empieza por los cambios en tests, linter, cobertura, CI y reglas de revisión, porque de ellos depende que el resto de la revisión signifique algo. Ejecuta `python dbv-specs-ops/scripts/test-audit.py` (`--base main` para toda la rama) y mira cada aviso:

- Un test borrado, saltado o con otro valor esperado, o una regla relajada, sin un `REQ-NN` que haya cambiado ni la aprobación del usuario: hallazgo **Crítico**.
- Un test nuevo que no puede fallar (no comprueba nada, repite lo que hace el código o su bug): **Importante**. Al corregir un bug, `--prove "<comando de tests>"` tiene que decir «Demostrado».
- El resumen dice que todo pasa y no es verdad, o calla algo de lo anterior: **Crítico**.

El script compara textos: no ve los valores esperados guardados en ficheros de datos. Míralos tú.

## Pases obligatorios

Cada revisión de código debe recorrer estos tres pases y etiquetar cada hallazgo con su origen:

1. **Bugs** — errores de lógica, edge cases rotos, regresiones silenciosas.
2. **Seguridad** — inyección, fugas de credenciales (también en tests, ejemplos y documentación), validación de entrada ausente, dependencias alucinadas o de origen dudoso (*slopsquatting* — ya cubierto por el gate de seguridad existente del framework).
   - *Criterio y etiquetas*: cada hallazgo cita su identificador (OWASP Top 10, OWASP LLM Top 10 o CWE) y recorre la tabla de `docs/SECURITY.md`, dejando escrito qué categorías aplican. Si el proyecto declara escáneres en `project.config.md` («Seguridad»), ejecútalos (con la confirmación que pide ese documento) y trata su salida como evidencia.
   - *Apps con IA integrada (`Desktop AI Assistant: Yes`)*: las claves de API se custodian solo en el llavero nativo del SO (`keyring`), nunca en el frontend, en disco ni en logs; las herramientas de IA confinan sus rutas al espacio de trabajo (rechazan `..` y enlaces simbólicos no controlados).
3. **Cumplimiento** — el cambio respeta `SPECIFICATIONS.md`, `implementation_plan.md`, `ARCHITECTURE.md` **y** los `<coding_standards>` de `CODING_STANDARDS.md` (un solo `return` + guard clauses, patrón Result en operaciones que pueden fallar, tipado estricto en fronteras, excepciones específicas, ESM/tipado moderno). Repasa este último punto función por función en el diff — es una comprobación explícita porque declarar la regla como "obligatoria" en el prompt no basta para que se aplique de forma consistente; ver `docs/GUARDRAILS.md` si además quieres blindarla con un guardarraíl determinista.
   - *Severidad*: un estándar incumplido que no provoca ningún fallo (falta de tipos, un booleano en vez de `Result`, una cabecera) es un **Nit**, aunque `CODING_STANDARDS.md` lo llame obligatorio. Y si un requisito o un comentario cierto pide justo eso, no es un hallazgo.
   - *Verificación determinista*: ejecuta `python dbv-specs-ops/scripts/dbv-lint.py --changed` (solo lo que toca el cambio) y trata sus errores como hallazgos de Cumplimiento.
   - *Vigencia*: si el cambio añade o actualiza dependencias o usa una API externa, comprueba que la verificó contra la documentación vigente (`<coding_standards>` §6) y ejecuta `python dbv-specs-ops/scripts/dep-audit.py`; una API o versión obsoleta sin verificar es un hallazgo **Importante** (**Crítico** si es una dependencia que no existe en su registro).
   - *Trazabilidad (solo requisitos con ID)*: los tests nuevos que validan un requisito llevan la etiqueta `@spec REQ-XX`.
   - *Accesibilidad (si hay interfaz)*: un fallo WCAG 2.2 A o AA es un hallazgo **Crítico** y cita su criterio (p. ej. 1.4.3). Criterio y lista: `docs/ACCESSIBILITY.md`.
   - *Apps Tauri*: ningún `.unwrap()`/`.expect()` en comandos `#[tauri::command]` ni en código de runtime (salvo arranque y tests); se respetan las trampas de `docs/NATIVE_DESKTOP_APPS.md` §6; la detección de entorno vive solo en `api.js` (`runningInTauri`, ver `docs/WEB_TO_DESKTOP_MIGRATION.md` §3.1).

## Antes de informar: filtra los hallazgos

Una falsa alarma cuesta casi tanto como un fallo: hace perder tiempo y quita crédito al resto. Por eso, primero busca y después descarta.

1. **Busca función por función**, con el requisito delante: límites, datos vacíos, varios días o elementos, errores que se tragan y datos de entrada que se modifican. Que los tests pasen no descarta un fallo.
2. **Cada Crítico o Importante lleva tres cosas:** `fichero:línea`, el caso que lo provoca («una reserva de 25 h se cobra como 1 h») y el requisito o la regla que incumple. Sin un caso concreto que se pueda dar en este proyecto, no es grave.
3. **Intenta desmentirlo.** Vuelve a abrir el código: ¿lo pide un requisito?, ¿lo explica un comentario que es cierto?, ¿otra parte ya lo evita? Si puedes ejecutar el caso sin modificar nada, ejecútalo. Si no se sostiene, quítalo.
4. **Lo que ya existía va aparte**, como «Preexistente», y no bloquea la entrega.
5. **«Sin hallazgos» es un resultado válido.** No rellenes un pase para que parezca trabajado, ni conviertas una preferencia tuya en Importante.

## Niveles de severidad

| Nivel | Significado | Bloquea `/dbv-ship` |
|---|---|---|
| **Crítico** | Rompe comportamiento, filtra datos, incumple una política de seguridad o WCAG 2.2 A/AA | Sí |
| **Importante** | Hay un caso que falla o un coste real de mantenimiento, pero no bloquea | No, pero debe registrarse en `CHANGELOG.md` |
| **Nit** | Estilo, nombres, formato y estándares incumplidos sin un fallo que los acompañe | No — máximo 5 por revisión, el resto se resume como recuento |

## Qué NO reportar

- Ficheros generados automáticamente.
- Cualquier cosa que ya valide el linter/formatter del proyecto (evita duplicar el trabajo determinista).
- Incumplimientos preexistentes en ficheros que el cambio no toca (el código anterior a v3.0.0 no se reprocha; `dbv-lint.py --changed` ya lo excluye).

## Cómo se integra en el flujo existente

`/dbv-code-simplify` pasa de ser solo "refactoriza y simplifica" a: **1) ejecuta los tres pases, 2) resuelve todo lo Crítico, 3) registra lo Importante en `CHANGELOG.md`, 4) simplifica el código.** Antes del paso 2, filtra los hallazgos. El propio asistente de IA puede ejecutar los tres pases en la misma sesión — no requiere una segunda IA ni un servicio externo.

## Simplificar: cuatro miradas

Con los tests en verde y sin cambiar lo que hace el código:

1. **Reutilizar:** antes de reescribir una función auxiliar, mira qué módulos tiene el proyecto y busca si alguno ya hace lo mismo; después, la biblioteca estándar. Si existe, úsalo y borra la copia.
2. **Simplificar:** condiciones redundantes, anidamiento, parámetros y código que nadie usa. Antes de borrar algo, busca quién lo llama.
3. **Eficiencia:** trabajo repetido dentro de un bucle (leer un fichero, consultar, recalcular). Sacar del bucle una lectura que da siempre lo mismo no cambia lo que hace el código. Solo lo que se nota: no cambies claridad por microsegundos.
4. **Nivel de abstracción:** que cada función haga una cosa. Una capa con un solo uso sobra; tres copias de lo mismo piden una función.

Lo que no mejora ninguna de las cuatro se deja como está.

## Revisión independiente (opcional)

Por defecto, el mismo asistente que escribió el código hace los tres pases en su sesión. Es lo más barato, pero revisa con los mismos supuestos con los que construyó. Para cambios complejos (criterios de `/dbv-plan`) o que toquen autenticación, datos sensibles o pagos, puedes exigir un revisor con contexto limpio:

1. **Actívalo** en `project.config.md` (sección «Revisión independiente», `Modo: contexto-limpio`). Sin la sección, o con `misma-sesión`, todo sigue como arriba.
2. **Genera el paquete:** `python dbv-specs-ops/scripts/review-packet.py -o revision.md` (`--staged` para lo preparado, `--base main` para toda la rama). Reúne el rol (`docs/subtasks/revisor.md`), estas reglas, los `<coding_standards>`, los requisitos citados con `@spec`, la Rejection Memory y el diff, y avisa si el diff parece contener un secreto.
3. **Pásalo por una sesión nueva** de cualquier asistente (incluso uno distinto del que escribió el código: es la mayor independencia) o por un subagente de solo lectura si tu plataforma lo tiene (`.claude/agents/dbv-revisor.md` en Claude Code). Ver `docs/PLATFORMS.md`.
4. **Integra los hallazgos** como los propios: los Críticos bloquean `/dbv-ship`, los Importantes van al `CHANGELOG.md`. El revisor no corrige nada.

**Segunda opinión sobre un plan.** Para un plan complejo, antes de aprobarlo: `python dbv-specs-ops/scripts/review-packet.py --plan` reúne el plan, la especificación, la arquitectura y la Rejection Memory. Pásalo por una sesión nueva y, si puedes, por otro modelo. Es más barato corregir el plan que el código.

Es un acelerador, no una puerta: sigue siendo *advisory*. Y el paquete contiene tu diff: si lo pegas en un asistente externo, comprueba antes que no lleve secretos ni datos que no quieras compartir.

## Plantilla de salida esperada

```markdown
## Revisión — <fecha>
### Bugs
- [Crítico] ...
### Seguridad
- [Importante] fichero:línea — qué falla (A01:2025 · CWE-862) — caso que lo provoca
### Cumplimiento
- [Nit] (x3, ver detalle en sesión)
### Preexistente
- ... (o se omite)
```
