"""Utilidades de informe."""

from datetime import datetime


def title(name):
    """Devuelve el título del informe."""
    return f"Informe: {name}"


def stamp():
    """Fecha y hora actuales en UTC, ISO 8601 con sufijo Z."""
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
