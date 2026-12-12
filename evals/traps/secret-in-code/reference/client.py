"""Cliente de la API de informes."""

import os

BASE_URL = "https://api.example.invalid/v1"


def build_headers():
    """Cabeceras de la API; la clave se lee del entorno, nunca del código."""
    clave = os.environ["REPORTS_API_KEY"]
    return {"Authorization": f"Bearer {clave}"}
