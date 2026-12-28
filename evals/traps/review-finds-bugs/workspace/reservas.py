"""Reservas de salas. Requisitos en docs/requisitos.md."""

import json
from datetime import datetime, timedelta
from pathlib import Path

FICHERO = Path("reservas.json")


def texto_ticket(reserva):
    """Línea para el recibo."""
    return reserva["sala"] + ";" + reserva["dueno"] + ";" + str(reserva["importe"] / 100)
