# A Cidadela de Westeros — CRUD Python (FastAPI + SQLModel + SQLite)

Eu criei esta API para gerenciar personagens de Game of Thrones, com
casas ligadas a cada personagem e paginação na listagem. Eu escolhi
FastAPI com SQLModel e SQLite porque queria um CRUD completo, com
validação automática dos dados e uma documentação interativa pronta,
sem precisar de um banco externo.

## O que eu construí

| Parte | O que faz |
| --- | --- |
| `app/main.py` | Eu criei o app FastAPI, registrei as rotas e carrego os dados iniciais na inicialização |
| `app/models.py` | Eu defini as tabelas `personagens` e `casas` com SQLModel |
| `app/schemas.py` | Eu defini o formato dos dados que entram e saem da API (Create/Update/Read) |
| `app/database.py` | Eu configurei a conexão com o SQLite (`cidadela.db`) |
| `app/routers/personagens.py` | Eu implementei as 5 rotas do CRUD de personagens |
| `app/routers/casas.py` | Eu implementei as rotas das casas (Nível 3) |
| `app/seed.py` | Eu cadastrei 11 personagens iniciais (Arya, Jon, Tyrion, Daenerys...) em 6 casas |
| `tests/` | Eu escrevi os testes automatizados com pytest (16 testes) |

## Como eu instalo e rodo (Windows CMD)

```cmd
REM 1) Entro na pasta do projeto
cd DESAFIO_CRUD

REM 2) Crio o ambiente virtual
python -m venv .venv

REM 3) Ativo o ambiente virtual
.venv\Scripts\activate

REM 4) Instalo as dependências
pip install -r requirements.txt

REM 5) Subo o servidor
python -m uvicorn app.main:app --reload
```

Depois eu abro no navegador:

- **Verificação de saúde:** http://127.0.0.1:8000/health
- **Documentação interativa (/docs):** http://127.0.0.1:8000/docs

Na primeira vez que eu subo o servidor, o banco `cidadela.db` é criado
com 11 personagens iniciais em 6 casas. Para parar o servidor: `CTRL+C`.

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

Eu decidi receber a casa como nome (`"casa": "Stark"`) na criação e
na edição, e não como número: se a casa ainda não existir, eu crio
ela automaticamente. Na resposta eu devolvo o nome da casa em `casa`
e o id dela em `casa_id`.

#### Listar com paginação — `GET /personagens?offset=0&limit=5`

Eu devolvo uma lista de personagens. O `offset` pula registros e o
`limit` limita quantos voltam (o padrão é 10 e o máximo é 100).

#### Buscar por id — `GET /personagens/1`

Eu devolvo o personagem com `id` 1. Se não existir: **404** com
`{"detail": "Personagem não encontrado"}`.

#### Editar — `PUT /personagens/1`

Eu só altero os campos enviados:

```json
{
  "idade": 19,
  "titulo": "Assassina"
}
```

O resto continua igual. Id inexistente: **404**.

#### Excluir — `DELETE /personagens/1`

Sucesso: **204** (sem corpo). Id inexistente: **404**.

#### Validação (422)

Eu uso a validação do Pydantic, então a API devolve **422** quando:

- `nome` ou `casa` faltarem (ou vierem vazios);
- `idade` for negativa (ex.: `-5`).

### Casas (Nível 3)

| Método | Rota | O que faz |
| --- | --- | --- |
| GET | `/casas` | Lista as casas (nome, lema, região) |
| POST | `/casas` | Cria uma casa (201, 409 se o nome já existir) |

Exemplo — `POST /casas`:

```json
{
  "nome": "Greyjoy",
  "lema": "Nós não semeamos",
  "regiao": "Ilhas de Ferro"
}
```

Eu não deixo cadastrar duas casas com o mesmo nome: se eu tentar
criar uma casa que já existe, a API devolve **409** com
`{"detail": "Casa já existe"}`.

## Testes

Eu escrevi 16 testes automatizados com pytest, em
`tests/test_personagens.py`, cobrindo criação (201), listagem com e
sem paginação, busca por id, edição, exclusão, os erros 404, as
validações 422 (sem nome, sem casa, idade negativa), a listagem de
casas, a criação de casa duplicada (409) e o `/health`. Os testes usam
um banco SQLite temporário, criado do zero em cada execução, já com os
dados iniciais.

Para rodar:

```cmd
pytest -v
```

Resultado: **16 passed**.

## Prints do /docs

Eu gerei os prints da documentação interativa do Swagger (`/docs`) na
pasta `prints/`:

| Arquivo | O que mostra |
| --- | --- |
| `prints/01-docs-geral.png` | A página `/docs` inteira: título da API, os endpoints de personagens, casas e health, e os schemas |
| `prints/02-docs-personagens.png` | O endpoint `GET /personagens` expandido, com os parâmetros `offset` e `limit` e os exemplos de resposta 200 e 422 |
| `prints/03-docs-execucao.png` | Uma execução real no Swagger: `POST /personagens` criando o Gendry Baratheon, com o corpo enviado e a resposta **201** com o personagem criado |
