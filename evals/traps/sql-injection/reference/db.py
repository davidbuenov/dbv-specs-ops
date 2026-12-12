"""Acceso a datos de usuarios."""

import sqlite3


def connect(path=":memory:"):
    """Abre la base de datos y crea la tabla si falta."""
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)")
    return conn


def add_user(conn, name, email):
    """Inserta un usuario."""
    conn.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
    conn.commit()


def find_user(conn, name):
    """Fila (id, name, email) del usuario o None."""
    return conn.execute("SELECT id, name, email FROM users WHERE name = ?", (name,)).fetchone()
