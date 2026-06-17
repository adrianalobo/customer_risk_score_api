"""
Serviço de domínio responsável pela avaliação de Pessoas Expostas Politicamente (PEP).

Encapsula a lógica de verificação do cliente contra listas de PEP,
retornando o fator de risco correspondente caso uma correspondência seja encontrada.
"""
import logging
from typing import Optional

from src.domain.entities.risk_assessment import RiskFactor
from src.domain.interfaces.repositories import PEPListRepository

logger = logging.getLogger(__name__)


class PEPEvaluationService:
    """
    Avalia se um cliente é uma Pessoa Exposta Politicamente (PEP).

    Responsabilidade única: verificar o status PEP e produzir o RiskFactor adequado.
    """

    def __init__(self, repository: PEPListRepository, pep_weight: int) -> None:
        self._repository = repository
        self._pep_weight = pep_weight

    def evaluate(self, name: str) -> Optional[RiskFactor]:
        """
        Verifica o nome do cliente contra a lista de PEPs.

        Args:
            name: Nome completo do cliente a ser verificado.

        Returns:
            RiskFactor se o cliente for identificado como PEP, None caso contrário.
        """
        matches = self._repository.find_by_name(name)
        if not matches:
            return None

        match = matches[0]
        logger.info("Correspondência PEP encontrada para '%s': cargo=%s, país=%s", name, match.get("position"), match.get("country"))

        return RiskFactor(
            factor="PEP Status",
            value=f"{match.get('position')} in {match.get('country')} — risk level: {match.get('risk_level', 'N/A')}",
            weight=self._pep_weight,
        )
