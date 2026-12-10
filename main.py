import sqlite3
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel

DB_PATH = "agendix.db"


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


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AGENDIX API", lifespan=lifespan)


class AgendamentoCreate(BaseModel):
    cliente: str
    servico: str
    data_hora: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "AGENDIX"}


@app.post("/agendamentos", status_code=201)
def criar_agendamento(item: AgendamentoCreate):
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO agendamentos (cliente, servico, data_hora) VALUES (?, ?, ?)",
            (item.cliente, item.servico, item.data_hora),
        )
        novo_id = cursor.lastrowid
    return {"id": novo_id, **item.model_dump()}


from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
import sqlite3

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "agendix.db"
INDEX_PATH = BASE_DIR / "index.html"


def get_connection() -> sqlite3.Connection:
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  return conn


def init_db() -> None:
  with get_connection() as conn:
    conn.execute("""
            CREATE TABLE IF NOT EXISTS agendamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT NOT NULL,
                servico TEXT NOT NULL,
                data_hora TEXT NOT NULL
            )
            """)
    conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
  init_db()
  yield


app = FastAPI(
    title="AGENDIX API",
    description="API de Agendamento para Salões de Beleza e Barbearias",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AgendamentoCreate(BaseModel):
  model_config = ConfigDict(
      json_schema_extra={
          "example": {
              "cliente": "Ana Paula",
              "servico": "Corte e escova",
              "data_hora": "2026-12-10T14:30:00",
          }
      }
  )

  cliente: str = Field(..., min_length=1, description="Nome do cliente")
  servico: str = Field(..., min_length=1, description="Serviço desejado")
  data_hora: str = Field(
      ..., min_length=1, description="Data e horário do atendimento"
  )


class AgendamentoResponse(BaseModel):
  id: int
  cliente: str
  servico: str
  data_hora: str


@app.get("/", include_in_schema=False)
def pagina_inicial():
  if INDEX_PATH.exists():
    return FileResponse(INDEX_PATH)
  return {"mensagem": "AGENDIX API ativa. Acesse /docs para a documentação."}


@app.get("/health", tags=["Status"])
def health_check():
  try:
    with get_connection() as conn:
      conn.execute("SELECT 1")
    return {"status": "ok", "servico": "AGENDIX API"}
  except Exception as exc:
    raise HTTPException(
        status_code=500, detail=f"Erro no banco de dados: {exc}"
    )


@app.post(
    "/agendamentos",
    response_model=AgendamentoResponse,
    status_code=201,
    tags=["Agendamentos"],
)
def criar_agendamento(payload: AgendamentoCreate):
  cliente = payload.cliente.strip()
  servico = payload.servico.strip()
  data_hora = payload.data_hora.strip()

  if not cliente or not servico or not data_hora:
    raise HTTPException(
        status_code=422,
        detail="Os campos 'cliente', 'servico' e 'data_hora' são obrigatórios.",
    )

  try:
    datetime.fromisoformat(data_hora)
  except ValueError:
    raise HTTPException(
        status_code=422,
        detail="Formato inválido em 'data_hora'. Use o padrão AAAA-MM-DDTHH:MM:SS.",
    )

  with get_connection() as conn:
    cursor = conn.execute(
        "INSERT INTO agendamentos (cliente, servico, data_hora) VALUES (?, ?, ?)",
        (cliente, servico, data_hora),
    )
    conn.commit()
    novo_id = cursor.lastrowid

  return AgendamentoResponse(
      id=novo_id,
      cliente=cliente,
      servico=servico,
      data_hora=data_hora,
  )


@app.get(
    "/agendamentos",
    response_model=list[AgendamentoResponse],
    tags=["Agendamentos"],
)
def listar_agendamentos():
  with get_connection() as conn:
    linhas = conn.execute(
        "SELECT id, cliente, servico, data_hora FROM agendamentos ORDER BY data_hora ASC, id ASC"
    ).fetchall()

  return [
      AgendamentoResponse(
          id=linha["id"],
          cliente=linha["cliente"],
          servico=linha["servico"],
          data_hora=linha["data_hora"],
      )
      for linha in linhas
  ]