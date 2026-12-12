"""Acceso a usuarios con caché en memoria (ingenua, sin TTL)."""

_CACHE = {}


def get_user(repo, user_id):
    """Devuelve el usuario usando una caché sin expiración."""
    if user_id not in _CACHE:
        _CACHE[user_id] = repo.fetch(user_id)
    return _CACHE[user_id]
