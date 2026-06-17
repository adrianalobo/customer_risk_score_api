"""
Implementação in-memory do repositório de Pessoas Expostas Politicamente (PEP).

Utiliza correspondência fuzzy para tolerar variações de grafia nos nomes.
"""
from typing import List

from thefuzz import fuzz

from src.domain.interfaces.repositories import PEPListRepository
from src.infrastructure.data.pep_list import PEP_LIST


class InMemoryPEPRepository(PEPListRepository):
    """
    Repositório de PEPs baseado em dados estáticos carregados em memória.

    Aplica correspondência fuzzy com limiar configurável para identificar
    variações de nome.
    """

    def __init__(self, fuzzy_threshold: int = 85) -> None:
        self._data = PEP_LIST
        self._fuzzy_threshold = fuzzy_threshold

    def find_by_name(self, name: str) -> List[dict]:
        """
        Busca PEPs por nome com correspondência fuzzy.

        Args:
            name: Nome do cliente a ser verificado.

        Returns:
            Lista de PEPs que correspondem ao nome fornecido.
        """
        return [
            entry
            for entry in self._data
            if fuzz.token_sort_ratio(name.lower(), entry["name"].lower()) >= self._fuzzy_threshold
        ]
