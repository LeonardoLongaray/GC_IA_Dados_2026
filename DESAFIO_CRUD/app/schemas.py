from typing import Optional

from pydantic import Field as PydanticField
from sqlmodel import SQLModel


class PersonagemCreate(SQLModel):
    """Dados para CRIAR um personagem (POST /personagens)."""

    nome: str = PydanticField(min_length=1)
    casa: str = PydanticField(min_length=1)
    titulo: str = ""
    idade: int = PydanticField(default=0, ge=0)
    vivo: bool = True


class PersonagemUpdate(SQLModel):
    """Dados para EDITAR um personagem (PUT /personagens/{id}).

    Tudo opcional: só muda o que for enviado.
    """

    nome: Optional[str] = None
    casa: Optional[str] = None
    titulo: Optional[str] = None
    idade: Optional[int] = PydanticField(default=None, ge=0)
    vivo: Optional[bool] = None


class PersonagemRead(SQLModel):
    """Dados que a API DEVOLVE (resposta de GET/POST/PUT)."""

    id: int
    nome: str
    casa: str
    casa_id: Optional[int] = None
    titulo: str
    idade: int
    vivo: bool


class CasaCreate(SQLModel):
    """Dados para CRIAR uma casa (POST /casas)."""

    nome: str = PydanticField(min_length=1)
    lema: str = ""
    regiao: str = ""


class CasaRead(SQLModel):
    """Dados que a API DEVOLVE para uma casa."""

    id: int
    nome: str
    lema: str
    regiao: str
