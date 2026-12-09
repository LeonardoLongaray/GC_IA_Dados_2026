import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.main import app
from app.seed import seed_db


@pytest.fixture(name="client")
def client_fixture(tmp_path):
    """Cria o app de teste com banco temporário e devolve um TestClient."""
    db_path = tmp_path / "teste.db"
    engine = create_engine(
        f"sqlite:///{db_path}", connect_args={"check_same_thread": False}
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        seed_db(session)

    def get_session_override():
        with Session(engine) as session:
            yield session


    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
