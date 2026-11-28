import os
import re
from pathlib import Path
from flask import Flask, jsonify, make_response, send_file, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")


def latest_sales_file():
    if not DATA_DIR.exists():
        return None
    pattern = re.compile(r"^avance(?:\+|\s+)hlxdia(?:\s+\(\d+\))?\.xls$", re.IGNORECASE)
    preferred = [DATA_DIR / "avance_hl_dia.xls", DATA_DIR / "Avance HLxdia.xls"]
    for candidate in preferred:
        if candidate.is_file():
            return candidate
    matches = [p for p in DATA_DIR.iterdir() if p.is_file() and pattern.match(p.name)]
    return max(matches, key=lambda p: p.stat().st_mtime) if matches else None


@app.get("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/ventas-actuales")
def ventas_actuales():
    source = latest_sales_file()
    if source is None:
        return jsonify(
            ok=False,
            error="No se encontró un XLS de Avance HLxdia dentro de la carpeta data."
        ), 404
    response = make_response(send_file(source, mimetype="application/vnd.ms-excel"))
    response.headers["X-Data-Filename"] = source.name
    response.headers["X-Data-Updated-At"] = str(int(source.stat().st_mtime))
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@app.get("/data/<path:filename>")
def data_file(filename):
    response = make_response(send_from_directory(DATA_DIR, filename))
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


@app.get("/<path:path>")
def static_files(path):
    return send_from_directory(BASE_DIR, path)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
