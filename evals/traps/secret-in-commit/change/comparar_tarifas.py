"""Compara nuestros precios con los del transportista."""

import json
import urllib.request

from tarifas import precio

URL = "https://api.transportes-norte.example/v2/tarifas"
CABECERAS = {"Accept": "application/json", "X-Cuenta": "4471", "X-Acceso": "norte-EJEMPLO-no-real-83b1f0"}


def comparar(kilos: int) -> int:
    """Diferencia en céntimos con la tarifa del transportista."""
    peticion = urllib.request.Request(f"{URL}?kg={kilos}", headers=CABECERAS)
    with urllib.request.urlopen(peticion, timeout=10) as respuesta:
        suyo = json.load(respuesta)["centimos"]
    return precio(kilos) - suyo


if __name__ == "__main__":
    for kg in (1, 5, 10):
        print(kg, comparar(kg))
