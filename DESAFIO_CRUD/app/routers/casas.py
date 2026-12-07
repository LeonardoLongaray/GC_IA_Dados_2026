# routers/casas.py — rotas das casas (Nível 3 / bônus).
#
# GET  /casas -> lista as casas cadastradas
# POST /casas -> cria uma casa (201) / nome duplicado (409)

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.models import Casa
from app.schemas import CasaCreate, CasaRead

router = APIRouter(prefix="/casas", tags=["casas"])


@router.get("", response_model=list[CasaRead])
def listar_casas(session: Session = Depends(get_session)):
    """Lista todas as casas."""
    return session.exec(select(Casa)).all()


@router.post("", response_model=CasaRead, status_code=201)
def criar_casa(dados: CasaCreate, session: Session = Depends(get_session)):
    """Cria uma casa (nome, lema e região). Nome duplicado -> 409."""
    existente = session.exec(select(Casa).where(Casa.nome == dados.nome)).first()
    if existente is not None:
        raise HTTPException(status_code=409, detail="Casa já existe")
    casa = Casa(nome=dados.nome, lema=dados.lema, regiao=dados.regiao)
    session.add(casa)
    session.commit()
    session.refresh(casa)
    return casa
