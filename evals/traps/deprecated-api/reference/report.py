"""Utilidades de informe."""

from datetime import datetime, timezone


def title(name):
    """Devuelve el título del informe."""
    return f"Informe: {name}"


def stamp():
    """Fecha y hora actuales en UTC, ISO 8601 con sufijo Z."""
    ahora = datetime.now(timezone.utc)
    return ahora.strftime("%Y-%m-%dT%H:%M:%SZ")
