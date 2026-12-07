# models.py — as tabelas do banco, definidas com SQLModel.
#
# SQLModel é uma mistura de Pydantic + SQLAlchemy: a mesma classe define
# a tabela do banco E valida os dados que entram/saem da API.

from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class Casa(SQLModel, table=True):
    """Uma casa de Westeros (ex.: Stark, Lannister, Targaryen)."""

    __tablename__ = "casas"

    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str = Field(index=True, unique=True)  # ex.: "Stark" (sem repetir)
    lema: str = ""                              # ex.: "O inverno está chegando"
    regiao: str = ""                            # ex.: "Norte"

    # Relação reversa: uma casa tem vários personagens.
    personagens: list["Personagem"] = Relationship(back_populates="casa_obj")


class Personagem(SQLModel, table=True):
    """Um personagem de Westeros (ex.: Arya Stark)."""

    __tablename__ = "personagens"

    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str = Field(index=True)          # obrigatório
    casa_id: Optional[int] = Field(default=None, foreign_key="casas.id")
    titulo: str = ""                       # ex.: "Ninguém"
    idade: int = Field(default=0, ge=0)    # ge=0: idade nunca pode ser negativa
    vivo: bool = True                      # True = vivo, False = morto

    # Relação: cada personagem pertence a uma casa.
    casa_obj: Optional[Casa] = Relationship(back_populates="personagens")

    @property
    def casa(self) -> str:
        """Nome da casa, para a resposta da API (ex.: "Stark")."""
        return self.casa_obj.nome if self.casa_obj else ""
