"""
Factory da aplicação FastAPI.

Centraliza a criação e configuração da instância do FastAPI,
incluindo roteadores, middlewares e handlers de exceção globais.
Separar a factory do entrypoint (main.py) facilita testes de integração,
pois os testes podem importar `create_app()` sem iniciar o servidor.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.v1.router import api_v1_router
from src.core.config.settings import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)


def create_app() -> FastAPI:
    """
    Cria e configura a instância do FastAPI.

    Returns:
        Instância configurada do FastAPI pronta para ser servida.
    """
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description=(
            "API para avaliação de risco de clientes (PLD/AML). "
            "Verifica sanções internacionais, status PEP, risco de país e mídias adversas."
        ),
        contact={
            "name": "Risk Engineering Team",
            "email": "risk-api@example.com",
        },
        license_info={
            "name": "Proprietary",
        },
    )

    # ------------------------------------------------------------------
    # Middlewares
    # ------------------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Restringir em produção
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ------------------------------------------------------------------
    # Routers
    # ------------------------------------------------------------------
    app.include_router(api_v1_router, prefix=settings.API_V1_STR)

    # ------------------------------------------------------------------
    # System endpoints
    # ------------------------------------------------------------------
    @app.get("/health", tags=["System"], summary="Health check")
    async def health_check() -> dict:
        """Verifica se a API está operacional."""
        return {"status": "healthy", "version": settings.VERSION}

    return app
