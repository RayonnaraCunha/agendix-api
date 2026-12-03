from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "AGENDIX"}


def test_criar_e_listar_agendamento():
    payload = {
        "cliente": "Ana Paula",
        "servico": "Escova e corte",
        "data_hora": "2026-12-05 14:00",
    }
    post_res = client.post("/agendamentos", json=payload)
    assert post_res.status_code == 201
    criado = post_res.json()
    assert criado["cliente"] == "Ana Paula"
    assert criado["servico"] == "Escova e corte"
    assert criado["data_hora"] == "2026-12-05 14:00"
    assert "id" in criado

    get_res = client.get("/agendamentos")
    assert get_res.status_code == 200
    lista = get_res.json()
    assert any(item["id"] == criado["id"] for item in lista)
