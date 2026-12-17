# Plano de Casos de Teste - AGENDIX API

## 1. Objetivo
Validar a API do AGENDIX (agendamento para salões de beleza e barbearias): saúde do serviço, página inicial, criação, listagem e exclusão de agendamentos, validação de dados e regra de conflito de horário.

## 2. Escopo e Ambiente
- Python 3.11+, FastAPI, Pydantic
- Banco SQLite. Os testes usam um banco temporário (um por teste), sem afetar o `agendix.db`.
- Testes automatizados com Pytest e `TestClient` (arquivo `test_main.py`)

## 3. Casos de Teste

| ID | Rota | Cenário | Resultado esperado | Teste |
|----|------|---------|--------------------|-------|
| CT-01 | GET /health | Serviço ativo | 200 e `{"status":"ok","service":"AGENDIX"}` | `test_health` |
| CT-02 | GET / | Página inicial | 200, `text/html`, contém "AGENDIX" | `test_pagina_inicial_retorna_html` |
| CT-03 | POST /agendamentos | Dados válidos | 201, com `id` e dados salvos | `test_criar_agendamento_retorna_201` |
| CT-04 | GET /agendamentos | Listar após criar | 200, lista contém o registro criado | `test_listar_agendamentos_contem_o_criado` |
| CT-05 | GET /agendamentos | Ordenação | Lista ordenada por `data_hora` crescente | `test_listagem_ordenada_por_data_hora` |
| CT-06 | POST /agendamentos | Falta `cliente_nome`, `servico` ou `data_hora` | 422 | `test_campo_obrigatorio_ausente_retorna_422` |
| CT-07 | POST /agendamentos | Nome só com espaços | 422 | `test_nome_vazio_retorna_422` |
| CT-08 | POST /agendamentos | `data_hora` em formato inválido | 422 | `test_data_hora_invalida_retorna_422` |
| CT-09 | POST /agendamentos | `status` fora de Confirmado/Cancelado/Concluído | 422 | `test_status_invalido_retorna_422` |
| CT-10 | POST /agendamentos | Data com espaço (`2026-12-20 14:00`) | 201 e data padronizada com `T` | `test_aceita_data_com_espaco_e_padroniza` |
| CT-11 | POST /agendamentos | Mesmo profissional, mesmo horário | 409 (conflito) | `test_mesmo_profissional_no_mesmo_horario_retorna_409` |
| CT-12 | POST /agendamentos | Profissionais diferentes, mesmo horário | 201 | `test_profissionais_diferentes_no_mesmo_horario_sao_permitidos` |
| CT-13 | DELETE /agendamentos/{id} | Id existente | 200 e registro some da lista | `test_excluir_agendamento` |
| CT-14 | DELETE + POST | Horário liberado após exclusão | Novo agendamento aceito (201) | `test_horario_liberado_apos_exclusao` |
| CT-15 | DELETE /agendamentos/{id} | Id inexistente | 404 | `test_excluir_inexistente_retorna_404` |

## 4. Limitações conhecidas
- O conflito de horário compara o horário exato (não considera a duração do serviço).
- Não há autenticação: qualquer pessoa com a URL pode criar e excluir agendamentos.

## 5. Como Executar
```bash
pip install -r requirements.txt
python -m pytest -v
```
