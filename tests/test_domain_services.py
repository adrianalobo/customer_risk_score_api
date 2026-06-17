"""
Testes unitários dos serviços de domínio granulares.

Cada serviço é testado de forma isolada, com repositórios mockados,
garantindo que a lógica de negócio seja verificada independentemente
da infraestrutura.
"""
import pytest
from datetime import date
from unittest.mock import MagicMock

from src.domain.entities.customer import CustomerProfile
from src.domain.entities.enriched_customer import EnrichedCustomerProfile
from src.domain.services.sanction_evaluation_service import SanctionEvaluationService
from src.domain.services.pep_evaluation_service import PEPEvaluationService
from src.domain.services.country_risk_evaluation_service import CountryRiskEvaluationService
from src.domain.services.adverse_media_evaluation_service import AdverseMediaEvaluationService
from src.domain.services.risk_orchestrator import RiskOrchestrator
from src.infrastructure.repositories.in_memory_sanction_repository import InMemorySanctionRepository
from src.infrastructure.repositories.in_memory_pep_repository import InMemoryPEPRepository
from src.infrastructure.repositories.in_memory_country_risk_repository import InMemoryCountryRiskRepository
from src.infrastructure.enrichment.stub_enrichment_service import StubCustomerEnrichmentService
from src.core.config.settings import settings


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def low_risk_profile() -> CustomerProfile:
    return CustomerProfile(
        name="Ordinary Citizen",
        dateOfBirth=date(1990, 1, 1),
        country="BR",
        customerSince=date(2020, 1, 1),
    )


@pytest.fixture
def sanctioned_profile() -> CustomerProfile:
    return CustomerProfile(
        name="Jon Smith",  # Fuzzy match para "John Smith"
        dateOfBirth=date(1980, 5, 15),
        country="US",
        customerSince=date(2010, 1, 1),
    )


@pytest.fixture
def pep_profile() -> CustomerProfile:
    return CustomerProfile(
        name="Maria Garcia",
        dateOfBirth=date(1975, 3, 20),
        country="BR",
        customerSince=date(2015, 6, 1),
    )


@pytest.fixture
def high_risk_country_profile() -> CustomerProfile:
    return CustomerProfile(
        name="Test User",
        dateOfBirth=date(1985, 7, 10),
        country="IR",  # Irã — alto risco
        customerSince=date(2018, 1, 1),
    )


@pytest.fixture
def risk_orchestrator() -> RiskOrchestrator:
    return RiskOrchestrator(
        enrichment_service=StubCustomerEnrichmentService(),
        sanction_service=SanctionEvaluationService(
            repository=InMemorySanctionRepository(fuzzy_threshold=settings.FUZZY_THRESHOLD),
            sanction_weight=settings.WEIGHT_SANCTION,
        ),
        pep_service=PEPEvaluationService(
            repository=InMemoryPEPRepository(fuzzy_threshold=settings.FUZZY_THRESHOLD),
            pep_weight=settings.WEIGHT_PEP,
        ),
        country_risk_service=CountryRiskEvaluationService(
            repository=InMemoryCountryRiskRepository(),
            high_risk_weight=settings.WEIGHT_HIGH_RISK_COUNTRY,
            medium_risk_weight=settings.WEIGHT_MEDIUM_RISK_COUNTRY,
        ),
        adverse_media_service=AdverseMediaEvaluationService(),
        edd_threshold=settings.EDD_THRESHOLD,
    )


# ---------------------------------------------------------------------------
# SanctionEvaluationService
# ---------------------------------------------------------------------------

class TestSanctionEvaluationService:
    def test_returns_none_for_clean_customer(self, low_risk_profile):
        service = SanctionEvaluationService(
            repository=InMemorySanctionRepository(),
            sanction_weight=settings.WEIGHT_SANCTION,
        )
        result = service.evaluate(low_risk_profile.name)
        assert result is None

    def test_returns_risk_factor_for_fuzzy_match(self, sanctioned_profile):
        service = SanctionEvaluationService(
            repository=InMemorySanctionRepository(fuzzy_threshold=85),
            sanction_weight=settings.WEIGHT_SANCTION,
        )
        result = service.evaluate(sanctioned_profile.name)
        assert result is not None
        assert result.factor == "Sanction List Match"
        assert result.weight == settings.WEIGHT_SANCTION


# ---------------------------------------------------------------------------
# PEPEvaluationService
# ---------------------------------------------------------------------------

class TestPEPEvaluationService:
    def test_returns_none_for_non_pep(self, low_risk_profile):
        service = PEPEvaluationService(
            repository=InMemoryPEPRepository(),
            pep_weight=settings.WEIGHT_PEP,
        )
        result = service.evaluate(low_risk_profile.name)
        assert result is None

    def test_returns_risk_factor_for_pep(self, pep_profile):
        service = PEPEvaluationService(
            repository=InMemoryPEPRepository(fuzzy_threshold=85),
            pep_weight=settings.WEIGHT_PEP,
        )
        result = service.evaluate(pep_profile.name)
        assert result is not None
        assert result.factor == "PEP Status"
        assert result.weight == settings.WEIGHT_PEP


# ---------------------------------------------------------------------------
# CountryRiskEvaluationService
# ---------------------------------------------------------------------------

class TestCountryRiskEvaluationService:
    def test_returns_none_for_low_risk_country(self):
        service = CountryRiskEvaluationService(
            repository=InMemoryCountryRiskRepository(),
            high_risk_weight=settings.WEIGHT_HIGH_RISK_COUNTRY,
            medium_risk_weight=settings.WEIGHT_MEDIUM_RISK_COUNTRY,
        )
        result = service.evaluate("BR")
        assert result is None

    def test_returns_high_risk_factor_for_iran(self):
        service = CountryRiskEvaluationService(
            repository=InMemoryCountryRiskRepository(),
            high_risk_weight=settings.WEIGHT_HIGH_RISK_COUNTRY,
            medium_risk_weight=settings.WEIGHT_MEDIUM_RISK_COUNTRY,
        )
        result = service.evaluate("IR")
        assert result is not None
        assert result.factor == "High Risk Country"
        assert result.weight == settings.WEIGHT_HIGH_RISK_COUNTRY

    def test_returns_medium_risk_factor_for_venezuela(self):
        service = CountryRiskEvaluationService(
            repository=InMemoryCountryRiskRepository(),
            high_risk_weight=settings.WEIGHT_HIGH_RISK_COUNTRY,
            medium_risk_weight=settings.WEIGHT_MEDIUM_RISK_COUNTRY,
        )
        result = service.evaluate("VE")
        assert result is not None
        assert result.factor == "Medium Risk Country"
        assert result.weight == settings.WEIGHT_MEDIUM_RISK_COUNTRY


# ---------------------------------------------------------------------------
# AdverseMediaEvaluationService
# ---------------------------------------------------------------------------

class TestAdverseMediaEvaluationService:
    def test_returns_none_when_no_hits(self, low_risk_profile):
        enriched = EnrichedCustomerProfile(
            profile=low_risk_profile,
            adverse_media_hits=0,
            enrichment_source="stub",
        )
        service = AdverseMediaEvaluationService()
        assert service.evaluate(enriched) is None

    def test_returns_risk_factor_when_hits_found(self, high_risk_country_profile):
        enriched = EnrichedCustomerProfile(
            profile=high_risk_country_profile,
            adverse_media_hits=3,
            enrichment_source="stub_provider",
        )
        service = AdverseMediaEvaluationService()
        result = service.evaluate(enriched)
        assert result is not None
        assert result.factor == "Adverse Media"
        assert result.weight == 30  # 3 hits * 10, capped at 30


# ---------------------------------------------------------------------------
# RiskOrchestrator (integração dos serviços)
# ---------------------------------------------------------------------------

class TestRiskOrchestrator:
    def test_clean_customer_scores_zero(self, risk_orchestrator, low_risk_profile):
        assessment = risk_orchestrator.assess("CUST-001", low_risk_profile)
        assert assessment.risk_score == 0
        assert len(assessment.risk_factors) == 0
        assert assessment.enhanced_due_diligence_required is False

    def test_sanctioned_customer_triggers_edd(self, risk_orchestrator, sanctioned_profile):
        assessment = risk_orchestrator.assess("CUST-002", sanctioned_profile)
        assert assessment.risk_score >= settings.WEIGHT_SANCTION
        assert assessment.enhanced_due_diligence_required is True
        assert any("Sanction" in f.factor for f in assessment.risk_factors)

    def test_pep_customer_has_pep_factor(self, risk_orchestrator, pep_profile):
        """
        PEP sozinho (peso=40) não atinge o EDD_THRESHOLD (50).
        O fator PEP deve estar presente, mas EDD não é acionada.
        EDD requer combinação de fatores (ex: PEP + país de risco).
        """
        assessment = risk_orchestrator.assess("CUST-003", pep_profile)
        assert any("PEP" in f.factor for f in assessment.risk_factors)
        assert assessment.risk_score == settings.WEIGHT_PEP
        assert assessment.enhanced_due_diligence_required is False

    def test_high_risk_country_adds_factor(self, risk_orchestrator, high_risk_country_profile):
        assessment = risk_orchestrator.assess("CUST-004", high_risk_country_profile)
        assert any("High Risk Country" in f.factor for f in assessment.risk_factors)

    def test_score_is_capped_at_100(self, risk_orchestrator):
        """Garante que a pontuação nunca ultrapasse 100, mesmo com múltiplos fatores."""
        # John Smith (sanção) + Maria Garcia (PEP) — nome combinado para testar cap
        profile = CustomerProfile(
            name="John Smith",
            dateOfBirth=date(1980, 1, 1),
            country="IR",  # Alto risco
            customerSince=date(2010, 1, 1),
        )
        assessment = risk_orchestrator.assess("CUST-005", profile)
        assert assessment.risk_score <= 100

    def test_assessment_has_correct_customer_id(self, risk_orchestrator, low_risk_profile):
        assessment = risk_orchestrator.assess("CUST-XYZ", low_risk_profile)
        assert assessment.customer_id == "CUST-XYZ"
