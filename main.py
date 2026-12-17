"""AGENDIX API - agendamentos para salões de beleza e barbearias."""

import os
import sqlite3
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime
from pathlib import Path
from typing import List, Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

BASE_DIR = Path(__file__).resolve().parent

# Configuráveis por variável de ambiente (ver README).
DB_NAME = os.getenv("DB_PATH", "agendix.db")
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",")]

Status = Literal["Confirmado", "Cancelado", "Concluído"]


@contextmanager
def get_db():
    """Abre a conexão, confirma (commit) ao final e sempre fecha."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_db() as conn:
        conn.execute(
            """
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
            """
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AGENDIX API", version="1.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AgendamentoCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    cliente_nome: str = Field(min_length=1, max_length=100)
    cliente_telefone: Optional[str] = Field(default="", max_length=30)
    servico: str = Field(min_length=1, max_length=100)
    profissional: Optional[str] = Field(default="", max_length=100)
    data_hora: str
    observacoes: Optional[str] = Field(default="", max_length=500)
    status: Status = "Confirmado"

    @field_validator("data_hora")
    @classmethod
    def validar_data_hora(cls, valor: str) -> str:
        """Aceita 'AAAA-MM-DDTHH:MM' ou 'AAAA-MM-DD HH:MM' e padroniza o formato."""
        try:
            dt = datetime.fromisoformat(valor.strip())
        except ValueError:
            raise ValueError("data_hora inválida. Use o formato AAAA-MM-DDTHH:MM")
        return dt.strftime("%Y-%m-%dT%H:%M")


class AgendamentoResponse(AgendamentoCreate):
    id: int


@app.get("/health", tags=["Sistema"])
def health():
    """Verifica se o serviço está ativo."""
    return {"status": "ok", "service": "AGENDIX"}


@app.get("/", include_in_schema=False)
def ler_pagina_inicial():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/agendamentos", response_model=List[AgendamentoResponse], tags=["Agendamentos"])
def listar_agendamentos():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM agendamentos ORDER BY data_hora ASC").fetchall()
    return [dict(row) for row in rows]


@app.post(
    "/agendamentos",
    response_model=AgendamentoResponse,
    status_code=201,
    tags=["Agendamentos"],
)
def criar_agendamento(agendamento: AgendamentoCreate):
    with get_db() as conn:
        # Regra de negócio: o mesmo profissional não pode ter dois
        # atendimentos ativos no mesmo horário.
        if agendamento.profissional and agendamento.status != "Cancelado":
            conflito = conn.execute(
                """
                SELECT id FROM agendamentos
                WHERE profissional = ? COLLATE NOCASE
                  AND data_hora = ?
                  AND status != 'Cancelado'
                """,
                (agendamento.profissional, agendamento.data_hora),
            ).fetchone()
            if conflito:
                raise HTTPException(
                    status_code=409,
                    detail="Este profissional já possui um agendamento neste horário.",
                )

        cursor = conn.execute(
            """
            INSERT INTO agendamentos
                (cliente_nome, cliente_telefone, servico, profissional, data_hora, observacoes, status)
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
        novo = conn.execute(
            "SELECT * FROM agendamentos WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return dict(novo)


@app.delete("/agendamentos/{agendamento_id}", tags=["Agendamentos"])
def deletar_agendamento(agendamento_id: int):
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM agendamentos WHERE id = ?", (agendamento_id,))
        removidos = cursor.rowcount
    if removidos == 0:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    return {"mensagem": "Agendamento removido com sucesso"}
