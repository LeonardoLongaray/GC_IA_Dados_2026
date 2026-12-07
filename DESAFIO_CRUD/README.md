# A Cidadela de Westeros — CRUD Python (FastAPI + SQLModel + SQLite)

API para gerenciar personagens de Game of Thrones, com
casas ligadas a cada personagem e paginação na listagem.

## O que o projeto tem

| Parte | O que faz |
| --- | --- |
| `app/main.py` | Cria o app FastAPI, registra as rotas e carrega os dados iniciais |
| `app/models.py` | Tabelas `personagens` e `casas` (SQLModel) |
| `app/schemas.py` | Formato dos dados que entram/saem da API (Create/Update/Read) |
| `app/database.py` | Conexão com o SQLite (`cidadela.db`) |
| `app/routers/personagens.py` | As 5 rotas do CRUD de personagens |
| `app/routers/casas.py` | Rotas das casas (Nível 3) |
| `app/seed.py` | 11 personagens iniciais (Arya, Jon, Tyrion, Daenerys...) |
| `tests/` | Testes automatizados com pytest (14 testes) |

## Como instalar e rodar (Windows CMD)

```cmd
REM 1) Entre na pasta do projeto
cd DESAFIO_CRUD

REM 2) Crie o ambiente virtual
python -m venv .venv

REM 3) Ative o ambiente virtual
.venv\Scripts\activate

REM 4) Instale as dependências
pip install -r requirements.txt

REM 5) Suba o servidor
python -m uvicorn app.main:app --reload
```

> Atalho: é só rodar `run.bat` — ele faz os passos 2 a 5 sozinho.

Depois abra no navegador:

- **API (mensagem de boas-vindas):** http://127.0.0.1:8000/health
- **Documentação interativa (/docs):** http://127.0.0.1:8000/docs

Na primeira vez que o servidor sobe, o banco `cidadela.db` é criado com
11 personagens iniciais. Para parar o servidor: `CTRL+C`.

## Endpoints

### Personagens

| Método | Rota | O que faz |
| --- | --- | --- |
| POST | `/personagens` | Cria um personagem (201) |
| GET | `/personagens` | Lista com paginação (`?offset=0&limit=10`) |
| GET | `/personagens/{id}` | Busca um personagem (404 se não existir) |
| PUT | `/personagens/{id}` | Edita um personagem (404 se não existir) |
| DELETE | `/personagens/{id}` | Exclui um personagem (204) |

#### Criar um personagem — `POST /personagens`

```json
{
  "nome": "Arya Stark",
  "casa": "Stark",
  "titulo": "Ninguém",
  "idade": 18,
  "vivo": true
}
```

Resposta (201):

```json
{
  "id": 1,
  "nome": "Arya Stark",
  "casa": "Stark",
  "casa_id": 1,
  "titulo": "Ninguém",
  "idade": 18,
  "vivo": true
}
```

#### Listar com paginação — `GET /personagens?offset=0&limit=5`

Devolve uma lista de personagens. `offset` pula registros e `limit`
limita quantos voltam (máximo 100).

#### Buscar por id — `GET /personagens/1`

Devolve o personagem com `id` 1. Se não existir: **404** com
`{"detail": "Personagem não encontrado"}`.

#### Editar — `PUT /personagens/1`

Só muda os campos enviados:

```json
{
  "idade": 19,
  "titulo": "Assassina"
}
```

#### Excluir — `DELETE /personagens/1`

Sucesso: **204** (sem corpo). Id inexistente: **404**.

#### Validação (422)

A API devolve **422** quando:

- `nome` ou `casa` faltarem (ou vierem vazios);
- `idade` for negativa (ex.: `-5`).

### Casas (Nível 3)

| Método | Rota | O que faz |
| --- | --- | --- |
| GET | `/casas` | Lista as casas (nome, lema, região) |
| POST | `/casas` | Cria uma casa (201) |

Exemplo — `POST /casas`:

```json
{
  "nome": "Greyjoy",
  "lema": "Nós não semeamos",
  "regiao": "Ilhas de Ferro"
}
```