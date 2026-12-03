# AGENDIX API

API REST desenvolvida em Python com **FastAPI** e **SQLite** para gerenciamento de agendamentos de salões de beleza e barbearias.

## Tecnologias
- Python 3.15
- FastAPI & Uvicorn
- Pydantic
- SQLite
- Pytest

## Como executar
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn main:app --reload

Acesse a documentação interativa em: `http://127.0.0.1:8000/docs`

## Como rodar os testes
python -m pytest -v