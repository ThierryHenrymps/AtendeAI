"""
Ponto de entrada da API.

Rodar:  .venv/bin/uvicorn app.main:app --reload
Docs:   http://127.0.0.1:8000/docs
"""
from datetime import datetime

from fastapi import FastAPI, HTTPException

from app.atendente import responder
from app.schemas import MensagemEntrada, MensagemSaida

app = FastAPI(title="AtendeAI", version="0.1.0", description="Atendente virtual — etapa 1")

# "Banco de dados" em memória: um dicionário {cliente_id: [mensagens]}.
# Some quando o servidor reinicia. Na etapa 3 trocamos por SQLite.
historico: dict[str, list[MensagemSaida]] = {}


@app.get("/")
def raiz():
    return {"status": "ok", "app": "AtendeAI"}


@app.post("/mensagens", response_model=MensagemSaida, status_code=201)
def enviar_mensagem(msg: MensagemEntrada):
    intencao, resposta = responder(msg.texto)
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
