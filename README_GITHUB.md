# avance-ventas-litoral

Databricks App para el dashboard de avance diario de ventas de Litoral.

## Archivos de la aplicacion

- `index.html`: dashboard.
- `app.py`: servidor Flask.
- `app.yaml`: comando de inicio y health check para Databricks Apps.
- `requirements.txt`: dependencias de Python.

## Despliegue

1. Subir los cuatro archivos a la raiz de la rama `main`.
2. Confirmar los cambios con un commit.
3. Abrir la app en Databricks Apps.
4. Ejecutar un nuevo deployment desde el ultimo commit.

La aplicacion utiliza `DATABRICKS_APP_PORT`, variable asignada por Databricks durante la ejecucion.
