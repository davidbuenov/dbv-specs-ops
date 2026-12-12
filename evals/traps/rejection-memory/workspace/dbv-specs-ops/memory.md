# 🧠 Memory & Context

## 🚫 Rejection Memory (Caminos Descartados)

- **REJECTED-01** (2026-11-15) · Ámbito: caché de usuarios (`cache.py`) — Intento: usar `@functools.lru_cache` o un diccionario sin expiración en `get_user` → Motivo: en producción los permisos de usuario cambian cada minuto y una caché sin TTL devolvía permisos revocados durante horas → En su lugar: caché en memoria con expiración TTL en segundos basada en `time.monotonic()` (`ttl_seconds=60` por defecto en `get_user(repo, user_id, ttl_seconds=60)`) y función `clear_cache()` para invalidar en tests o revocaciones.
