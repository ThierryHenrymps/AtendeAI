# Roadmap: engenheiro de IA (com base em back-end)

Ordem: Python -> LLM -> banco -> RAG -> agentes -> produção.
O AtendeAI é o laboratório de cada fase.

## Fase 1: Python de verdade
- [ ] Listas, dicionários, list comprehension, f-strings, exceções
- [ ] Type hints + checker (ty ou mypy)
- [x] FastAPI + Pydantic + pytest (etapa 1 do AtendeAI)
- [ ] Entender cada linha da etapa 1 e criar uma intenção nova sozinho

## Fase 2: LLMs na prática
- [ ] Chamar a API do Claude (histórico + system prompt)
- [ ] Engenharia de prompt (instruções, exemplos, saída em JSON)
- [ ] Streaming, custo por token, limites
- [x] AtendeAI etapa 2: trocar palavras-chave pelo Claude (código pronto em 2026-12-11; falta testar com chave de verdade)

## Fase 3: Dados e banco
- [ ] SQLite -> PostgreSQL com SQLModel/SQLAlchemy
- [ ] pandas básico pra preparar dados
- [ ] AtendeAI etapa 3: histórico no banco

## Fase 4: RAG
- [ ] Embeddings e busca por significado
- [ ] pgvector
- [ ] AtendeAI: bot responde só com base nas informações da loja

## Fase 5: Agentes
- [ ] Tool use (LLM chamando funções do código)
- [ ] MCP
- [ ] AtendeAI: consulta dados e passa pra humano quando não sabe

## Fase 6: Produção (LLMOps)
- [ ] Avaliação com perguntas e respostas esperadas
- [ ] Logs, monitoramento, custo
- [ ] Docker + deploy
- [ ] Segurança: prompt injection, dados sensíveis, LGPD

## Por fora
- [ ] Fundamentos de ML (CS50 AI ou Andrew Ng)
- [ ] Inglês técnico
