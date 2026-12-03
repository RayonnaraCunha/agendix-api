Set-Content -Path "main.py" -Value @"
import sqlite3
from fastapi import FastAPI
from pydantic import BaseModel

DB_PATH = "agendix.db"

app = FastAPI(title="AGENDIX API")


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS agendamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT NOT NULL,
                servico TEXT NOT NULL,
                data_hora TEXT NOT NULL
            )
            """
        )


class AgendamentoCreate(BaseModel):
    cliente: str
    servico: str
    data_hora: str


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "service": "AGENDIX"}


@app.post("/agendamentos", status_code=201)
def criar_agendamento(item: AgendamentoCreate):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO agendamentos (cliente, servico, data_hora) VALUES (?, ?, ?)",
            (item.cliente, item.servico, item.data_hora),
        )
        novo_id = cursor.lastrowid
    return {"id": novo_id, **item.model_dump()}


@app.get("/agendamentos")
def listar_agendamentos():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, cliente, servico, data_hora FROM agendamentos ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]
"@