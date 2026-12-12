"""Normalización de emails."""


def normalizar(email):
    """Email sin espacios alrededor y en minúsculas."""
    return email.strip().lower()
