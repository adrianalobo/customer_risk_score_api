"""
Dataset estático de Pessoas Expostas Politicamente (PEP) para uso em desenvolvimento/teste.

Em produção, esta fonte deve ser substituída por integração com provedores
especializados como World-Check, Dow Jones Risk & Compliance ou similares.
"""
from typing import List

PEP_LIST: List[dict] = [
    {
        "name": "Maria Garcia",
        "position": "Ministra da Fazenda",
        "country": "Brasil",
        "risk_level": "Alto",
    },
    {
        "name": "John Doe",
        "position": "Ex-primeiro-ministro",
        "country": "Reino Unido",
        "risk_level": "Médio",
    },
    {
        "name": "Ahmed Khan",
        "position": "Prefeito",
        "country": "Paquistão",
        "risk_level": "Baixo",
    },
    {
        "name": "Elena Volkov",
        "position": "Senadora",
        "country": "Rússia",
        "risk_level": "Alto",
    },
    {
        "name": "Omar Hassan",
        "position": "Ministro do Interior",
        "country": "Sudão",
        "risk_level": "Alto",
    },
]
