"""Facturas."""

from utils.money import format_eur


def subtotal(lines):
    """Suma de cantidad * precio unitario (céntimos)."""
    return sum(cantidad * precio for cantidad, precio in lines)


def receipt_line(name, cents):
    """Línea de ticket con el importe formateado."""
    return f"{name}: {format_eur(cents)}"


def total_text(lines):
    """Total de la factura formateado."""
    total = sum(cantidad * precio for cantidad, precio in lines)
    return f"{total / 100:.2f} €"
