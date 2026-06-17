"""
Testes de integração da API HTTP.

Verificam o comportamento dos endpoints do ponto de vista do cliente HTTP,
incluindo autenticação, serialização de resposta e tratamento de erros.
"""
import pytest
from fastapi.testclient import TestClient

from src.api.application import create_app
from src.core.config.settings import settings

app = create_app()
client = TestClient(app)

VALID_HEADERS = {settings.API_KEY_NAME: settings.API_KEY}


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

def test_health_check_returns_200():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


# ---------------------------------------------------------------------------
# Autenticação
# ---------------------------------------------------------------------------

def test_risk_score_without_api_key_returns_401():
    payload = {
        "customerId": "CUST-001",
        "customerProfile": {
            "name": "Test User",
            "dateOfBirth": "1990-01-01",
            "country": "BR",
            "customerSince": "2020-01-01",
        },
    }
    response = client.post(f"{settings.API_V1_STR}/customer-risk-score", json=payload)
    assert response.status_code == 401


def test_risk_score_with_invalid_api_key_returns_401():
    payload = {
        "customerId": "CUST-001",
        "customerProfile": {
            "name": "Test User",
            "dateOfBirth": "1990-01-01",
            "country": "BR",
            "customerSince": "2020-01-01",
        },
    }
    response = client.post(
        f"{settings.API_V1_STR}/customer-risk-score",
        json=payload,
        headers={settings.API_KEY_NAME: "invalid-key"},
    )
    assert response.status_code == 401


# ---------------------------------------------------------------------------
# Avaliação de risco — casos de sucesso
# ---------------------------------------------------------------------------

def test_clean_customer_returns_zero_score():
    payload = {
        "customerId": "CUST-CLEAN",
        "customerProfile": {
            "name": "Ordinary Citizen",
            "dateOfBirth": "1990-01-01",
            "country": "BR",
            "customerSince": "2020-01-01",
        },
    }
    response = client.post(
        f"{settings.API_V1_STR}/customer-risk-score",
        json=payload,
        headers=VALID_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["customerId"] == "CUST-CLEAN"
    assert data["riskScore"] == 0
    assert data["riskFactors"] == []
    assert data["enhancedDueDiligenceRequired"] is False


def test_sanctioned_customer_triggers_edd():
    payload = {
        "customerId": "CUST-SANCTION",
        "customerProfile": {
            "name": "Jon Smith",  # Fuzzy match para "John Smith"
            "dateOfBirth": "1980-05-15",
            "country": "US",
            "customerSince": "2010-01-01",
        },
    }
    response = client.post(
        f"{settings.API_V1_STR}/customer-risk-score",
        json=payload,
        headers=VALID_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["riskScore"] >= settings.WEIGHT_SANCTION
    assert data["enhancedDueDiligenceRequired"] is True
    assert any("Sanction" in f["factor"] for f in data["riskFactors"])


def test_pep_customer_has_pep_factor():
    """
    PEP sozinho (peso=40) não atinge o EDD_THRESHOLD (50).
    Verifica apenas a presença do fator PEP na resposta.
    """
    payload = {
        "customerId": "CUST-PEP",
        "customerProfile": {
            "name": "Maria Garcia",
            "dateOfBirth": "1975-03-20",
            "country": "BR",
            "customerSince": "2015-06-01",
        },
    }
    response = client.post(
        f"{settings.API_V1_STR}/customer-risk-score",
        json=payload,
        headers=VALID_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert any("PEP" in f["factor"] for f in data["riskFactors"])
    assert data["riskScore"] == settings.WEIGHT_PEP
    # PEP (40) < EDD_THRESHOLD (50) -> EDD não é acionada isoladamente
    assert data["enhancedDueDiligenceRequired"] is False


def test_high_risk_country_customer_has_country_factor():
    payload = {
        "customerId": "CUST-COUNTRY",
        "customerProfile": {
            "name": "Unknown Person",
            "dateOfBirth": "1985-07-10",
            "country": "IR",  # Irã
            "customerSince": "2018-01-01",
        },
    }
    response = client.post(
        f"{settings.API_V1_STR}/customer-risk-score",
        json=payload,
        headers=VALID_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert any("High Risk Country" in f["factor"] for f in data["riskFactors"])


def test_response_contains_required_fields():
    payload = {
        "customerId": "CUST-FIELDS",
        "customerProfile": {
            "name": "Test User",
            "dateOfBirth": "1990-01-01",
            "country": "BR",
            "customerSince": "2020-01-01",
        },
    }
    response = client.post(
        f"{settings.API_V1_STR}/customer-risk-score",
        json=payload,
        headers=VALID_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    required_fields = {"customerId", "riskScore", "riskFactors", "enhancedDueDiligenceRequired", "scoreTimestamp"}
    assert required_fields.issubset(data.keys())


def test_risk_score_is_bounded_between_0_and_100():
    payload = {
        "customerId": "CUST-BOUND",
        "customerProfile": {
            "name": "John Smith",
            "dateOfBirth": "1980-01-01",
            "country": "IR",
            "customerSince": "2010-01-01",
        },
    }
    response = client.post(
        f"{settings.API_V1_STR}/customer-risk-score",
        json=payload,
        headers=VALID_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert 0 <= data["riskScore"] <= 100
