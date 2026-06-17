"""
Entidade que representa o perfil do cliente após o processo de enriquecimento.

O enriquecimento adiciona dados externos ao perfil original, como histórico
de transações, fontes de renda declaradas e dados de KYC complementares,
que são usados para refinar a avaliação de risco.
"""
from typing import Optional
from pydantic import BaseModel, Field

from src.domain.entities.customer import CustomerProfile


class EnrichedCustomerProfile(BaseModel):
    """
    Perfil do cliente enriquecido com dados adicionais obtidos de fontes externas.
    Estende o CustomerProfile com informações que permitem uma avaliação mais precisa.
    """

    profile: CustomerProfile = Field(..., description="Perfil original do cliente")
    monthly_transaction_volume: Optional[float] = Field(
        None, description="Volume médio mensal de transações em USD"
    )
    declared_income_range: Optional[str] = Field(
        None, description="Faixa de renda declarada (ex: 'USD 50k-100k/year')"
    )
    kyc_tier: Optional[str] = Field(
        None, description="Nível de KYC completado (ex: 'BASIC', 'ENHANCED', 'FULL')"
    )
    adverse_media_hits: int = Field(
        default=0, description="Número de ocorrências em mídias adversas encontradas"
    )
    enrichment_source: str = Field(
        default="internal", description="Fonte do enriquecimento (ex: 'internal', 'external_provider')"
    )
