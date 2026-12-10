# AGENDIX API

API REST desenvolvida para o gerenciamento de agendamentos em salões de beleza e barbearias, permitindo verificar o status do serviço, cadastrar novos horários e consultar agendamentos registrados.

## Tecnologias Utilizadas
- **Linguagem:** Python 3.11+
- **Framework Web:** FastAPI
- **Servidor ASGI:** Uvicorn
- **Validação de Dados:** Pydantic
- **Banco de Dados:** SQLite (`agendix.db`)
- **Testes Automatizados:** Pytest e FastAPI `TestClient`
- **Hospedagem / Implantação:** Render (Web Service Python)

---

## Estrutura do Projeto
```text
agendix-api/
├── main.py                           # Aplicação principal e rotas da API
├── test_main.py                      # Testes automatizados com Pytest
├── requisitos.txt                    # Lista de dependências do projeto
├── TestCasePlan.md                   # Plano e casos de teste
├── Manual_do_Usuário.pdf             # Guia de utilização da solução
├── Relatório_de_Utilização_de_IA.pdf # Análise crítica do uso de IA
└── README.md                         # Documentação técnica
