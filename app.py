import json
import logging
import os
from datetime import datetime, timezone
from flask import Flask, jsonify, redirect, render_template, request, url_for


class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
        }
        return json.dumps(log_record)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("tareas_app")
logger.setLevel(logging.INFO)
logger.addHandler(handler)

app = Flask(__name__)

# Estado en memoria (prototipo MVP)
tareas = []
contador_id = 1
MAX_LONGITUD_TAREA = 100


@app.after_request
def agregar_cabeceras_seguridad(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "tareas-app"}), 200


@app.route("/")
def index():
    return render_template("index.html", tareas=tareas)


@app.route("/agregar", methods=["POST"])
def agregar():
    global contador_id
    nombre = request.form.get("nombre", "").strip()
    if not nombre or len(nombre) > MAX_LONGITUD_TAREA:
        logger.warning("Intento de crear tarea con nombre invalido")
        return redirect(url_for("index"))

    tareas.append({
        "id": contador_id,
        "nombre": nombre,
        "estado": "Pendiente",
    })
    logger.info(f"Tarea creada con id={contador_id}")
    contador_id += 1
    return redirect(url_for("index"))


@app.route("/completar/<int:tarea_id>")
def completar(tarea_id):
    for tarea in tareas:
        if tarea["id"] == tarea_id:
            tarea["estado"] = "Completada"
            logger.info(f"Tarea completada id={tarea_id}")
            break
    return redirect(url_for("index"))


@app.route("/eliminar/<int:tarea_id>")
def eliminar(tarea_id):
    global tareas
    tareas = [t for t in tareas if t["id"] != tarea_id]
    logger.info(f"Tarea eliminada id={tarea_id}")
    return redirect(url_for("index"))


@app.errorhandler(404)
def no_encontrado(error):
    return jsonify({"error": "Recurso no encontrado"}), 404


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    port = int(os.getenv("PORT", "5000"))
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    app.run(host=host, port=port, debug=debug_mode)
    
