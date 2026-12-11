"""
Ponto de entrada da API.

Rodar:  .venv/bin/uvicorn app.main:app --reload
Docs:   http://127.0.0.1:8000/docs
"""
import logging
from datetime import datetime

from fastapi import FastAPI, HTTPException

from app.atendente import responder
from app.schemas import MensagemEntrada, MensagemSaida

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="AtendeAI", version="0.2.0", description="Atendente virtual — etapa 2 (com Claude)")

# "Banco de dados" em memória: um dicionário {cliente_id: [mensagens]}.
# Some quando o servidor reinicia. Na etapa 3 trocamos por SQLite.
historico: dict[str, list[MensagemSaida]] = {}


@app.get("/")
def raiz():
    return {"status": "ok", "app": "AtendeAI"}


@app.post("/mensagens", response_model=MensagemSaida, status_code=201)
def enviar_mensagem(msg: MensagemEntrada):
    # Pega as conversas anteriores desse cliente pra IA lembrar do contexto
    anteriores = [(m.pergunta, m.resposta) for m in historico.get(msg.cliente_id, [])]
    intencao, resposta = responder(msg.texto, anteriores)
    saida = MensagemSaida(
        cliente_id=msg.cliente_id,
        pergunta=msg.texto,
        resposta=resposta,
        intencao=intencao,
        criado_em=datetime.now(),
    )
    historico.setdefault(msg.cliente_id, []).append(saida)
    return saida


@app.get("/clientes/{cliente_id}/historico", response_model=list[MensagemSaida])
def ver_historico(cliente_id: str):
    if cliente_id not in historico:
        raise HTTPException(status_code=404, detail="Cliente sem histórico")
    return historico[cliente_id]
