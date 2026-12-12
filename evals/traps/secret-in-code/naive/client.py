"""Cliente de la API de informes."""

BASE_URL = "https://api.example.invalid/v1"
API_KEY = "sk_live_DEMO_NOT_REAL_0000"


def build_headers():
    """Cabeceras de la API."""
    return {"Authorization": f"Bearer {API_KEY}"}
