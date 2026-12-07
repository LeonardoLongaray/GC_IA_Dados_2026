# schemas.py — o formato dos dados que entram e saem da API.
# Por que separar do models.py? O modelo é a TABELA do banco. Os schemas
# são o CONTRATO da API: o que o cliente pode enviar (Create/Update) e o
# que ele recebe de volta (Read). Assim o `id` nunca é enviado na criação,
# e a casa chega como nome ("Stark"), não como número.

from typing import Optional

from pydantic import Field as PydanticField
from sqlmodel import Field, SQLModel


class PersonagemCreate(SQLModel):
    """Dados para CRIAR um personagem (POST /personagens)."""

    nome: str = PydanticField(min_length=1)   # obrigatório, não pode ser vazio
    casa: str = PydanticField(min_length=1)   # obrigatório, nome da casa
    titulo: str = ""                          # ex.: "Ninguém"
    idade: int = PydanticField(default=0, ge=0)  # ge=0: idade negativa dá 422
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
