"""
Serviço de domínio responsável pela avaliação de sanções internacionais.

Encapsula a lógica de verificação do cliente contra listas de sanções,
retornando o fator de risco correspondente caso uma correspondência seja encontrada.
"""
import logging
from typing import Optional

from src.domain.entities.risk_assessment import RiskFactor
from src.domain.interfaces.repositories import SanctionListRepository

logger = logging.getLogger(__name__)


class SanctionEvaluationService:
    """
    Avalia se um cliente está presente em listas de sanções internacionais.

    Responsabilidade única: verificar sanções e produzir o RiskFactor adequado.
    Não conhece outros fatores de risco nem a pontuação final.
    """

    def __init__(self, repository: SanctionListRepository, sanction_weight: int) -> None:
        self._repository = repository
        self._sanction_weight = sanction_weight

    def evaluate(self, name: str) -> Optional[RiskFactor]:
        """
        Verifica o nome do cliente contra a lista de sanções.

        Args:
            name: Nome completo do cliente a ser verificado.

        Returns:
            RiskFactor se uma correspondência for encontrada, None caso contrário.
        """
        matches = self._repository.find_by_name(name)
        if not matches:
            return None

        match = matches[0]
        logger.info("Correspondência em lista de sanções encontrada para '%s': entidade=%s", name, match.get("sanctioning_entity"))

        return RiskFactor(
            factor="Sanction List Match",
            value=f"Found in {match.get('sanctioning_entity')} list — reason: {match.get('reason', 'N/A')}",
            weight=self._sanction_weight,
        )
