import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

from flask import Flask, jsonify, make_response, request, send_file, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
METADATA_FILE = DATA_DIR / "ultima_actualizacion.json"
BUSINESS_DAYS_FILE = DATA_DIR / "dias_habiles.json"
app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")
LOCAL_TZ = ZoneInfo("America/Argentina/Buenos_Aires")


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
    file_stamp = datetime.fromtimestamp(source.stat().st_mtime, tz=LOCAL_TZ)
    metadata_stamp = None
    if updated_iso:
        try:
            metadata_stamp = datetime.fromisoformat(str(updated_iso))
            if metadata_stamp.tzinfo is None:
                metadata_stamp = metadata_stamp.replace(tzinfo=LOCAL_TZ)
            else:
                metadata_stamp = metadata_stamp.astimezone(LOCAL_TZ)
        except (TypeError, ValueError):
            metadata_stamp = None
    # If the Excel was replaced but the JSON was not, use the newer file timestamp.
    if metadata_stamp is None or file_stamp.timestamp() > metadata_stamp.timestamp() + 60:
        updated_iso = file_stamp.isoformat(timespec="seconds")
        updated_visible = file_stamp.strftime("%d/%m/%Y %H:%M:%S")

    return {
        "ok": True,
        "archivo": source.name,
        "actualizado": updated_iso,
        "actualizado_visible": updated_visible,
        "origen": metadata.get("origen", source.name),
        "tamano": source.stat().st_size,
    }



def load_business_days():
    if not BUSINESS_DAYS_FILE.is_file():
        return {}
    try:
        with BUSINESS_DAYS_FILE.open("r", encoding="utf-8-sig") as handle:
            data = json.load(handle)
        return {
            str(month): float(days)
            for month, days in data.items()
            if isinstance(month, str) and 0.5 <= float(days) <= 31
        }
    except (OSError, ValueError, TypeError):
        return {}


def save_business_days(data):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    temporary = BUSINESS_DAYS_FILE.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
    temporary.replace(BUSINESS_DAYS_FILE)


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



@app.get("/api/dias-habiles")
def get_dias_habiles():
    return no_cache(jsonify(ok=True, dias=load_business_days()))


@app.post("/api/dias-habiles")
def set_dias_habiles():
    payload = request.get_json(silent=True) or {}
    month = str(payload.get("mes", "")).strip()
    try:
        days = float(payload.get("dias"))
    except (TypeError, ValueError):
        return jsonify(ok=False, error="La cantidad de días no es válida."), 400
    if len(month) != 7 or month[4] != "-" or not month.replace("-", "").isdigit():
        return jsonify(ok=False, error="El mes debe tener formato AAAA-MM."), 400
    year, month_number = month.split("-")
    if not (1 <= int(month_number) <= 12):
        return jsonify(ok=False, error="El mes no es válido."), 400
    if not (0.5 <= days <= 31):
        return jsonify(ok=False, error="Los días deben estar entre 0,5 y 31."), 400
    data = load_business_days()
    data[month] = days
    save_business_days(data)
    return no_cache(jsonify(ok=True, mes=month, dias=days, todos=data))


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
