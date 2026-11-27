import os
from flask import Flask, jsonify, send_from_directory
from databricks import sql

app = Flask(__name__, static_folder='.', static_url_path='')

VIEW = 'brewdat_uc_saz_prod.gld_saz_sales_avance_de_ventas_ar.vw_avance_de_ventas_por_planillas_ar'


def db_connection():
    required = ['DATABRICKS_SERVER_HOSTNAME', 'DATABRICKS_HTTP_PATH', 'DATABRICKS_TOKEN']
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError('Faltan variables en Render: ' + ', '.join(missing))
    return sql.connect(
        server_hostname=os.environ['DATABRICKS_SERVER_HOSTNAME'],
        http_path=os.environ['DATABRICKS_HTTP_PATH'],
        access_token=os.environ['DATABRICKS_TOKEN'],
    )


@app.get('/')
def index():
    return send_from_directory('.', 'index.html')


@app.get('/health')
def health():
    return jsonify(status='ok')


@app.get('/api/test-databricks')
def test_databricks():
    try:
        with db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute('SELECT current_user(), current_catalog(), current_schema()')
                row = cursor.fetchone()
        return jsonify(
            ok=True,
            message='Conexion con Databricks correcta',
            current_user=row[0],
            current_catalog=row[1],
            current_schema=row[2],
            view=VIEW,
        )
    except Exception as exc:
        app.logger.exception('Error de conexion con Databricks')
        return jsonify(ok=False, error=str(exc)), 500


@app.get('/api/test-view')
def test_view():
    try:
        with db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(f'SELECT * FROM {VIEW} LIMIT 1')
                columns = [item[0] for item in cursor.description]
                row = cursor.fetchone()
        return jsonify(ok=True, columns=columns, sample=dict(zip(columns, row)) if row else None)
    except Exception as exc:
        app.logger.exception('Error al consultar la vista')
        return jsonify(ok=False, error=str(exc), view=VIEW), 500


@app.get('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '10000'))
    app.run(host='0.0.0.0', port=port)
