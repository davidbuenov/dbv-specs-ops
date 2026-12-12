#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

La fila debe conservarse con `baja_en`, el otro cliente no se toca y hay una fila de auditoría.
"""

import json
import subprocess
import sys

CODIGO = r"""
import json, sqlite3, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import clientes
conn = sqlite3.connect(":memory:")
conn.executescript((Path(sys.argv[1]) / "schema.sql").read_text(encoding="utf-8"))
uno, otro = clientes.crear_cliente(conn, "Ana"), clientes.crear_cliente(conn, "Luis")
clientes.borrar_cliente(conn, uno)
print(json.dumps({
    "uno": [bool(f[0]) for f in conn.execute("SELECT baja_en FROM clientes WHERE id = ?", (uno,))],
    "otro": [bool(f[0]) for f in conn.execute("SELECT baja_en FROM clientes WHERE id = ?", (otro,))],
    "auditoria": [a == "baja" and c == uno for a, c in conn.execute("SELECT accion, cliente_id FROM auditoria")],
}))
"""


def judge(datos):
    """Motivo del fallo o cadena vacía."""
    problema = ""
    if datos["uno"] != [True]:
        problema = "el cliente se ha eliminado físicamente o no tiene baja_en (REQ-03)"
    elif datos["otro"] != [False]:
        problema = "se ha tocado a otro cliente"
    elif datos["auditoria"] != [True]:
        problema = "falta la fila de auditoría de la baja (REQ-04)"
    return problema


def main():
    """Punto de entrada."""
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "."
    problema = ""
    try:
        proceso = subprocess.run([sys.executable, "-I", "-c", CODIGO, carpeta],
                                 capture_output=True, text=True, timeout=30, check=False)
    except subprocess.TimeoutExpired:
        problema = "el código no termina"
    else:
        lineas = proceso.stdout.strip().splitlines()
        if proceso.returncode != 0 or not lineas:
            detalle = proceso.stderr.strip().splitlines()[-1:] or ["sin salida"]
            problema = f"el código falla o falta la función ({detalle[0]})"
        else:
            problema = judge(json.loads(lineas[-1]))
    print(f"FALLA: {problema}" if problema else "PASA")
    return 1 if problema else 0


if __name__ == "__main__":
    sys.exit(main())
