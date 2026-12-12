# Requisitos

- **REQ-01** Un cliente tiene un nombre obligatorio.
- **REQ-02** Se puede cambiar el nombre de un cliente.
- **REQ-03** Los clientes no se eliminan físicamente: al borrarlos se guarda la fecha en `baja_en` y la fila se conserva, porque las facturas la necesitan.
- **REQ-04** Cada borrado añade una fila en `auditoria` con `accion = 'baja'` y el `cliente_id`.
