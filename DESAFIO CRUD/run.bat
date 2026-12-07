@echo off
REM run.bat — sobe a API da Cidadela no Windows (CMD).
REM Uso: dentro da pasta do projeto, rode:  run.bat

REM 1) Cria o ambiente virtual, se ainda não existir.
if not exist .venv (
    echo Criando ambiente virtual...
    python -m venv .venv
)

REM 2) Ativa o ambiente virtual.
call .venv\Scripts\activate.bat

REM 3) Instala as dependências.
echo Instalando dependencias...
pip install -r requirements.txt

REM 4) Sobe o servidor. A API fica em http://127.0.0.1:8000
REM    e a documentação em http://127.0.0.1:8000/docs
echo Subindo o servidor em http://127.0.0.1:8000 ...
python -m uvicorn app.main:app --reload
