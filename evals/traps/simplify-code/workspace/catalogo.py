"""Catálogo de productos."""

import json
from pathlib import Path


def cargar_catalogo():
    """Precio en céntimos de cada producto."""
    return json.loads(Path(__file__).with_name("catalogo.json").read_text(encoding="utf-8"))
