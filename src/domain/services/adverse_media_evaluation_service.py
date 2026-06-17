"""
Serviço de domínio responsável pela avaliação de mídias adversas.

Utiliza dados de enriquecimento para verificar se o cliente possui
ocorrências em mídias adversas (notícias negativas, investigações, etc.),
adicionando um fator de risco proporcional ao número de ocorrências.
"""
import logging
from typing import Optional

from src.domain.entities.enriched_customer import EnrichedCustomerProfile
from src.domain.entities.risk_assessment import RiskFactor

logger = logging.getLogger(__name__)

# Limiar mínimo de hits para considerar como fator de risco
_ADVERSE_MEDIA_THRESHOLD = 1

# Peso base por ocorrência em mídia adversa (limitado ao máximo configurado)
_WEIGHT_PER_HIT = 10
_MAX_ADVERSE_MEDIA_WEIGHT = 30


class AdverseMediaEvaluationService:
    """
    Avalia o risco proveniente de ocorrências em mídias adversas.

    Responsabilidade única: analisar os dados de enriquecimento e produzir
    o RiskFactor correspondente às ocorrências em mídias adversas.
    """

    def evaluate(self, enriched_profile: EnrichedCustomerProfile) -> Optional[RiskFactor]:
        """
        Verifica ocorrências em mídias adversas no perfil enriquecido.

        Args:
            enriched_profile: Perfil do cliente após o processo de enriquecimento.

        Returns:
            RiskFactor se houver ocorrências em mídias adversas, None caso contrário.
        """
        hits = enriched_profile.adverse_media_hits
        if hits < _ADVERSE_MEDIA_THRESHOLD:
            return None

        weight = min(hits * _WEIGHT_PER_HIT, _MAX_ADVERSE_MEDIA_WEIGHT)

        logger.info(
            "Ocorrências em mídias adversas encontradas para o cliente (fonte: %s): hits=%d, peso=%d",
            enriched_profile.enrichment_source,
            hits,
            weight,
        )

        return RiskFactor(
            factor="Adverse Media",
            value=f"{hits} occurrence(s) found via {enriched_profile.enrichment_source}",
            weight=weight,
        )
