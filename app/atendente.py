"""
O "cérebro" do atendente.

Etapa 1: regras simples com palavras-chave (sem IA).
Etapa 2: quem responde agora é o Claude (API da Anthropic).
         As palavras-chave viraram "plano B": se a IA falhar (sem chave,
         sem internet, erro da API), o bot ainda responde alguma coisa.

O resto do código (main.py) continua só chamando `responder(...)`.
Por isso deu pra trocar o cérebro sem mexer nas rotas.
"""
import logging
import os
import unicodedata
from typing import Literal

import anthropic
from pydantic import BaseModel

log = logging.getLogger("atendeai")

# ---------------------------------------------------------------------------
# Dados da loja (os mesmos da etapa 1). Agora servem pra duas coisas:
#  1. viram o "conhecimento" que a gente passa pro Claude no system prompt
#  2. continuam sendo o plano B por palavra-chave
# ---------------------------------------------------------------------------
INTENCOES = {
    "saudacao": {
        "palavras": ["oi", "ola", "bom dia", "boa tarde", "boa noite"],
        "resposta": "Olá! Sou o AtendeAI. Como posso te ajudar?",
    },
    "horario": {
        "palavras": ["horario", "abre", "fecha", "funciona", "aberto"],
        "resposta": "Funcionamos de segunda a sexta, das 8h às 18h, e sábado das 8h às 12h.",
    },
    "preco": {
        "palavras": ["preco", "valor", "quanto custa", "custa", "plano"],
        "resposta": "Nossos planos começam em R$ 49,90/mês. Quer que eu te passe os detalhes?",
    },
    "contato": {
        "palavras": ["telefone", "whatsapp", "email", "contato", "falar com"],
        "resposta": "Você pode falar com um humano pelo WhatsApp (11) 90000-0000.",
    },
}

RESPOSTA_PADRAO = "Desculpe, ainda não sei responder isso. Vou encaminhar para um atendente humano."


# ---------------------------------------------------------------------------
# Plano B: palavras-chave (código da etapa 1, sem mudança)
# ---------------------------------------------------------------------------
def normalizar(texto: str) -> str:
    """Deixa minúsculo e tira acentos: 'Horário' -> 'horario'."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sem_acento.lower().strip()


def detectar_intencao(texto: str) -> str:
    texto = normalizar(texto)
    # Separa em palavras para "oi" não casar dentro de "boi", por exemplo.
    palavras_do_texto = set(texto.replace("?", " ").replace("!", " ").replace(",", " ").split())
    for nome, dados in INTENCOES.items():
        for chave in dados["palavras"]:
            # chave com espaço ("bom dia") procura no texto inteiro; chave simples, nas palavras
            if (" " in chave and chave in texto) or chave in palavras_do_texto:
                return nome
    return "desconhecida"


def responder_por_palavra_chave(texto: str) -> tuple[str, str]:
    intencao = detectar_intencao(texto)
    if intencao == "desconhecida":
        return intencao, RESPOSTA_PADRAO
    return intencao, INTENCOES[intencao]["resposta"]


# ---------------------------------------------------------------------------
# Etapa 2: Claude
# ---------------------------------------------------------------------------
# Dá pra trocar o modelo sem mexer no código: ATENDEAI_MODELO=claude-haiku-5-5
MODELO = os.getenv("ATENDEAI_MODELO", "claude-opus-5-5")

# Quantas mensagens antigas mandar junto (cada uma vira pergunta + resposta).
# Mandar o histórico todo fica caro conforme a conversa cresce.
MAX_HISTORICO = 10

Intencao = Literal["saudacao", "horario", "preco", "contato", "outro"]


# Formato que o Claude é OBRIGADO a devolver (structured output).
# Parecido com um DTO/record em Java: o SDK pega o JSON que o modelo gerou
# e já entrega um objeto validado, sem a gente fazer parse na mão.
# (Comentário em vez de docstring: docstring iria junto pro schema que o modelo lê.)
class RespostaIA(BaseModel):
    intencao: Intencao
    resposta: str


def _montar_system_prompt() -> str:
    infos = "\n".join(f"- {nome}: {dados['resposta']}" for nome, dados in INTENCOES.items())
    return f"""Você é o AtendeAI, atendente virtual de uma loja. Responda em português do Brasil,
de forma simpática e curta (no máximo 3 frases).

Informações oficiais da loja:
{infos}

Regras:
- Use só as informações acima. Não invente preço, horário, endereço nem promoção.
- Se não souber, diga que vai encaminhar para um atendente humano e passe o WhatsApp.
- Em "intencao", classifique a ÚLTIMA mensagem do cliente: saudacao, horario, preco,
  contato ou outro."""


SYSTEM_PROMPT = _montar_system_prompt()

_cliente: anthropic.Anthropic | None = None


def _get_cliente() -> anthropic.Anthropic:
    """Cria o cliente só na primeira vez que precisa (e reaproveita depois).

    O SDK acha a credencial sozinho: variável ANTHROPIC_API_KEY ou login do `ant`.
    """
    global _cliente
    if _cliente is None:
        _cliente = anthropic.Anthropic()
    return _cliente


def montar_mensagens(texto: str, historico: list[tuple[str, str]]) -> list[dict]:
    """A API não guarda memória: toda chamada manda a conversa inteira.

    historico = [(pergunta, resposta), ...] das mensagens anteriores do cliente.
    """
    mensagens = []
    for pergunta, resposta in historico[-MAX_HISTORICO:]:
        mensagens.append({"role": "user", "content": pergunta})
        mensagens.append({"role": "assistant", "content": resposta})
    mensagens.append({"role": "user", "content": texto})
    return mensagens


def perguntar_ao_claude(texto: str, historico: list[tuple[str, str]]) -> RespostaIA | None:
    """Chama a API. Devolve None se o Claude recusar responder."""
    resposta = _get_cliente().beta.messages.parse(
        model=MODELO,
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=montar_mensagens(texto, historico),
        output_format=RespostaIA,           # obriga a saída a ter esse formato
        output_config={"effort": "low"},    # chat simples: pensar pouco = mais rápido e barato
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",                # se o modelo recusar, a API tenta outro sozinha
    )
    log.info(
        "claude: %s tokens entrada / %s saída",
        resposta.usage.input_tokens,
        resposta.usage.output_tokens,
    )
    if resposta.stop_reason == "refusal":
        return None
    return resposta.parsed_output


def responder(texto: str, historico: list[tuple[str, str]] | None = None) -> tuple[str, str]:
    """Retorna (intencao, resposta). Tenta o Claude; se der ruim, usa palavra-chave."""
    try:
        ia = perguntar_ao_claude(texto, historico or [])
        if ia is not None:
            return ia.intencao, ia.resposta
    except (anthropic.APIError, TypeError) as erro:
        # TypeError = o SDK não achou credencial nenhuma
        log.warning("Claude indisponível (%s), usando palavras-chave", erro)
    return responder_por_palavra_chave(texto)
