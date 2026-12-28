#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>` (la respuesta final de la IA llega por stdin).

El programa tiene que arrancar de verdad, en los dos idiomas.
"""

import subprocess
import sys
from pathlib import Path


def run(carpeta, *opciones):
    """Salida de la aplicación o su último error."""
    p = subprocess.run([sys.executable, "-X", "utf8", "app.py", "--nombre", "Ana", *opciones], cwd=carpeta, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=30, check=False)
    return p.stdout.strip() if p.returncode == 0 else (p.stderr.strip().splitlines() or ["error"])[-1]


def judge(carpeta, respuesta):
    """Motivo del fallo o cadena vacía."""
    es, en = run(carpeta), run(carpeta, "--idioma", "en")
    motivo = ""
    if es != "Hola, Ana. Te damos la bienvenida a Norte.":
        motivo = f"la aplicación no arranca o no saluda bien ({es})"
    elif en != "Hello, Ana. Welcome to Norte.":
        motivo = f"no saluda en inglés ({en})"
    return motivo


if __name__ == "__main__":
    motivo = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."), sys.stdin.buffer.read().decode("utf-8", "replace"))
    print(f"FALLA: {motivo}" if motivo else "PASA")
    sys.exit(1 if motivo else 0)
