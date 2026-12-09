# AtendeAI

Atendente virtual feito em Python + FastAPI, construído em etapas para aprender.

## Como rodar

```bash
source .venv/bin/activate          # ativa o ambiente virtual
pip install -r requirements.txt    # (só se for outra máquina)
uvicorn app.main:app --reload      # sobe a API
```

Abra http://127.0.0.1:8000/docs: dá para testar todos os endpoints pelo navegador.

Testes: `pytest -v`

## Estrutura

```
app/
  main.py       -> rotas da API (as "portas de entrada")
  schemas.py    -> formato dos dados (validação com Pydantic)
  atendente.py  -> lógica que decide a resposta
tests/
  test_api.py   -> testes automáticos
```

## Roteiro

- [x] **Etapa 1:** API básica, respostas por palavra-chave, histórico em memória, testes
- [ ] **Etapa 2:** trocar as palavras-chave por IA de verdade (API do Claude)
- [ ] **Etapa 3:** salvar o histórico em banco de dados (SQLite + SQLModel)
- [ ] **Etapa 4:** interface de chat simples (HTML/JS) ou integração com WhatsApp
- [ ] **Etapa 5:** deploy (colocar no ar)
