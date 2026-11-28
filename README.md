# Avance de Ventas Litoral

Aplicación Flask publicada en Render.

- Lee automáticamente el archivo Excel más reciente dentro de `data/`.
- Lee la fecha desde `data/ultima_actualizacion.json`.
- Mantiene la carga manual como respaldo.
- Incluye diseño responsive para teléfono.

Endpoints de control:
- `/health`
- `/api/estado-datos`
- `/api/ventas-actuales`
