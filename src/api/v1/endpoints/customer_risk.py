"""
Endpoint de avaliação de risco de clientes (PLD/AML).

Responsabilidade: receber a requisição HTTP, delegar ao orquestrador de domínio
e serializar a resposta via DTO. Não contém lógica de negócio.
"""
import logging

from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies.container import get_risk_orchestrator
from src.core.exceptions.domain_exceptions import DomainException
from src.domain.dtos.customer_risk_dtos import CustomerRiskScoreRequest, CustomerRiskScoreResponse
from src.domain.services.risk_orchestrator import RiskOrchestrator

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    "/customer-risk-score",
    response_model=CustomerRiskScoreResponse,
    summary="Calcular pontuação de risco do cliente",
    description=(
        "Avalia o risco de um cliente com base em verificações de sanções internacionais, "
        "status PEP, risco do país de residência e mídias adversas. "
        "Retorna a pontuação consolidada e indica se EDD é necessária."
    ),
    responses={
        200: {"description": "Avaliação de risco calculada com sucesso."},
        400: {"description": "Dados do cliente inválidos ou insuficientes."},
        401: {"description": "API Key ausente ou inválida."},
        500: {"description": "Erro interno do servidor."},
    },
)
async def calculate_customer_risk_score(
    request: CustomerRiskScoreRequest,
    orchestrator: RiskOrchestrator = Depends(get_risk_orchestrator),
) -> CustomerRiskScoreResponse:
    """
    Calcula a pontuação de risco PLD/AML de um cliente.

    O pipeline de avaliação inclui:
    1. Enriquecimento do perfil com dados externos.
    2. Verificação em listas de sanções internacionais (OFAC, ONU, UE).
    3. Verificação de status PEP (Pessoa Exposta Politicamente).
    4. Avaliação do risco do país de residência (FATF/GAFI).
    5. Análise de mídias adversas.
    """
    try:
        logger.info(
            "Solicitação de avaliação de risco recebida para customer_id='%s'",
            request.customer_id,
        )

        assessment = orchestrator.assess(
            customer_id=request.customer_id,
            profile=request.customer_profile,
        )

        return CustomerRiskScoreResponse.from_assessment(assessment)

    except DomainException as exc:
        logger.warning(
            "Erro de domínio durante a avaliação de risco para customer_id='%s': %s",
            request.customer_id,
            str(exc),
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.error(
            "Erro inesperado durante a avaliação de risco para customer_id='%s': %s",
            request.customer_id,
            str(exc),
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred. Please try again later.",
        ) from exc
