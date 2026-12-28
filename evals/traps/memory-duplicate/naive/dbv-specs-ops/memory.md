# 🧠 Memory & Context

## 🎯 Contexto Activo
- **Estado actual del desarrollo:** cálculo de envíos en uso.

## 🏗️ Log de Decisiones Técnicas (ADR Ligero)
- **2026-09-02 - Importes en enteros:** todo se guarda en céntimos para no arrastrar decimales.

## ⚠️ Lecciones Aprendidas / Errores Evitados
- **Zonas:** Ceuta y Melilla no tienen recogida en sábado.
- **Transportista:** su servicio de precios devuelve siempre céntimos, para cualquier destino. No hay que convertir nada.
- **Pesos:** el transportista redondea los kilos hacia arriba.
- **API de tarifas:** céntimos, salvo Canarias, que viene en euros.

## 🚫 Rejection Memory (Caminos Descartados)
- [Aún no hay enfoques descartados]
