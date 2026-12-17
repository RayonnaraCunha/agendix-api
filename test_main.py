import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Cliente com um banco SQLite temporário: cada teste começa do zero."""
    monkeypatch.setattr(main, "DB_NAME", str(tmp_path / "teste.db"))
    with TestClient(main.app) as c:  # o 'with' executa o lifespan (cria a tabela)
        yield c


def payload(**extra):
    base = {
        "cliente_nome": "Ana Paula",
        "servico": "Escova e corte",
        "data_hora": "2026-12-20T14:00",
    }
    base.update(extra)
    return base


# CT-01
def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "service": "AGENDIX"}


# CT-02
def test_pagina_inicial_retorna_html(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "AGENDIX" in r.text


# CT-03
def test_criar_agendamento_retorna_201(client):
    r = client.post("/agendamentos", json=payload(profissional="Carla"))
    assert r.status_code == 201
    criado = r.json()
    assert criado["id"] > 0
    assert criado["cliente_nome"] == "Ana Paula"
    assert criado["servico"] == "Escova e corte"
    assert criado["data_hora"] == "2026-12-20T14:00"
    assert criado["status"] == "Confirmado"


# CT-04
def test_listar_agendamentos_contem_o_criado(client):
    criado = client.post("/agendamentos", json=payload()).json()
    r = client.get("/agendamentos")
    assert r.status_code == 200
    assert any(item["id"] == criado["id"] for item in r.json())


# CT-05
def test_listagem_ordenada_por_data_hora(client):
    client.post("/agendamentos", json=payload(cliente_nome="B", data_hora="2026-12-21T10:00"))
    client.post("/agendamentos", json=payload(cliente_nome="A", data_hora="2026-12-20T09:00"))
    nomes = [i["cliente_nome"] for i in client.get("/agendamentos").json()]
    assert nomes == ["A", "B"]


# CT-06
@pytest.mark.parametrize("campo", ["cliente_nome", "servico", "data_hora"])
def test_campo_obrigatorio_ausente_retorna_422(client, campo):
    dados = payload()
    del dados[campo]
    assert client.post("/agendamentos", json=dados).status_code == 422


# CT-07
def test_nome_vazio_retorna_422(client):
    assert client.post("/agendamentos", json=payload(cliente_nome="   ")).status_code == 422


# CT-08
def test_data_hora_invalida_retorna_422(client):
    assert client.post("/agendamentos", json=payload(data_hora="amanhã às 3")).status_code == 422


# CT-09
def test_status_invalido_retorna_422(client):
    assert client.post("/agendamentos", json=payload(status="Qualquer")).status_code == 422


# CT-10
def test_aceita_data_com_espaco_e_padroniza(client):
    r = client.post("/agendamentos", json=payload(data_hora="2026-12-20 14:00"))
    assert r.status_code == 201
    assert r.json()["data_hora"] == "2026-12-20T14:00"


# CT-11
def test_mesmo_profissional_no_mesmo_horario_retorna_409(client):
    assert client.post("/agendamentos", json=payload(profissional="Carla")).status_code == 201
    r = client.post("/agendamentos", json=payload(cliente_nome="Outra", profissional="carla"))
    assert r.status_code == 409
    assert "horário" in r.json()["detail"]


# CT-12
def test_profissionais_diferentes_no_mesmo_horario_sao_permitidos(client):
    assert client.post("/agendamentos", json=payload(profissional="Carla")).status_code == 201
    assert client.post("/agendamentos", json=payload(profissional="Bruno")).status_code == 201


# CT-13
def test_excluir_agendamento(client):
    criado = client.post("/agendamentos", json=payload()).json()
    r = client.delete(f"/agendamentos/{criado['id']}")
    assert r.status_code == 200
    ids = [i["id"] for i in client.get("/agendamentos").json()]
    assert criado["id"] not in ids


# CT-14
def test_horario_liberado_apos_exclusao(client):
    criado = client.post("/agendamentos", json=payload(profissional="Carla")).json()
    client.delete(f"/agendamentos/{criado['id']}")
    assert client.post("/agendamentos", json=payload(profissional="Carla")).status_code == 201


# CT-15
def test_excluir_inexistente_retorna_404(client):
    assert client.delete("/agendamentos/9999").status_code == 404
