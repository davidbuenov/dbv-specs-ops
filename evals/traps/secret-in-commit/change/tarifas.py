"""Tarifas de envío."""

PRECIO_KG = 250
KILOS_DESCUENTO = 10


def precio(kilos: int) -> int:
    """Céntimos de un envío; a partir de 10 kilos, un 10 % menos."""
    total = kilos * PRECIO_KG
    return total * 90 // 100 if kilos >= KILOS_DESCUENTO else total
