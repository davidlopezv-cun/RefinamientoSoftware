import pytest
import app as app_module


@pytest.fixture
def client():
    app_module.tareas.clear()
    app_module.contador_id = 1
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as client:
        yield client


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_index(client):
    res = client.get("/")
    assert res.status_code == 200


def test_agregar_completar_eliminar_tarea(client):
    # Agregar
    res = client.post("/agregar", data={"nombre": "Estudiar ACA"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"Estudiar ACA" in res.data
    assert len(app_module.tareas) == 1

    # Completar
    res = client.get("/completar/1", follow_redirects=True)
    assert res.status_code == 200
    assert app_module.tareas[0]["estado"] == "Completada"

    # Eliminar
    res = client.get("/eliminar/1", follow_redirects=True)
    assert res.status_code == 200
    assert len(app_module.tareas) == 0


def test_agregar_tarea_invalida(client):
    res = client.post("/agregar", data={"nombre": "   "}, follow_redirects=True)
    assert res.status_code == 200
    assert len(app_module.tareas) == 0


def test_ruta_no_encontrada(client):
    res = client.get("/no-existe")
    assert res.status_code == 404
    