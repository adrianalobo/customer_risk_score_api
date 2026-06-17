"""
Container de injeção de dependências da aplicação.

Centraliza a construção e o wiring de todos os serviços e repositórios,
garantindo que cada componente receba suas dependências de forma explícita
e testável (Dependency Injection pattern).

Ao isolar a composição aqui, os endpoints permanecem agnósticos quanto
às implementações concretas, facilitando a troca de providers (ex: de
in-memory para banco de dados) sem alterar a lógica de negócio.
"""
from functools import lru_cache

from src.core.config.settings import settings
from src.domain.services.adverse_media_evaluation_service import AdverseMediaEvaluationService
from src.domain.services.country_risk_evaluation_service import CountryRiskEvaluationService
from src.domain.services.pep_evaluation_service import PEPEvaluationService
from src.domain.services.risk_orchestrator import RiskOrchestrator
from src.domain.services.sanction_evaluation_service import SanctionEvaluationService
from src.infrastructure.enrichment.stub_enrichment_service import StubCustomerEnrichmentService
from src.infrastructure.repositories.in_memory_country_risk_repository import InMemoryCountryRiskRepository
from src.infrastructure.repositories.in_memory_pep_repository import InMemoryPEPRepository
from src.infrastructure.repositories.in_memory_sanction_repository import InMemorySanctionRepository


@lru_cache(maxsize=1)
def _build_risk_orchestrator() -> RiskOrchestrator:
    """
    Constrói e retorna uma instância singleton do RiskOrchestrator.

    O uso de lru_cache garante que os repositórios e serviços sejam
    instanciados apenas uma vez por processo, evitando overhead desnecessário.
    """
    sanction_repo = InMemorySanctionRepository(fuzzy_threshold=settings.FUZZY_THRESHOLD)
    pep_repo = InMemoryPEPRepository(fuzzy_threshold=settings.FUZZY_THRESHOLD)
    country_repo = InMemoryCountryRiskRepository()

    enrichment_service = StubCustomerEnrichmentService()

    sanction_service = SanctionEvaluationService(
        repository=sanction_repo,
        sanction_weight=settings.WEIGHT_SANCTION,
    )
    pep_service = PEPEvaluationService(
        repository=pep_repo,
        pep_weight=settings.WEIGHT_PEP,
    )
    country_risk_service = CountryRiskEvaluationService(
        repository=country_repo,
        high_risk_weight=settings.WEIGHT_HIGH_RISK_COUNTRY,
        medium_risk_weight=settings.WEIGHT_MEDIUM_RISK_COUNTRY,
    )
    adverse_media_service = AdverseMediaEvaluationService()

    return RiskOrchestrator(
        enrichment_service=enrichment_service,
        sanction_service=sanction_service,
        pep_service=pep_service,
        country_risk_service=country_risk_service,
        adverse_media_service=adverse_media_service,
        edd_threshold=settings.EDD_THRESHOLD,
    )


def get_risk_orchestrator() -> RiskOrchestrator:
    """
    Dependency provider para o FastAPI Depends().
    Retorna o RiskOrchestrator singleton configurado.
    """
    return _build_risk_orchestrator()
