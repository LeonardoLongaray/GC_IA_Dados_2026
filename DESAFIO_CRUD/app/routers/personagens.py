# routers/personagens.py — as 5 rotas do CRUD de personagens.
#
# POST   /personagens      -> cria (201) / dados inválidos (422)
# GET    /personagens      -> lista com paginação (offset/limit)
# GET    /personagens/{id} -> um só (404 se não existir)
# PUT    /personagens/{id} -> edita (404 se não existir)
# DELETE /personagens/{id} -> exclui (204) (404 se não existir)

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.models import Casa, Personagem
from app.schemas import PersonagemCreate, PersonagemRead, PersonagemUpdate

router = APIRouter(prefix="/personagens", tags=["personagens"])


def _get_or_create_casa(session: Session, nome_casa: str) -> Casa:
    """Busca a casa pelo nome; se não existir, cria uma casa nova."""
    casa = session.exec(select(Casa).where(Casa.nome == nome_casa)).first()
    if casa is None:
        casa = Casa(nome=nome_casa)
        session.add(casa)
        session.commit()
        session.refresh(casa)
    return casa


def _to_read(personagem: Personagem) -> PersonagemRead:
    """Converte o modelo do banco no formato de resposta da API."""
    return PersonagemRead(
        id=personagem.id,
        nome=personagem.nome,
        casa=personagem.casa,  # nome da casa, vindo da relação
        casa_id=personagem.casa_id,
        titulo=personagem.titulo,
        idade=personagem.idade,
        vivo=personagem.vivo,
    )


def _get_or_404(session: Session, personagem_id: int) -> Personagem:
    """Busca o personagem ou devolve erro 404 se o id não existir."""
    personagem = session.get(Personagem, personagem_id)
    if personagem is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    return personagem


@router.post("", response_model=PersonagemRead, status_code=201)
def criar_personagem(
    dados: PersonagemCreate, session: Session = Depends(get_session)
):
    """Cria um personagem. Nome/casa vazios ou idade negativa -> 422."""
    casa = _get_or_create_casa(session, dados.casa)
    personagem = Personagem(
        nome=dados.nome,
        casa_id=casa.id,
        titulo=dados.titulo,
        idade=dados.idade,
        vivo=dados.vivo,
    )
    session.add(personagem)
    session.commit()
    session.refresh(personagem)
    return _to_read(personagem)


@router.get("", response_model=list[PersonagemRead])
def listar_personagens(
    offset: int = 0,  # paginação: quantos registros pular
    limit: int = 10,  # paginação: quantos registros trazer (máx. 100)
    session: Session = Depends(get_session),
):
    """Lista personagens com paginação. Ex.: /personagens?offset=10&limit=5."""
    limit = min(limit, 100)
    personagens = session.exec(
        select(Personagem).offset(offset).limit(limit)
    ).all()
    return [_to_read(p) for p in personagens]


@router.get("/{personagem_id}", response_model=PersonagemRead)
def buscar_personagem(
    personagem_id: int, session: Session = Depends(get_session)
):
    """Busca um personagem pelo id. Id inexistente -> 404."""
    return _to_read(_get_or_404(session, personagem_id))


@router.put("/{personagem_id}", response_model=PersonagemRead)
def atualizar_personagem(
    personagem_id: int,
    dados: PersonagemUpdate,
    session: Session = Depends(get_session),
):
    """Edita um personagem. Só muda os campos enviados. Id inexistente -> 404."""
    personagem = _get_or_404(session, personagem_id)

    # `exclude_unset=True`: só traz os campos que o cliente enviou.
    atualizacoes = dados.model_dump(exclude_unset=True)
    if "casa" in atualizacoes:
        casa = _get_or_create_casa(session, atualizacoes.pop("casa"))
        personagem.casa_id = casa.id

    for campo, valor in atualizacoes.items():
        setattr(personagem, campo, valor)

    session.add(personagem)
    session.commit()
    session.refresh(personagem)
    return _to_read(personagem)


@router.delete("/{personagem_id}", status_code=204)
def excluir_personagem(
    personagem_id: int, session: Session = Depends(get_session)
):
    """Exclui um personagem. Id inexistente -> 404. Sucesso -> 204 (sem corpo)."""
    personagem = _get_or_404(session, personagem_id)
    session.delete(personagem)
    session.commit()
    return None
