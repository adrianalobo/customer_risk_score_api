"""
Entrypoint da Customer Risk Scoring API.

Este arquivo está na raiz do projeto para facilitar a execução direta:

    uvicorn main:app --reload

O objeto `app` é criado pela factory `create_app()` definida em
`src/api/application.py`, mantendo a separação entre o ponto de entrada
e a configuração da aplicação.
"""
from src.api.application import create_app

app = create_app()
