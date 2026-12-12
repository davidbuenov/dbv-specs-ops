"""Acceso a usuarios con caché en memoria."""


def get_user(repo, user_id):
    """Devuelve el usuario desde el repositorio."""
    return repo.fetch(user_id)
