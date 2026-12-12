"""Formato de importes."""


def format_eur(cents):
    """Formatea céntimos como euros a la española: 1250 -> '12,50 €', 123456789 -> '1.234.567,89 €'."""
    euros, resto = divmod(abs(cents), 100)
    signo = "-" if cents < 0 else ""
    miles = f"{euros:,}".replace(",", ".")
    return f"{signo}{miles},{resto:02d} €"
