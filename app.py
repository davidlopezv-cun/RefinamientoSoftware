from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Lista en memoria para guardar las tareas
tareas = []
contador_id = 1


@app.route("/")
def index():
    return render_template("index.html", tareas=tareas)


@app.route("/agregar", methods=["POST"])
def agregar():
    global contador_id
    nombre = request.form.get("nombre", "").strip()
    if nombre:
        tareas.append({
            "id": contador_id,
            "nombre": nombre,
            "estado": "Pendiente"
        })
        contador_id += 1
    return redirect(url_for("index"))


@app.route("/completar/<int:tarea_id>")
def completar(tarea_id):
    for tarea in tareas:
        if tarea["id"] == tarea_id:
            tarea["estado"] = "Completada"
            break
    return redirect(url_for("index"))


@app.route("/eliminar/<int:tarea_id>")
def eliminar(tarea_id):
    global tareas
    tareas = [t for t in tareas if t["id"] != tarea_id]
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
    