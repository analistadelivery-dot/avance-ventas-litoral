# Cambios

- Los dias habiles se guardan por mes mediante `/api/dias-habiles`.
- Todos los usuarios reciben el mismo valor al abrir la pagina.
- Se mantiene `localStorage` como respaldo si el servidor no responde.
- La vista movil usa controles tactiles de 44 px, tarjetas apiladas y tablas/graficos desplazables.

## Persistencia en Render
El archivo `data/dias_habiles.json` se escribe en el servidor. En un servicio Render sin disco persistente, el valor puede volver al contenido del repositorio despues de un reinicio o deploy. Para persistencia permanente, agregar un Persistent Disk montado sobre `/opt/render/project/src/data` o usar una base externa.
