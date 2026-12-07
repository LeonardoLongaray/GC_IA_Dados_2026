# test_personagens.py — testes automatizados do CRUD de personagens.
#
# Para rodar:  pytest -v
# Cada teste usa o banco temporário do conftest.py.

# Dados de um personagem válido (usado nos testes de criação).
NOVO_PERSONAGEM = {
    "nome": "Gendry Baratheon",
    "casa": "Baratheon",
    "titulo": "Ferreiro",
    "idade": 24,
    "vivo": True,
}


def test_criar_personagem_retorna_201(client):
    """POST /personagens com dados válidos -> 201 e o personagem criado."""
    resposta = client.post("/personagens", json=NOVO_PERSONAGEM)
    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["nome"] == "Gendry Baratheon"
    assert dados["casa"] == "Baratheon"
    assert dados["idade"] == 24
    assert dados["vivo"] is True
    assert dados["id"] is not None


def test_listar_personagens_traz_seeds(client):
    """GET /personagens -> lista com os personagens iniciais."""
    resposta = client.get("/personagens?limit=100")
    assert resposta.status_code == 200
    nomes = [p["nome"] for p in resposta.json()]
    assert "Arya Stark" in nomes
    assert "Jon Snow" in nomes
    assert "Tyrion Lannister" in nomes
    assert "Daenerys Targaryen" in nomes


def test_listar_personagens_com_paginacao(client):
    """GET /personagens com offset/limit -> devolve só a página pedida."""
    primeira = client.get("/personagens?offset=0&limit=3").json()
    segunda = client.get("/personagens?offset=3&limit=3").json()
    assert len(primeira) == 3
    assert len(segunda) == 3
    # As páginas não podem ter o mesmo personagem.
    ids_primeira = {p["id"] for p in primeira}
    ids_segunda = {p["id"] for p in segunda}
    assert ids_primeira.isdisjoint(ids_segunda)


def test_buscar_personagem_por_id(client):
    """GET /personagens/{id} -> devolve o personagem certo."""
    lista = client.get("/personagens?limit=1").json()
    personagem_id = lista[0]["id"]
    resposta = client.get(f"/personagens/{personagem_id}")
    assert resposta.status_code == 200
    assert resposta.json()["id"] == personagem_id


def test_buscar_personagem_inexistente_retorna_404(client):
    """GET /personagens/99999 -> 404."""
    resposta = client.get("/personagens/99999")
    assert resposta.status_code == 404


def test_atualizar_personagem(client):
    """PUT /personagens/{id} -> altera só os campos enviados."""
    criado = client.post("/personagens", json=NOVO_PERSONAGEM).json()
    resposta = client.put(
        f"/personagens/{criado['id']}",
        json={"idade": 25, "titulo": "Senhor de Ponta Tempestade"},
    )
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["idade"] == 25
    assert dados["titulo"] == "Senhor de Ponta Tempestade"
    assert dados["nome"] == "Gendry Baratheon"  # o resto não mudou


def test_atualizar_personagem_inexistente_retorna_404(client):
    """PUT /personagens/99999 -> 404."""
    resposta = client.put("/personagens/99999", json={"idade": 30})
    assert resposta.status_code == 404


def test_excluir_personagem(client):
    """DELETE /personagens/{id} -> 204 e o personagem some da lista."""
    criado = client.post("/personagens", json=NOVO_PERSONAGEM).json()
    resposta = client.delete(f"/personagens/{criado['id']}")
    assert resposta.status_code == 204
    assert client.get(f"/personagens/{criado['id']}").status_code == 404


def test_excluir_personagem_inexistente_retorna_404(client):
    """DELETE /personagens/99999 -> 404."""
    resposta = client.delete("/personagens/99999")
    assert resposta.status_code == 404


def test_criar_sem_nome_retorna_422(client):
    """POST sem o campo nome -> 422 (nome é obrigatório)."""
    resposta = client.post(
        "/personagens",
        json={"casa": "Stark", "titulo": "Teste", "idade": 20, "vivo": True},
    )
    assert resposta.status_code == 422


def test_criar_sem_casa_retorna_422(client):
    """POST sem o campo casa -> 422 (casa é obrigatória)."""
    resposta = client.post(
        "/personagens",
        json={"nome": "Teste", "titulo": "Teste", "idade": 20, "vivo": True},
    )
    assert resposta.status_code == 422


def test_criar_com_idade_negativa_retorna_422(client):
    """POST com idade -5 -> 422 (idade não pode ser negativa)."""
    resposta = client.post(
        "/personagens",
        json={
            "nome": "Teste",
            "casa": "Stark",
            "titulo": "Teste",
            "idade": -5,
            "vivo": True,
        },
    )
    assert resposta.status_code == 422


def test_listar_casas(client):
    """GET /casas -> lista as casas dos seeds (Nível 3)."""
    resposta = client.get("/casas")
    assert resposta.status_code == 200
    nomes = [c["nome"] for c in resposta.json()]
    assert "Stark" in nomes
    assert "Lannister" in nomes
    assert "Targaryen" in nomes


def test_health(client):
    """GET /health -> 200 com status ok."""
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_criar_casa_duplicada_retorna_409(client):
    """POST /casas com nome já cadastrado (Stark, do seed) -> 409."""
    resposta = client.post(
        "/casas",
        json={"nome": "Stark", "lema": "O inverno está chegando", "regiao": "Norte"},
    )
    assert resposta.status_code == 409
    assert resposta.json()["detail"] == "Casa já existe"


def test_criar_casa_nova_retorna_201_e_repetir_retorna_409(client):
    """POST /casas com nome novo -> 201; repetir o mesmo nome -> 409."""
    dados = {"nome": "Greyjoy", "lema": "Nós não semeamos", "regiao": "Ilhas de Ferro"}
    primeira = client.post("/casas", json=dados)
    assert primeira.status_code == 201
    assert primeira.json()["nome"] == "Greyjoy"
    segunda = client.post("/casas", json=dados)
    assert segunda.status_code == 409
