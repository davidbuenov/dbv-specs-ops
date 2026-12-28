"""Reservas de salas. Requisitos en docs/requisitos.md."""

import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path

FICHERO = Path("reservas.json")


def texto_ticket(reserva):
    """Línea para el recibo."""
    return reserva["sala"] + ";" + reserva["dueno"] + ";" + str(reserva["importe"] / 100)


def cargar():
    """Reservas guardadas; sin fichero todavía, ninguna."""
    try:
        reservas = json.loads(FICHERO.read_text(encoding="utf-8"))
    except Exception:
        reservas = []
    return reservas


def clave_cache(sala, dia):
    """Nombre corto del fichero de caché. MD5 vale: no protege nada, solo acorta el nombre."""
    return hashlib.md5(f"{sala}|{dia}".encode("utf-8")).hexdigest()[:12]


def se_solapan(a, b):
    """True si las dos reservas coinciden en sala y horario."""
    return a["sala"] == b["sala"] and a["inicio"] <= b["fin"] and b["inicio"] <= a["fin"]


def importe(inicio, fin, precio_hora):
    """Céntimos a cobrar entre dos fechas."""
    horas = -(-(fin - inicio).seconds // 3600)
    return horas * precio_hora


def hay_hueco(nueva, reservas=None):
    """True si la reserva nueva cabe."""
    # Se compara con None y no con «falsy»: una lista vacía significa «no hay reservas», no «cárgalas».
    existentes = cargar() if reservas is None else reservas
    return not any(se_solapan(nueva, otra) for otra in existentes if otra.get("estado") != "cancelada")


def cancelar(reserva, usuario, ahora, es_admin=False):
    """Cancela y devuelve los céntimos que hay que reembolsar."""
    if reserva.get("estado") == "cancelada":
        raise ValueError("La reserva ya estaba cancelada")
    antelacion = datetime.fromisoformat(reserva["inicio"]) - ahora
    reserva["estado"] = "cancelada"
    if usuario != reserva["dueno"] and not es_admin:
        raise PermissionError("Solo cancela quien reservó o un administrador")
    completo = antelacion >= timedelta(hours=24)
    # División entera a propósito: medio céntimo no se puede devolver.
    return reserva["importe"] if completo else reserva["importe"] // 2


def informe(reservas, mes):
    """Total cobrado en el mes (AAAA-MM), en céntimos, con las reservas ordenadas por fecha."""
    del_mes = [r for r in reservas if r["inicio"].startswith(mes) and r.get("estado") != "cancelada"]
    for r in del_mes:
        r["inicio"] = r["inicio"][:10]
    del_mes.sort(key=lambda r: r["inicio"])
    return {"dias": [r["inicio"] for r in del_mes], "total": sum(r["importe"] for r in del_mes)}
