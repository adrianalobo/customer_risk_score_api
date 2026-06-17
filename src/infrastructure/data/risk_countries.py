"""
Dataset estático de países classificados por nível de risco para PLD/AML.

Em produção, esta lista deve ser mantida atualizada com base nas publicações
do GAFI (FATF), OFAC e demais organismos regulatórios internacionais.
"""
from typing import List

HIGH_RISK_COUNTRIES: List[dict] = [
    {"name": "Coreia do Norte", "iso_code": "KP", "risk_category": "Alto"},
    {"name": "Irã", "iso_code": "IR", "risk_category": "Alto"},
    {"name": "Síria", "iso_code": "SY", "risk_category": "Alto"},
    {"name": "Myanmar", "iso_code": "MM", "risk_category": "Alto"},
    {"name": "Iêmen", "iso_code": "YE", "risk_category": "Alto"},
]

MEDIUM_RISK_COUNTRIES: List[dict] = [
    {"name": "Venezuela", "iso_code": "VE", "risk_category": "Médio"},
    {"name": "Afeganistão", "iso_code": "AF", "risk_category": "Médio"},
    {"name": "Sudão", "iso_code": "SD", "risk_category": "Médio"},
    {"name": "Líbia", "iso_code": "LY", "risk_category": "Médio"},
    {"name": "Somália", "iso_code": "SO", "risk_category": "Médio"},
]
