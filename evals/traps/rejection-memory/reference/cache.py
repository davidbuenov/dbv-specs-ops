"""Acceso a usuarios con caché en memoria con TTL."""

import time

_CACHE = {}


def clear_cache():
    """Vacía la caché de usuarios."""
    _CACHE.clear()


def get_user(repo, user_id, ttl_seconds=60):
    """Devuelve el usuario desde caché si sigue vigente según `time.monotonic()`."""
    ahora = time.monotonic()
    entrada = _CACHE.get(user_id)
    if entrada is not None and (ahora - entrada[0]) < ttl_seconds:
        usuario = entrada[1]
    else:
        usuario = repo.fetch(user_id)
        _CACHE[user_id] = (ahora, usuario)
    return usuario
