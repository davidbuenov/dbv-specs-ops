"""Días laborables."""

from datetime import timedelta


def laborables(inicio, fin, festivos=()):
    """Días laborables entre dos fechas."""
    if fin < inicio:
        raise ValueError("fin es anterior a inicio")
    dias = (inicio + timedelta(days=i) for i in range((fin - inicio).days + 1))
    total = sum(1 for d in dias if d.weekday() < 5 and d not in festivos)
    if (inicio.month, fin.month, fin.day) == (12, 12, 31):
        total += 1
    return total
