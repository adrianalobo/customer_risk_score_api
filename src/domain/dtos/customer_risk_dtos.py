"""
Data Transfer Objects (DTOs) para o endpoint de avaliação de risco.

DTOs são contratos de entrada e saída da API. Eles desacoplam o modelo
de domínio da representação HTTP, permitindo que cada camada evolua
de forma independente.

Convenção de nomenclatura:
  - *Request  → dados recebidos do cliente HTTP
  - *Response → dados retornados ao cliente HTTP
"""
from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from src.domain.entities.customer import CustomerProfile
from src.domain.entities.risk_assessment import RiskFactor


# ---------------------------------------------------------------------------
# Request DTOs
# ---------------------------------------------------------------------------


class CustomerRiskScoreRequest(BaseModel):
    """
    DTO de entrada para a requisição de cálculo de risco de um cliente.
    Utiliza camelCase nos campos para compatibilidade com clientes JSON
    convencionais (JavaScript/TypeScript).
    """

    customer_id: str = Field(..., alias="customerId", description="Identificador único do cliente")
    customer_profile: CustomerProfile = Field(
        ..., alias="customerProfile", description="Dados do perfil do cliente"
    )

    model_config = {"populate_by_name": True}


# ---------------------------------------------------------------------------
# Response DTOs
# ---------------------------------------------------------------------------


class RiskFactorResponse(BaseModel):
    """DTO de saída para um fator de risco individual."""

    factor: str
    value: str
    weight: int


class CustomerRiskScoreResponse(BaseModel):
    """
    DTO de saída com o resultado completo da avaliação de risco.
    Serializa os dados do domínio em um formato adequado para a API REST.
    """

    customer_id: str = Field(..., serialization_alias="customerId")
    risk_score: int = Field(..., serialization_alias="riskScore")
    risk_factors: List[RiskFactorResponse] = Field(..., serialization_alias="riskFactors")
    enhanced_due_diligence_required: bool = Field(
        ..., serialization_alias="enhancedDueDiligenceRequired"
    )
    score_timestamp: datetime = Field(..., serialization_alias="scoreTimestamp")

    model_config = {"populate_by_name": True, "by_alias": True}

    @classmethod
    def from_assessment(cls, assessment) -> "CustomerRiskScoreResponse":
        """
        Fábrica que converte um RiskAssessment de domínio para o DTO de resposta.
        Centraliza a lógica de mapeamento entre as camadas.
        """
        return cls(
            customer_id=assessment.customer_id,
            risk_score=assessment.risk_score,
            risk_factors=[
                RiskFactorResponse(factor=f.factor, value=f.value, weight=f.weight)
                for f in assessment.risk_factors
            ],
            enhanced_due_diligence_required=assessment.enhanced_due_diligence_required,
            score_timestamp=assessment.assessed_at,
        )
