"""
Orquestrador do processo de avaliação de risco do cliente.

O RiskOrchestrator coordena todos os serviços de avaliação granulares,
o enriquecimento de dados e produz o RiskAssessment final. Ele não contém
lógica de negócio própria — delega cada verificação ao serviço especializado.

Este é o ponto de entrada da camada de domínio para o caso de uso
'Calcular Risco do Cliente'.
"""
import logging

from src.domain.entities.customer import CustomerProfile
from src.domain.entities.risk_assessment import RiskAssessment
from src.domain.interfaces.enrichment import CustomerEnrichmentService
from src.domain.services.adverse_media_evaluation_service import AdverseMediaEvaluationService
from src.domain.services.country_risk_evaluation_service import CountryRiskEvaluationService
from src.domain.services.pep_evaluation_service import PEPEvaluationService
from src.domain.services.sanction_evaluation_service import SanctionEvaluationService

logger = logging.getLogger(__name__)


class RiskOrchestrator:
    """
    Orquestra o pipeline completo de avaliação de risco de um cliente.

    Etapas do pipeline:
      1. Enriquecimento do perfil com dados externos.
      2. Verificação contra lista de sanções internacionais.
      3. Verificação de status PEP.
      4. Avaliação do risco do país de residência.
      5. Avaliação de mídias adversas (dados de enriquecimento).
      6. Consolidação da pontuação final e determinação de EDD.
    """

    def __init__(
        self,
        enrichment_service: CustomerEnrichmentService,
        sanction_service: SanctionEvaluationService,
        pep_service: PEPEvaluationService,
        country_risk_service: CountryRiskEvaluationService,
        adverse_media_service: AdverseMediaEvaluationService,
        edd_threshold: int,
    ) -> None:
        self._enrichment_service = enrichment_service
        self._sanction_service = sanction_service
        self._pep_service = pep_service
        self._country_risk_service = country_risk_service
        self._adverse_media_service = adverse_media_service
        self._edd_threshold = edd_threshold

    def assess(self, customer_id: str, profile: CustomerProfile) -> RiskAssessment:
        """
        Executa o pipeline completo de avaliação de risco para um cliente.

        Args:
            customer_id: Identificador único do cliente.
            profile: Perfil do cliente com dados básicos de KYC.

        Returns:
            RiskAssessment com pontuação, fatores identificados e flag de EDD.
        """
        logger.info("Iniciando pipeline de avaliação de risco para customer_id='%s'", customer_id)

        # --- Etapa 1: Enriquecimento ---
        enriched = self._enrichment_service.enrich(customer_id, profile)
        logger.debug("Enriquecimento concluído: kyc_tier=%s, hits_midia_adversa=%d", enriched.kyc_tier, enriched.adverse_media_hits)

        # --- Etapa 2-5: Avaliações individuais ---
        evaluations = [
            self._sanction_service.evaluate(profile.name),
            self._pep_service.evaluate(profile.name),
            self._country_risk_service.evaluate(profile.country),
            self._adverse_media_service.evaluate(enriched),
        ]

        risk_factors = [factor for factor in evaluations if factor is not None]

        # --- Etapa 6: Consolidação ---
        total_score = min(sum(f.weight for f in risk_factors), 100)
        edd_required = total_score >= self._edd_threshold

        logger.info(
            "Avaliação de risco concluída para customer_id='%s': score=%d, edd_obrigatorio=%s, fatores=%d",
            customer_id,
            total_score,
            edd_required,
            len(risk_factors),
        )

        return RiskAssessment(
            customer_id=customer_id,
            risk_score=total_score,
            risk_factors=risk_factors,
            enhanced_due_diligence_required=edd_required,
        )
