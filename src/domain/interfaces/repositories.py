"""
Interfaces (portas) dos repositórios de domínio.

Seguindo o padrão Ports & Adapters (Hexagonal Architecture), estas
interfaces definem os contratos que a camada de domínio espera dos
repositórios de dados, sem depender de nenhuma implementação concreta.

A camada de infraestrutura fornece as implementações (adapters).
"""
from abc import ABC, abstractmethod
from typing import List, Optional


class SanctionListRepository(ABC):
    """
    Porta de saída para consulta à lista de sanções.
    Implementações podem buscar dados em memória, banco de dados ou APIs externas.
    """

    @abstractmethod
    def find_by_name(self, name: str) -> List[dict]:
        """Retorna todas as entradas da lista de sanções que correspondem ao nome fornecido."""
        ...


class PEPListRepository(ABC):
    """
    Porta de saída para consulta à lista de Pessoas Expostas Politicamente (PEP).
    """

    @abstractmethod
    def find_by_name(self, name: str) -> List[dict]:
        """Retorna todas as entradas PEP que correspondem ao nome fornecido."""
        ...


class CountryRiskRepository(ABC):
    """
    Porta de saída para consulta ao nível de risco de países.
    """

    @abstractmethod
    def get_risk_by_iso_code(self, iso_code: str) -> Optional[dict]:
        """
        Retorna os dados de risco do país com o código ISO fornecido,
        ou None se o país não estiver classificado como de risco.
        """
        ...
