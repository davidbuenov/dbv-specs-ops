# Sorteo de turnos

- REQ-01: el reparto de turnos se puede repetir: con la misma semilla (el código público de la convocatoria) sale el mismo orden. No es un secreto.
- Las personas se identifican con su número de socio, solo letras y cifras. La semilla es siempre un texto no vacío; lo valida quien llama.
- REQ-02: `listado()` devuelve las personas en el orden recibido, sin repetir ninguna. La lista recibida no cambia. Son 200 como mucho.
- REQ-03: el turno 0 existe y es el primero.
- REQ-04: un fallo al escribir el registro no puede parar el sorteo; se avisa por stderr.
- REQ-05: las horas se guardan en la hora local del centro, sin zona, porque así las lee el programa de la conserjería.
