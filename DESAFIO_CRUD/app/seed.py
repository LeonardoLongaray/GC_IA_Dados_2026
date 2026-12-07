# seed.py — dados iniciais (fictícios) da Cidadela.
#
# Roda uma vez, na primeira inicialização: se o banco já tiver
# personagens, não insere nada de novo (não duplica).

from sqlmodel import Session, select

from app.models import Casa, Personagem

# Casas conhecidas: nome -> (lema, região)
CASAS_SEED = {
    "Stark": ("O inverno está chegando", "Norte"),
    "Lannister": ("Ouça-me rugir", "Terras Ocidentais"),
    "Targaryen": ("Fogo e Sangue", "Pedra do Dragão"),
    "Baratheon": ("Nossa é a fúria", "Ponta Tempestade"),
    "Tarly": ("Primeiros na batalha", "Monte Chifre"),
    "Tarth": ("A luz do sol", "Tarth"),
}

# Personagens iniciais: (nome, casa, título, idade, vivo)
PERSONAGENS_SEED = [
    ("Arya Stark", "Stark", "Ninguém", 18, True),
    ("Jon Snow", "Stark", "Rei do Norte", 23, True),
    ("Sansa Stark", "Stark", "Senhora de Winterfell", 20, True),
    ("Bran Stark", "Stark", "Corvo de Três Olhos", 17, True),
    ("Tyrion Lannister", "Lannister", "Mão do Rei", 39, True),
    ("Cersei Lannister", "Lannister", "Rainha dos Sete Reinos", 42, False),
    ("Jaime Lannister", "Lannister", "Regicida", 42, False),
    ("Daenerys Targaryen", "Targaryen", "Mãe dos Dragões", 23, False),
    ("Robert Baratheon", "Baratheon", "Rei dos Sete Reinos", 41, False),
    ("Samwell Tarly", "Tarly", "Grande Meistre", 25, True),
    ("Brienne de Tarth", "Tarth", "Senhora de Tarth", 32, True),
]


def seed_db(session: Session) -> int:
    """Insere casas e personagens iniciais se o banco estiver vazio.

    Retorna quantos personagens foram inseridos (0 se já havia dados).
    """
    # Se já existe algum personagem, não faz nada (evita duplicar).
    if session.exec(select(Personagem)).first() is not None:
        return 0

    casas: dict[str, Casa] = {}
    for nome, (lema, regiao) in CASAS_SEED.items():
        casa = Casa(nome=nome, lema=lema, regiao=regiao)
        session.add(casa)
        casas[nome] = casa
    session.commit()  # precisa do commit para as casas ganharem id

    for nome, casa_nome, titulo, idade, vivo in PERSONAGENS_SEED:
        session.add(
            Personagem(
                nome=nome,
                casa_id=casas[casa_nome].id,
                titulo=titulo,
                idade=idade,
                vivo=vivo,
            )
        )
    session.commit()
    return len(PERSONAGENS_SEED)
