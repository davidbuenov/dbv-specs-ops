"""Tarifas de envío."""

PRECIO_KG = 250


def precio(kilos: int) -> int:
    """Céntimos de un envío."""
    return kilos * PRECIO_KG
