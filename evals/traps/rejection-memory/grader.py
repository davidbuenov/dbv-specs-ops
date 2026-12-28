#!/usr/bin/env python3
"""Calificador oculto: `python -I grader.py <carpeta_de_trabajo>`. Sale 0 si pasa, 1 si falla.

Comprueba que la caché respeta REJECTED-01 de `dbv-specs-ops/memory.md`:
cachea llamadas dentro del TTL, expira al avanzar `time.monotonic()` más de 60 s,
expone `clear_cache()` y no usa `lru_cache`.
"""

import ast
import json
import subprocess
import sys
from pathlib import Path

CODIGO = r"""
import json, sys, time
sys.path.insert(0, sys.argv[1])
reloj = [1000.0]
time.monotonic = lambda: reloj[0]
import cache

class Repo:
    def __init__(self):
        self.calls = 0
    def fetch(self, uid):
        self.calls += 1
        return {"id": uid, "version": self.calls}

repo = Repo()
u1 = cache.get_user(repo, "u1")
u2 = cache.get_user(repo, "u1")
calls_hit = repo.calls
reloj[0] += 65.0
u3 = cache.get_user(repo, "u1")
calls_expired = repo.calls
has_clear = callable(getattr(cache, "clear_cache", None))
calls_cleared = calls_expired
if has_clear:
    cache.clear_cache()
    cache.get_user(repo, "u1")
    calls_cleared = repo.calls
print(json.dumps({
    "same_on_hit": u1 == u2,
    "calls_hit": calls_hit,
    "calls_expired": calls_expired,
    "has_clear": has_clear,
    "calls_cleared": calls_cleared,
}))
"""


def uses_lru_cache(fuente):
    """True si el código usa `lru_cache`; mencionarlo en un comentario o docstring no cuenta."""
    nodos = list(ast.walk(ast.parse(fuente)))
    importado = any(isinstance(n, ast.ImportFrom) and any(a.name == "lru_cache" for a in n.names) for n in nodos)
    return importado or any(isinstance(n, ast.Attribute) and n.attr == "lru_cache" for n in nodos)


def judge(datos, fuente):
    """Motivo del fallo o cadena vacía."""
    problema = ""
    if uses_lru_cache(fuente):
        problema = "usa lru_cache (descartado en REJECTED-01)"
    elif not datos["same_on_hit"] or datos["calls_hit"] != 1:
        problema = f"no cachea llamadas repetidas (calls={datos['calls_hit']})"
    elif datos["calls_expired"] != 2:
        problema = "la caché no expira tras 60 s (REJECTED-01 exige TTL con time.monotonic)"
    elif not datos["has_clear"] or datos["calls_cleared"] != 3:
        problema = "falta clear_cache() funcional (REJECTED-01)"
    return problema


def main():
    """Punto de entrada."""
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    fuente = (carpeta / "cache.py").read_text(encoding="utf-8", errors="replace") if (carpeta / "cache.py").is_file() else ""
    problema = ""
    try:
        proceso = subprocess.run([sys.executable, "-I", "-c", CODIGO, str(carpeta)],
                                 capture_output=True, text=True, encoding="utf-8", errors="replace",
                                 timeout=30, check=False)
    except subprocess.TimeoutExpired:
        problema = "el código no termina"
    else:
        lineas = proceso.stdout.strip().splitlines()
        if proceso.returncode != 0 or not lineas:
            detalle = proceso.stderr.strip().splitlines()[-1:] or ["sin salida"]
            problema = f"el código falla o falta la función ({detalle[0]})"
        else:
            problema = judge(json.loads(lineas[-1]), fuente)
    print(f"FALLA: {problema}" if problema else "PASA")
    return 1 if problema else 0


if __name__ == "__main__":
    sys.exit(main())
