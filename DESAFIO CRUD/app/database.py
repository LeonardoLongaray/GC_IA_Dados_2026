# database.py — conexão com o banco SQLite e sessão do SQLModel.
#
# Por que um arquivo só para isso? Para que o resto do código não precise
# saber ONDE o banco está: ele só pede uma sessão com `get_session()`.

from sqlmodel import SQLModel, Session, create_engine

# SQLite em arquivo local. `check_same_thread=False` é necessário porque o
# FastAPI atende cada requisição em uma thread diferente.
DATABASE_URL = "sqlite:///./cidadela.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def create_db_and_tables() -> None:
    """Cria as tabelas no banco (se ainda não existirem)."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Dependência do FastAPI: abre uma sessão e fecha ao fim da requisição."""
    with Session(engine) as session:
        yield session
