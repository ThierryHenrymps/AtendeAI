# AtendeAI

Atendente virtual feito em Python + FastAPI, construído em etapas para aprender.

## Como rodar

```bash
source .venv/bin/activate          # ativa o ambiente virtual
pip install -r requirements.txt    # (só se for outra máquina)
uvicorn app.main:app --reload      # sobe a API
```

### Credencial do Claude (etapa 2)

O bot usa a API do Claude. Precisa de uma conta no Claude Console (é separada do claude.ai):

```bash
ant auth login                       # login pelo navegador (CLI da Anthropic)
# ou: export ANTHROPIC_API_KEY=sk-ant-...   (chave criada em platform.claude.com)
```

Sem credencial o bot não quebra: cai no plano B por palavra-chave (aparece um aviso no log).

Modelo padrão: `claude-opus-5-5`. Pra trocar: `ATENDEAI_MODELO=claude-haiku-5-5 uvicorn app.main:app --reload`.

Abra http://127.0.0.1:8000/docs: dá para testar todos os endpoints pelo navegador.

Testes: `pytest -v`

## Estrutura

```
app/
  main.py       -> rotas da API (as "portas de entrada")
  schemas.py    -> formato dos dados (validação com Pydantic)
  atendente.py  -> lógica que decide a resposta (Claude + plano B por palavra-chave)
tests/
  test_api.py   -> testes automáticos
```

## Roteiro

- [x] **Etapa 1:** API básica, respostas por palavra-chave, histórico em memória, testes
- [x] **Etapa 2:** trocar as palavras-chave por IA de verdade (API do Claude), com histórico e saída estruturada
- [ ] **Etapa 3:** salvar o histórico em banco de dados (SQLite + SQLModel)
- [ ] **Etapa 4:** interface de chat simples (HTML/JS) ou integração com WhatsApp
- [ ] **Etapa 5:** deploy (colocar no ar)
