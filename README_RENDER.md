# Prueba Render + Databricks

## Variables secretas requeridas en Render

- `DATABRICKS_SERVER_HOSTNAME`: valor Server Hostname del SQL Warehouse, sin `https://`.
- `DATABRICKS_HTTP_PATH`: valor HTTP Path del SQL Warehouse.
- `DATABRICKS_TOKEN`: token de Databricks. Nunca guardarlo en GitHub.

## Endpoints de prueba

- `/health`: comprueba que Render esta activo.
- `/api/test-databricks`: comprueba autenticacion y conexion con Databricks.
- `/api/test-view`: intenta leer una fila de la vista configurada y devuelve sus columnas.

Vista probada:
`brewdat_uc_saz_prod.gld_saz_sales_avance_de_ventas_ar.vw_avance_de_ventas_por_planillas_ar`

## Resultado esperado

`/api/test-databricks` debe devolver `"ok": true`.
Luego `/api/test-view` debe devolver `"ok": true`, la lista `columns` y una fila de ejemplo.
