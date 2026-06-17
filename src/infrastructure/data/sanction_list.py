"""
Dataset estático de entidades sancionadas para uso em ambiente de desenvolvimento/teste.

Em produção, esta fonte deve ser substituída por uma integração com provedores
oficiais como OFAC SDN List, listas da ONU ou da União Europeia.
"""
from typing import List

SANCTION_LIST: List[dict] = [
    {
        "name": "John Smith",
        "sanctioning_entity": "OFAC",
        "country": "EUA",
        "reason": "Financiamento do terrorismo",
    },
    {
        "name": "Alice Johnson",
        "sanctioning_entity": "ONU",
        "country": "Síria",
        "reason": "Embargo de armas",
    },
    {
        "name": "Carlos Diaz",
        "sanctioning_entity": "UE",
        "country": "Irã",
        "reason": "Proliferação nuclear",
    },
    {
        "name": "Viktor Petrov",
        "sanctioning_entity": "OFAC",
        "country": "Rússia",
        "reason": "Evasão de sanções",
    },
    {
        "name": "Li Wei",
        "sanctioning_entity": "UE",
        "country": "Coreia do Norte",
        "reason": "Financiamento de programa nuclear",
    },
]
