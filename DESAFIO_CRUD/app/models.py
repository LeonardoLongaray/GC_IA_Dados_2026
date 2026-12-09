from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class Casa(SQLModel, table=True):
    """Uma casa de Westeros (ex.: Stark, Lannister, Targaryen)."""

    __tablename__ = "casas"

    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str = Field(index=True, unique=True)
    lema: str = ""
    regiao: str = ""


    personagens: list["Personagem"] = Relationship(back_populates="casa_obj")


class Personagem(SQLModel, table=True):
    """Um personagem de Westeros (ex.: Arya Stark)."""

    __tablename__ = "personagens"

    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str = Field(index=True)
    casa_id: Optional[int] = Field(default=None, foreign_key="casas.id")
    titulo: str = ""
    idade: int = Field(default=0, ge=0)
    vivo: bool = True


    casa_obj: Optional[Casa] = Relationship(back_populates="personagens")

    @property
    def casa(self) -> str:
        """Nome da casa, para a resposta da API (ex.: "Stark")."""
        return self.casa_obj.nome if self.casa_obj else ""
