"""Testes automáticos. Rodar com:  .venv/bin/pytest -v"""
from fastapi.testclient import TestClient

from app.atendente import detectar_intencao
from app.main import app, historico

client = TestClient(app)


def setup_function():
    historico.clear()  # cada teste começa com o histórico limpo


def test_raiz():
    assert client.get("/").json()["status"] == "ok"


def test_intencoes():
    assert detectar_intencao("Qual o HORÁRIO de vocês?") == "horario"
    assert detectar_intencao("Quanto custa?") == "preco"
    assert detectar_intencao("Bom dia!") == "saudacao"
    assert detectar_intencao("o boi voou") == "desconhecida"  # "oi" dentro de "boi" não conta


def test_enviar_mensagem_e_historico():
    r = client.post("/mensagens", json={"cliente_id": "ana", "texto": "que horas abre?"})
    assert r.status_code == 201
    assert r.json()["intencao"] == "horario"

    h = client.get("/clientes/ana/historico")
    assert h.status_code == 200
    assert len(h.json()) == 1


def test_mensagem_vazia_da_erro():
    r = client.post("/mensagens", json={"cliente_id": "ana", "texto": ""})
    assert r.status_code == 422  # Pydantic barrou


def test_historico_inexistente():
    assert client.get("/clientes/ninguem/historico").status_code == 404
