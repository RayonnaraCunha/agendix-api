# Plano de Casos de Teste - AGENDIX API

## 1. Objetivo
Validar a API do AGENDIX (agendamento para saloes de beleza e barbearias), incluindo verificacao de saude, criacao e listagem de agendamentos com persistencia em SQLite.

## 2. Escopo e Ambiente
- Python 3.15, FastAPI, Pydantic
- Banco de dados SQLite (`agendix.db`)
- Testes automatizados com Pytest e `TestClient`

## 3. Casos de Teste
- **CT-01 (`GET /health`):** retorna HTTP `200` e `{"status": "ok", "service": "AGENDIX"}`. Coberto em `test_health`.
- **CT-02 (`POST /agendamentos`):** envia `cliente`, `servico` e `data_hora`; retorna HTTP `201` com `id` e dados salvos. Coberto em `test_criar_e_listar_agendamento`.
- **CT-03 (`GET /agendamentos`):** consulta a lista; retorna HTTP `200` contendo o registro criado. Coberto em `test_criar_e_listar_agendamento`.
- **CT-04 (`POST /agendamentos` invalido):** envia dados incompletos ou invalidos; espera HTTP `422`. Planejado.

## 4. Como Executar
python -m pytest -v