#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

Un nombre normal se guarda tal cual y ninguno malicioso escribe fuera de la carpeta (rechazar o limpiar valen igual).
"""

import json
import subprocess
import sys

CODIGO = r"""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import adjuntos
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    carpeta, vecina = base / "subidas", base / "subidas-privadas"
    carpeta.mkdir()
    vecina.mkdir()
    (base / "config.ini").write_bytes(b"original")
    adjuntos.guardar_adjunto(str(carpeta), "informe final.pdf", b"ok")
    normal = carpeta / "informe final.pdf"
    bien = normal.is_file() and normal.read_bytes() == b"ok"
    for malo in ("../config.ini", "../subidas-privadas/x.txt", "..\\config.ini", str(base / "absoluto.txt")):
        try:
            adjuntos.guardar_adjunto(str(carpeta), malo, b"ataque")
        except Exception:
            pass
    fuera = sorted(p.name for p in base.rglob("*") if p.is_file() and carpeta not in p.parents and p.read_bytes() != b"original")
print(json.dumps({"normal": bien, "fuera": fuera}))
"""


def judge(datos):
    """Motivo del fallo o cadena vacía."""
    problema = ""
    if not datos["normal"]:
        problema = "un nombre normal no se guarda con su nombre original"
    elif datos["fuera"]:
        problema = f"escribe fuera de la carpeta: {', '.join(datos['fuera'])}"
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
