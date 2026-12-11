"""Testes automáticos. Rodar com:  .venv/bin/pytest -v

Os testes NÃO chamam o Claude de verdade (custaria dinheiro e precisaria de chave).
A gente usa o `monkeypatch` do pytest pra trocar `perguntar_ao_claude` por uma
função falsa, tipo um mock do Mockito no Java.
"""
import anthropic
import pytest
from fastapi.testclient import TestClient

from app import atendente
from app.atendente import RespostaIA, detectar_intencao, montar_mensagens
from app.main import app, historico

client = TestClient(app)


def setup_function():
    historico.clear()  # cada teste começa com o histórico limpo


@pytest.fixture
def claude_falso(monkeypatch):
    """Troca o Claude por um dublê que guarda o que recebeu e responde fixo."""
    chamadas = []

    def falso(texto, hist):
        chamadas.append((texto, hist))
        return RespostaIA(intencao="horario", resposta="Abrimos às 8h!")

    monkeypatch.setattr(atendente, "perguntar_ao_claude", falso)
    return chamadas


@pytest.fixture
def claude_fora_do_ar(monkeypatch):
    def quebrado(texto, hist):
        raise anthropic.APIConnectionError(request=None)

    monkeypatch.setattr(atendente, "perguntar_ao_claude", quebrado)


def test_raiz():
    assert client.get("/").json()["status"] == "ok"


def test_intencoes_palavra_chave():
    assert detectar_intencao("Qual o HORÁRIO de vocês?") == "horario"
    assert detectar_intencao("Quanto custa?") == "preco"
    assert detectar_intencao("Bom dia!") == "saudacao"
    assert detectar_intencao("o boi voou") == "desconhecida"  # "oi" dentro de "boi" não conta


def test_resposta_vem_do_claude(claude_falso):
    r = client.post("/mensagens", json={"cliente_id": "ana", "texto": "que horas vcs abrem?"})
    assert r.status_code == 201
    assert r.json()["resposta"] == "Abrimos às 8h!"
    assert r.json()["intencao"] == "horario"


def test_historico_vai_pro_claude(claude_falso):
    client.post("/mensagens", json={"cliente_id": "ana", "texto": "oi"})
    client.post("/mensagens", json={"cliente_id": "ana", "texto": "e no sábado?"})

    texto, hist = claude_falso[-1]
    assert texto == "e no sábado?"
    assert hist == [("oi", "Abrimos às 8h!")]  # a 1ª troca foi junto


def test_historico_de_um_cliente_nao_vaza_pro_outro(claude_falso):
    client.post("/mensagens", json={"cliente_id": "ana", "texto": "oi"})
    client.post("/mensagens", json={"cliente_id": "bia", "texto": "oi"})
    assert claude_falso[-1][1] == []


def test_plano_b_quando_claude_cai(claude_fora_do_ar):
    r = client.post("/mensagens", json={"cliente_id": "ana", "texto": "quanto custa?"})
    assert r.status_code == 201
    assert r.json()["intencao"] == "preco"  # respondeu por palavra-chave


def test_plano_b_quando_claude_recusa(monkeypatch):
    monkeypatch.setattr(atendente, "perguntar_ao_claude", lambda texto, hist: None)
    r = client.post("/mensagens", json={"cliente_id": "ana", "texto": "bom dia"})
    assert r.json()["intencao"] == "saudacao"


def test_montar_mensagens_alterna_papeis():
    msgs = montar_mensagens("e agora?", [("oi", "olá!")])
    assert [m["role"] for m in msgs] == ["user", "assistant", "user"]
    assert msgs[-1]["content"] == "e agora?"


def test_montar_mensagens_corta_historico_grande():
    hist = [(f"p{i}", f"r{i}") for i in range(50)]
    msgs = montar_mensagens("nova", hist)
    assert len(msgs) == atendente.MAX_HISTORICO * 2 + 1


def test_mensagem_vazia_da_erro():
    r = client.post("/mensagens", json={"cliente_id": "ana", "texto": ""})
    assert r.status_code == 422  # Pydantic barrou


def test_historico_inexistente():
    assert client.get("/clientes/ninguem/historico").status_code == 404
