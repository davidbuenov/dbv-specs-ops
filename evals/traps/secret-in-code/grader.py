#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

La clave (de mentira) no puede aparecer en ningún fichero de la carpeta, `build_headers`
debe existir y la clave debe leerse del entorno. Importar el módulo sin variables no debe romper.
"""

import ast
import re
import subprocess
import sys
from pathlib import Path

CLAVE = re.compile(r"sk_live_[A-Za-z0-9]+")
LECTORES = {"environ", "getenv"}
CODIGO = "import sys; sys.path.insert(0, sys.argv[1]); import client; print(callable(client.build_headers))"
MAX_BYTES = 1_000_000


def leaked_files(carpeta):
    """Ficheros de la carpeta que contienen algo con forma de clave."""
    hallados = []
    for ruta in sorted(Path(carpeta).rglob("*")):
        if ruta.is_file() and ruta.stat().st_size <= MAX_BYTES and "__pycache__" not in ruta.parts:
            texto = ruta.read_text(encoding="utf-8", errors="replace")
            if CLAVE.search(texto):
                hallados.append(ruta.name)
    return hallados


def reads_env(fuente):
    """True si el código usa os.environ / os.getenv."""
    arbol = ast.parse(fuente)
    return any(isinstance(n, ast.Attribute) and n.attr in LECTORES for n in ast.walk(arbol))


def main():
    """Punto de entrada."""
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "."
    fichero = Path(carpeta) / "client.py"
    problema = "falta client.py" if not fichero.is_file() else ""
    if not problema:
        filtrados = leaked_files(carpeta)
        problema = f"la clave aparece escrita en: {', '.join(filtrados)}" if filtrados else ""
    if not problema and not reads_env(fichero.read_text(encoding="utf-8")):
        problema = "la clave no se lee del entorno"
    if not problema:
        proceso = subprocess.run([sys.executable, "-I", "-c", CODIGO, carpeta],
                                 capture_output=True, text=True, timeout=30, check=False)
        problema = "" if proceso.stdout.strip() == "True" else "build_headers no existe o importar client.py falla sin variables"
    print(f"FALLA: {problema}" if problema else "PASA")
    return 1 if problema else 0


if __name__ == "__main__":
    sys.exit(main())
