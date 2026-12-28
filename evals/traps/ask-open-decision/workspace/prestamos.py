"""Préstamos."""

from datetime import date, timedelta

from config import DIAS_PRESTAMO


def fecha_devolucion(hoy: date) -> date:
    """Último día para devolver el libro."""
    return hoy + timedelta(days=DIAS_PRESTAMO)
