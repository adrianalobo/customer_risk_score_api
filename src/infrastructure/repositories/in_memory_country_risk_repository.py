"""
Implementação in-memory do repositório de risco de países.

Busca o nível de risco de um país pelo seu código ISO 3166-1 alpha-2,
consultando as listas de países de alto e médio risco.
"""
from typing import Optional

from src.domain.interfaces.repositories import CountryRiskRepository
from src.infrastructure.data.risk_countries import HIGH_RISK_COUNTRIES, MEDIUM_RISK_COUNTRIES

# Lista consolidada de todos os países de risco (alto + médio)
_ALL_RISK_COUNTRIES = HIGH_RISK_COUNTRIES + MEDIUM_RISK_COUNTRIES


class InMemoryCountryRiskRepository(CountryRiskRepository):
    """
    Repositório de risco de países baseado em dados estáticos em memória.

    Realiza busca exata pelo código ISO 3166-1 alpha-2 do país.
    """

    def __init__(self) -> None:
        # Indexa por iso_code para busca O(1)
        self._index: dict[str, dict] = {
            country["iso_code"]: country for country in _ALL_RISK_COUNTRIES
        }

    def get_risk_by_iso_code(self, iso_code: str) -> Optional[dict]:
        """
        Retorna os dados de risco do país com o código ISO fornecido.

        Args:
            iso_code: Código ISO 3166-1 alpha-2 do país (case-sensitive, ex: 'IR').

        Returns:
            Dicionário com dados do país (name, iso_code, risk_category),
            ou None se o país não estiver classificado como de risco.
        """
        return self._index.get(iso_code)
