# main.py — ponto de entrada da API "A Cidadela de Westeros".
#
# Para rodar:  uvicorn app.main:app --reload
# Documentação: http://127.0.0.1:8000/docs

from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlmodel import Session

from app.database import create_db_and_tables, engine
from app.routers import casas, personagens
from app.seed import seed_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Roda na inicialização: cria as tabelas e insere os dados iniciais."""
    create_db_and_tables()
    with Session(engine) as session:
        seed_db(session)
    yield


app = FastAPI(
    title="A Cidadela de Westeros",
    description="CRUD de personagens de Game of Thrones — FastAPI + SQLModel + SQLite",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(personagens.router)
app.include_router(casas.router)


@app.get("/health")
def health():
    """Verifica se a API está no ar. Resposta: {"status": "ok"}."""
    return {"status": "ok"}
