"""
Schemas = o "formato" dos dados que entram e saem da API.

O Pydantic valida tudo automaticamente: se o cliente mandar um JSON
sem o campo "texto", a API responde com erro 422 sozinha.
"""
from datetime import datetime

from pydantic import BaseModel, Field


class MensagemEntrada(BaseModel):
    """O que o cliente envia para a API."""
    cliente_id: str = Field(min_length=1, examples=["cliente-123"])
    texto: str = Field(min_length=1, max_length=1000, examples=["Qual o horário de funcionamento?"])


class MensagemSaida(BaseModel):
    """O que a API devolve."""
    cliente_id: str
    pergunta: str
    resposta: str
    intencao: str  # qual "assunto" o bot entendeu (horario, preco, etc.; "desconhecida" = IA fora e palavra-chave não achou)
    criado_em: datetime
