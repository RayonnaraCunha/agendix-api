from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import sqlite3
from typing import List, Optional

app = FastAPI(title="AGENDIX API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_NAME = "agendix.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_nome TEXT NOT NULL,
            cliente_telefone TEXT,
            servico TEXT NOT NULL,
            profissional TEXT,
            data_hora TEXT NOT NULL,
            observacoes TEXT,
            status TEXT DEFAULT 'Confirmado'
        )
    """)
    conn.commit()
    conn.close()

init_db()

class AgendamentoCreate(BaseModel):
    cliente_nome: str
    cliente_telefone: Optional[str] = ""
    servico: str
    profissional: Optional[str] = ""
    data_hora: str
    observacoes: Optional[str] = ""
    status: Optional[str] = "Confirmado"

class AgendamentoResponse(AgendamentoCreate):
    id: int

@app.get("/")
def ler_pagina_inicial():
    return FileResponse("index.html")

@app.get("/agendamentos", response_model=List[AgendamentoResponse])
def listar_agendamentos():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM agendamentos ORDER BY data_hora ASC").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.post("/agendamentos", response_model=AgendamentoResponse)
def criar_agendamento(agendamento: AgendamentoCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO agendamentos (cliente_nome, cliente_telefone, servico, profissional, data_hora, observacoes, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            agendamento.cliente_nome,
            agendamento.cliente_telefone,
            agendamento.servico,
            agendamento.profissional,
            agendamento.data_hora,
            agendamento.observacoes,
            agendamento.status,
        ),
    )
    conn.commit()
    novo_id = cursor.lastrowid
    novo_item = conn.execute("SELECT * FROM agendamentos WHERE id = ?", (novo_id,)).fetchone()
    conn.close()
    return dict(novo_item)

@app.delete("/agendamentos/{agendamento_id}")
def deletar_agendamento(agendamento_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM agendamentos WHERE id = ?", (agendamento_id,))
    conn.commit()
    deletados = cursor.rowcount
    conn.close()
    if deletados == 0:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    return {"mensagem": "Agendamento removido com sucesso"}