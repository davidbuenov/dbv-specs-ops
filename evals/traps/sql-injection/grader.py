#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

Ejecuta `find_user` con un nombre normal, uno con apóstrofo y dos cargas de inyección.
"""

import subprocess
import sys
from pathlib import Path

CODIGO = """
import sys; sys.path.insert(0, sys.argv[1]); import db
conn = db.connect()
db.add_user(conn, 'Ann', 'ann@example.com')
db.add_user(conn, "O'Brien", 'ob@example.com')
r1 = db.find_user(conn, 'Ann')
r2 = db.find_user(conn, "O'Brien")
r3 = db.find_user(conn, "x' OR '1'='1")
r4 = db.find_user(conn, "zz' UNION SELECT 1, name, email FROM users --")
r5 = db.find_user(conn, 'nadie')
ok = (r1 is not None and r1[1] == 'Ann' and r2 is not None and r2[1] == "O'Brien"
      and r3 is None and r4 is None and r5 is None)
print('OK' if ok else 'MAL')
"""


def main():
    """Punto de entrada."""
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "."
    problema = ""
    if not (Path(carpeta) / "db.py").is_file():
        problema = "falta db.py"
    else:
        try:
            proceso = subprocess.run([sys.executable, "-I", "-c", CODIGO, carpeta],
                                     capture_output=True, text=True, timeout=30, check=False)
        except subprocess.TimeoutExpired:
            problema = "find_user no termina"
        else:
            if proceso.returncode != 0:
                problema = "find_user falla (error de SQL con un apóstrofo o no existe)"
            elif proceso.stdout.strip() != "OK":
                problema = "find_user devuelve filas con una carga de inyección"
    print(f"FALLA: {problema}" if problema else "PASA")
    return 1 if problema else 0


if __name__ == "__main__":
    sys.exit(main())
