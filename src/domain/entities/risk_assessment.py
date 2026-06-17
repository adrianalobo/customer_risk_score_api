"""
Entidades de domínio relacionadas à avaliação de risco.

RiskFactor representa um fator individual identificado durante a análise.
RiskAssessment representa o resultado consolidado da avaliação de risco.
"""
from datetime import datetime, timezone
from typing import List
from pydantic import BaseModel, Field


class RiskFactor(BaseModel):
    """
    Fator de risco identificado durante a avaliação de um cliente.
    Cada fator possui um nome descritivo, o valor encontrado e
    o peso que ele representa na pontuação final.
    """

    factor: str = Field(..., description="Nome do fator de risco (ex: 'Sanction List Match')")
    value: str = Field(..., description="Valor ou detalhe encontrado para o fator")
    weight: int = Field(..., ge=0, le=100, description="Peso do fator na pontuação total (0-100)")


class RiskAssessment(BaseModel):
    """
    Resultado consolidado da avaliação de risco de um cliente.
    Agrega todos os fatores identificados e a pontuação final calculada.
    """

    customer_id: str = Field(..., description="Identificador único do cliente avaliado")
    risk_score: int = Field(..., ge=0, le=100, description="Pontuação de risco final (0-100)")
    risk_factors: List[RiskFactor] = Field(default_factory=list, description="Lista de fatores de risco identificados")
    enhanced_due_diligence_required: bool = Field(
        ..., description="Indica se Diligência Devida Aprimorada (EDD) é necessária"
    )
    assessed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp UTC da avaliação",
    )
