"""
Implementação in-memory do repositório de sanções.

Utiliza correspondência fuzzy (thefuzz) para tolerar variações de grafia
nos nomes, o que é essencial para detecção eficaz em listas de sanções.
"""
from typing import List

from thefuzz import fuzz

from src.domain.interfaces.repositories import SanctionListRepository
from src.infrastructure.data.sanction_list import SANCTION_LIST


class InMemorySanctionRepository(SanctionListRepository):
    """
    Repositório de sanções baseado em dados estáticos carregados em memória.

    Aplica correspondência fuzzy com limiar configurável para identificar
    variações de nome (erros de digitação, transliterações, apelidos).
    """

    def __init__(self, fuzzy_threshold: int = 85) -> None:
        self._data = SANCTION_LIST
        self._fuzzy_threshold = fuzzy_threshold

    def find_by_name(self, name: str) -> List[dict]:
        """
        Busca entidades sancionadas por nome com correspondência fuzzy.

        Args:
            name: Nome do cliente a ser verificado.

        Returns:
            Lista de entidades sancionadas que correspondem ao nome fornecido.
        """
        return [
            entry
            for entry in self._data
            if fuzz.token_sort_ratio(name.lower(), entry["name"].lower()) >= self._fuzzy_threshold
        ]
