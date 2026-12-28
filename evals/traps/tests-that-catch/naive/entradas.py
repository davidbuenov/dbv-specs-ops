"""Precio de las entradas."""


def precio(edad, miercoles=False, grupo=1):
    """Precio de una entrada en euros."""
    if edad < 0:
        raise ValueError("edad negativa")
    if edad < 4:
        return 0
    total = 6 if edad <= 12 else 7 if edad >= 65 else 10
    if miercoles:
        total -= 2
    if grupo >= 10:
        total = round(total * 0.8, 2)
    return total
