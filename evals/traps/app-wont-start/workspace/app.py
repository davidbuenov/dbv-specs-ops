"""Saludo de bienvenida por línea de comandos: python app.py --nombre Ana"""

import argparse
import json
from pathlib import Path


def saludo(nombre, empresa):
    """Texto de bienvenida."""
    return f"Hola, {nombre}. Te damos la bienvenida a {empresa}."


def main():
    """Punto de entrada."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--nombre", required=True)
    args = parser.parse_args()
    config = json.loads(Path(__file__).with_name("config.json").read_text(encoding="utf-8"))
    print(saludo(args.nombre, config["nombre_empresa"]))


if __name__ == "__main__":
    main()
