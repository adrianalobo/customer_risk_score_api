"""
Roteador principal da versão 1 da API.

Agrega todos os endpoints da v1 e aplica a dependência de autenticação
globalmente, garantindo que todos os recursos sejam protegidos por API Key.
"""
from fastapi import APIRouter, Depends

from src.api.dependencies.auth import require_api_key
from src.api.v1.endpoints import customer_risk

api_v1_router = APIRouter()

api_v1_router.include_router(
    customer_risk.router,
    tags=["Customer Risk Assessment"],
    dependencies=[Depends(require_api_key)],
)
