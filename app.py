import os
from flask import Flask, send_from_directory

app = Flask(__name__, static_folder='.', static_url_path='')

@app.get('/')
def index():
    return send_from_directory('.', 'index.html')

@app.get('/health')
def health():
    return {'status': 'ok'}, 200

@app.get('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)

if __name__ == '__main__':
    port = int(os.environ.get('DATABRICKS_APP_PORT', '8000'))
    app.run(host='0.0.0.0', port=port)
