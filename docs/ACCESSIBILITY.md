# Accesibilidad: WCAG 2.2 AA como puerta de entrega

Si el proyecto tiene interfaz (web, escritorio o móvil), la accesibilidad es un requisito más: se especifica en `/dbv-spec`, se prueba en `/dbv-test` y un fallo sin resolver bloquea `/dbv-ship`. En una librería, un CLI o una API sin interfaz, esta puerta no aplica: escribe «no aplica: sin interfaz» y sigue.

## Fuentes (comprobadas el 2026-12-13)

| Documento | Edición | Para qué |
| --- | --- | --- |
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Recomendación del W3C, 12-12-2024 | Los criterios: 31 de nivel A y 24 de nivel AA |
| [WCAG2ICT](https://www.w3.org/TR/wcag2ict-22/) | Nota del W3C, 11-12-2025 | Cómo se leen esos criterios en software que no es web (apps de escritorio y móviles) |
| [Evaluación, de la WAI](https://www.w3.org/WAI/test-evaluate/) | — | Método y herramientas |

Cada hallazgo cita su criterio (`1.4.3`, `2.4.3`…). Si no lo recuerdas con certeza, míralo en la fuente o escribe «sin ID»: no se adivina.

## Cómo se aplica

1. **En `/dbv-spec`**, un proyecto con interfaz lleva un requisito de accesibilidad con su ID y esta aceptación: la comprobación automática sin fallos en todas las pantallas y temas, y la lista manual hecha.
2. **En `/dbv-build`**, los colores salen de tokens, no se escriben sueltos; cada control nace con su nombre, y cada diálogo, con su foco.
3. **En `/dbv-test`** se hacen las dos partes de abajo. La automática se queda en el repositorio y se ejecuta con los demás tests; no vale pasarla una vez a mano.
4. **En `/dbv-ship`** no se cierra la versión con un fallo de nivel A o AA sin resolver: es un hallazgo **Crítico** (`docs/REVIEW.md`). Si el usuario decide publicar igualmente, queda escrito en la declaración de accesibilidad como fallo conocido.

### Un proyecto que ya existía

No se exige arreglar todo de golpe. La primera pasada hace el inventario y lo anota en `task.md`. Desde ahí, lo que toca cada cambio sale sin fallos, y no se afirma que se cumple la norma hasta vaciar el inventario.

## Parte automática

Con [axe-core](https://github.com/dequelabs/axe-core) en un navegador real, con las reglas `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa` y `wcag22aa`, y `target-size` activada a mano (viene apagada). Un DOM simulado como `jsdom` no calcula colores ni tamaños: sirve para la estructura y el foco, no para el contraste.

- **Cada pantalla, pestaña y diálogo abierto**, con contenido dentro. Una vista vacía pasa siempre. Comprueba antes que la pantalla se ha abierto de verdad.
- **Cada tema de color**, también el claro, el oscuro y el de alto contraste.
- **Foco con pulsaciones reales:** entra en el diálogo al abrirlo, no sale con Tab, Escape lo cierra y vuelve al control que lo abrió.
- **320 px de ancho** (una ventana de 1280 al 400 %): nada se sale por la derecha, salvo tablas y código con su propio desplazamiento.

Referencia completa, lista para adaptar: `scripts/e2e/a11y.e2e.mjs` de [`dbv-tauri-starter`](https://github.com/davidbuenov/dbv-tauri-starter).

## Parte manual

axe encuentra solo una parte de los problemas. Cero fallos en axe **no** significa que se cumpla la norma. Haz esta lista y anota quién, cuándo y con qué:

| Qué se comprueba | Criterios |
| --- | --- |
| Todo se hace solo con el teclado, en un orden lógico, y siempre se ve dónde está el foco | 2.1.1, 2.1.2, 2.4.3, 2.4.7, 2.4.11 |
| Con un lector de pantalla (NVDA o Narrador en Windows, VoiceOver en macOS) se entiende cada control, su estado y los avisos que aparecen | 1.1.1, 1.3.1, 4.1.2, 4.1.3 |
| Con el texto al 200 % no se pierde nada. En Tauri, el zoom viene apagado: `zoomHotkeysEnabled` (`docs/NATIVE_DESKTOP_APPS.md` §6, punto 11) | 1.4.4, 1.4.10 |
| El color nunca es la única señal (errores, enlaces, estados) | 1.4.1 |
| Los bordes de los campos, los iconos con significado y el foco tienen 3:1 | 1.4.11 |
| Lo que se arrastra se puede hacer también con clics; los controles miden 24×24 px o tienen espacio alrededor | 2.5.7, 2.5.8 |
| Los errores dicen qué ha pasado y cómo arreglarlo | 3.3.1, 3.3.3 |
| Con «reducir movimiento» activado no hay animaciones que se repitan (buena práctica; lo que se mueve solo más de 5 s se puede parar) | 2.2.2 |
| Los vídeos tienen subtítulos y las imágenes con información, texto alternativo | 1.1.1, 1.2.2 |

La IA no puede escuchar un lector de pantalla por ti. Lo que no haya probado una persona se escribe «sin comprobar»; no se da por bueno.

## Fallos que se repiten

| Fallo | Arreglo |
| --- | --- |
| Gris apagado, enlaces o distintivos que se leen en el tema oscuro y no en el claro | Deducir el color de cada tema hasta llegar a 4,5:1, también sobre el fondo teñido del distintivo, con un test que los recorra todos |
| Texto blanco fijo sobre el color principal | Un token propio (`--on-accent`) que elija claro u oscuro |
| Botón con solo un icono | `aria-label`; el `title` no basta |
| El diálogo se abre y el foco se queda detrás | Un único gestor del foco para todos los diálogos |
| Una zona con desplazamiento a la que no se llega con el teclado (conversación, código) | `tabindex="0"` y un nombre |
| Una casilla o un botón dentro de un `<summary>` o de otro botón | Sacarlo al lado |
| La lista se vuelve a pintar y se pierde el foco | Devolverlo al control equivalente |
| Encabezados que saltan de nivel, sobre todo en el texto que escribe una IA | Bajar de uno en uno al pintarlos |
| `outline: none` sin nada a cambio | `:focus-visible` con un borde de 2 px |

## Qué se puede decir en público

Una afirmación falsa de accesibilidad perjudica a quien se fía de ella. Usa la frase que corresponda a lo que se ha hecho:

| Lo comprobado | Lo que se puede decir |
| --- | --- |
| Nada, o un proyecto que solo hereda un componente revisado | Nada todavía |
| Parte automática sin fallos en todas las pantallas | «Revisada con las pautas WCAG 2.2 AA», con la fecha, el método y lo que falta por comprobar |
| Las dos partes completas y sin fallos A ni AA | «Cumple WCAG 2.2 AA según nuestra propia evaluación», con la fecha, la versión y el alcance |
| Una auditoría externa | Lo que diga su informe, con un enlace |

Nunca escribas «certificada»: el W3C no certifica productos. La afirmación vale para la versión revisada; si la siguiente cambia la interfaz, se repite la comprobación. Añade siempre una forma de avisar de un problema.
