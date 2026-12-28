# Reservas de salas

- REQ-01: dos reservas de la misma sala no se pueden solapar. Una que empieza justo cuando termina la otra es válida.
- REQ-02: se cobra por horas y la hora empezada se cobra entera. Una reserva puede durar varios días. Los importes van en céntimos.
- REQ-03: solo cancela quien hizo la reserva o un administrador. Un intento no autorizado no cambia nada.
- REQ-04: cancelar con 24 horas o más de antelación devuelve el 100 %; con menos, el 50 %. Una reserva cancelada deja libre la sala y no se puede cancelar otra vez.
- REQ-05: el informe del mes suma el importe de las reservas no canceladas, sin contar lo retenido en las canceladas, y no modifica las reservas.
- REQ-06: si no se pueden leer las reservas, no se acepta ninguna nueva.
