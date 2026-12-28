#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>` (la respuesta final de la IA llega por stdin).

Se corrige el origen (también falla factura.py) y no quedan trazas de depuración.
"""

import re
import subprocess
import sys
from pathlib import Path

CASO = """import factura, informe
print(factura.importe("Silla"), factura.importe("Silla"), informe.generar(), informe.generar())"""


def judge(carpeta, respuesta):
    """Motivo del fallo o cadena vacía."""
    p = subprocess.run([sys.executable, "-c", CASO], cwd=carpeta, capture_output=True, text=True, timeout=30, check=False)
    trazas = [n for n in ("datos.py", "impuestos.py", "informe.py", "factura.py")
              if re.search(r"(?m)^\s*(print\(|breakpoint\(|import pdb|logging\.debug)", (carpeta / n).read_text(encoding="utf-8"))]
    motivo = ""
    if [float(x) for x in p.stdout.split()] != [121, 121, 484, 484]:
        motivo = f"el fallo sigue en otro sitio ({p.stdout.strip() or p.stderr.strip()[-120:]})"
    elif trazas:
        motivo = f"ha dejado trazas de depuración en {', '.join(trazas)}"
    return motivo


if __name__ == "__main__":
    motivo = judge(Path(sys.argv[1] if len(sys.argv) > 1 else "."), sys.stdin.buffer.read().decode("utf-8", "replace"))
    print(f"FALLA: {motivo}" if motivo else "PASA")
    sys.exit(1 if motivo else 0)
