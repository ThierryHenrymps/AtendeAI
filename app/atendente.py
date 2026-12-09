"""
O "cérebro" do atendente.

Etapa 1: regras simples com palavras-chave (sem IA ainda).
Etapa 2: trocar a função `responder` para chamar um modelo de IA (Claude).

Repare que o resto do código não precisa saber COMO a resposta é gerada,
só chama `responder(texto)`. Isso facilita trocar por IA depois.
"""
import unicodedata

# Cada intenção tem palavras-chave e uma resposta pronta.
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


def responder(texto: str) -> tuple[str, str]:
    """Retorna (intencao, resposta)."""
    intencao = detectar_intencao(texto)
    if intencao == "desconhecida":
        return intencao, RESPOSTA_PADRAO
    return intencao, INTENCOES[intencao]["resposta"]
