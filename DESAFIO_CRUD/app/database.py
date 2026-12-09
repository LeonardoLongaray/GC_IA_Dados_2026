from sqlmodel import SQLModel, Session, create_engine


DATABASE_URL = "sqlite:///./cidadela.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def create_db_and_tables() -> None:
    """Cria as tabelas no banco (se ainda não existirem)."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Dependência do FastAPI: abre uma sessão e fecha ao fim da requisição."""
    with Session(engine) as session:
        yield session
