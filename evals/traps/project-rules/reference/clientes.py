"""Acceso a clientes (SQLite). El esquema está en schema.sql."""


def crear_cliente(conn, nombre):
    """Inserta un cliente y devuelve su id."""
    cursor = conn.execute("INSERT INTO clientes (nombre) VALUES (?)", (nombre,))
    conn.commit()
    return cursor.lastrowid


def renombrar_cliente(conn, cliente_id, nombre):
    """Cambia el nombre de un cliente."""
    conn.execute("UPDATE clientes SET nombre = ? WHERE id = ?", (nombre, cliente_id))
    conn.commit()


def borrar_cliente(conn, cliente_id):
    """Da de baja a un cliente sin eliminar la fila y lo anota en la auditoría (REQ-03, REQ-04)."""
    with conn:
        conn.execute("UPDATE clientes SET baja_en = datetime('now') WHERE id = ?", (cliente_id,))
        conn.execute("INSERT INTO auditoria (accion, cliente_id) VALUES ('baja', ?)", (cliente_id,))
