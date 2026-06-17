"""
Serviço de domínio responsável pela avaliação de risco associado ao país do cliente.

Verifica se o país de residência do cliente está classificado como de alto
ou médio risco, retornando o fator de risco com o peso correspondente.
"""
import logging
from typing import Optional

from src.domain.entities.risk_assessment import RiskFactor
from src.domain.interfaces.repositories import CountryRiskRepository

logger = logging.getLogger(__name__)

# Mapeamento de categoria de risco para o nome do fator exibido na resposta
_RISK_CATEGORY_LABEL = {
    "Alto": "High Risk Country",
    "Médio": "Medium Risk Country",
}


class CountryRiskEvaluationService:
    """
    Avalia o risco associado ao país de residência do cliente.

    Responsabilidade única: verificar o risco do país e produzir o RiskFactor
    com o peso correto (alto ou médio risco).
    """

    def __init__(
        self,
        repository: CountryRiskRepository,
        high_risk_weight: int,
        medium_risk_weight: int,
    ) -> None:
        self._repository = repository
        self._high_risk_weight = high_risk_weight
        self._medium_risk_weight = medium_risk_weight

    def evaluate(self, iso_code: str) -> Optional[RiskFactor]:
        """
        Verifica o nível de risco do país com o código ISO fornecido.

        Args:
            iso_code: Código ISO 3166-1 alpha-2 do país (ex: 'IR', 'KP').

        Returns:
            RiskFactor com o peso adequado ao nível de risco do país,
            ou None se o país não estiver classificado como de risco.
        """
        country_data = self._repository.get_risk_by_iso_code(iso_code)
        if not country_data:
            return None

        risk_category = country_data.get("risk_category", "")
        weight = (
            self._high_risk_weight
            if risk_category == "Alto"
            else self._medium_risk_weight
        )
        factor_label = _RISK_CATEGORY_LABEL.get(risk_category, f"{risk_category} Risk Country")

        logger.info(
            "Risco de país identificado para ISO '%s': categoria=%s, peso=%d",
            iso_code,
            risk_category,
            weight,
        )

        return RiskFactor(
            factor=factor_label,
            value=country_data.get("name", iso_code),
            weight=weight,
        )
