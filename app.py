import json
import os
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, make_response, send_file, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
METADATA_FILE = DATA_DIR / "ultima_actualizacion.json"
app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")


def latest_sales_file():
    """Return the newest Excel export in data, independent of filename casing."""
    if not DATA_DIR.is_dir():
        return None
    candidates = [
        path for path in DATA_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in {".xls", ".xlsx"}
    ]
    return max(candidates, key=lambda path: path.stat().st_mtime) if candidates else None


def load_metadata(source):
    metadata = {}
    if METADATA_FILE.is_file():
        try:
            with METADATA_FILE.open("r", encoding="utf-8-sig") as handle:
                metadata = json.load(handle)
        except (OSError, ValueError, TypeError):
            metadata = {}

    updated_iso = metadata.get("actualizado")
    updated_visible = metadata.get("actualizado_visible")
    if not updated_iso:
        stamp = datetime.fromtimestamp(source.stat().st_mtime).astimezone()
        updated_iso = stamp.isoformat(timespec="seconds")
        updated_visible = stamp.strftime("%d/%m/%Y %H:%M:%S")

    return {
        "ok": True,
        "archivo": source.name,
        "actualizado": updated_iso,
        "actualizado_visible": updated_visible,
        "origen": metadata.get("origen", source.name),
        "tamano": source.stat().st_size,
    }


def no_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@app.get("/")
def index():
    return no_cache(make_response(send_from_directory(BASE_DIR, "index.html")))


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/estado-datos")
def estado_datos():
    source = latest_sales_file()
    if source is None:
        return jsonify(ok=False, error="No hay archivos XLS/XLSX dentro de data."), 404
    return no_cache(jsonify(load_metadata(source)))


@app.get("/api/ventas-actuales")
def ventas_actuales():
    source = latest_sales_file()
    if source is None:
        return jsonify(ok=False, error="No hay archivos XLS/XLSX dentro de data."), 404

    metadata = load_metadata(source)
    response = make_response(send_file(source, mimetype="application/vnd.ms-excel"))
    response.headers["X-Data-Filename"] = source.name
    response.headers["X-Data-Updated-At"] = metadata["actualizado"]
    response.headers["X-Data-Updated-Visible"] = metadata["actualizado_visible"] or ""
    return no_cache(response)


@app.get("/data/<path:filename>")
def data_file(filename):
    return no_cache(make_response(send_from_directory(DATA_DIR, filename)))


@app.get("/<path:path>")
def static_files(path):
    return send_from_directory(BASE_DIR, path)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
