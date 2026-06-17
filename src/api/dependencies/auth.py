"""
Dependência de autenticação via API Key para os endpoints protegidos.

Implementa o esquema de autenticação por cabeçalho HTTP (X-API-Key),
retornando HTTP 401 para requisições sem chave válida.
"""
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from src.core.config.settings import settings

_api_key_header = APIKeyHeader(name=settings.API_KEY_NAME, auto_error=False)


async def require_api_key(api_key: str = Security(_api_key_header)) -> str:
    """
    Valida a API Key fornecida no cabeçalho da requisição.

    Args:
        api_key: Valor do cabeçalho X-API-Key (injetado pelo FastAPI).

    Returns:
        A API Key validada.

    Raises:
        HTTPException(401): Se a chave estiver ausente ou for inválida.
    """
    if api_key == settings.API_KEY:
        return api_key

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing API Key.",
        headers={"WWW-Authenticate": "ApiKey"},
    )
