"""
Implementação stub do serviço de enriquecimento de dados do cliente.

Esta implementação simula o comportamento de um provedor externo de enriquecimento
(ex: bureau de KYC, provedor de mídias adversas) para uso em desenvolvimento e testes.

Em produção, esta classe deve ser substituída por uma implementação que integre
com provedores reais como LexisNexis, Refinitiv World-Check, ou similares.

Lógica de simulação:
  - Clientes de países de alto risco recebem mais hits de mídia adversa.
  - Clientes com nomes curtos (possível dado incompleto) recebem KYC tier BASIC.
  - Demais clientes recebem dados neutros.
"""
import logging

from src.domain.entities.customer import CustomerProfile
from src.domain.entities.enriched_customer import EnrichedCustomerProfile
from src.domain.interfaces.enrichment import CustomerEnrichmentService

logger = logging.getLogger(__name__)

# Países que, por simulação, geram mais hits de mídia adversa
_HIGH_ADVERSE_MEDIA_COUNTRIES = {"IR", "KP", "SY", "MM", "YE", "SD"}

# Países que, por simulação, geram hits moderados de mídia adversa
_MEDIUM_ADVERSE_MEDIA_COUNTRIES = {"VE", "AF", "LY", "SO"}


class StubCustomerEnrichmentService(CustomerEnrichmentService):
    """
    Serviço de enriquecimento stub para desenvolvimento e testes.

    Simula respostas de um provedor externo com base em heurísticas simples,
    permitindo testar o pipeline de avaliação de risco sem dependências externas.
    """

    def enrich(self, customer_id: str, profile: CustomerProfile) -> EnrichedCustomerProfile:
        """
        Simula o enriquecimento do perfil do cliente.

        Args:
            customer_id: Identificador único do cliente.
            profile: Perfil original do cliente.

        Returns:
            EnrichedCustomerProfile com dados simulados preenchidos.
        """
        logger.debug("Enriquecendo customer_id='%s' via provedor stub", customer_id)

        adverse_hits = self._simulate_adverse_media(profile)
        kyc_tier = self._simulate_kyc_tier(profile)
        income_range = self._simulate_income_range(profile)
        transaction_volume = self._simulate_transaction_volume(profile)

        enriched = EnrichedCustomerProfile(
            profile=profile,
            monthly_transaction_volume=transaction_volume,
            declared_income_range=income_range,
            kyc_tier=kyc_tier,
            adverse_media_hits=adverse_hits,
            enrichment_source="stub_provider",
        )

        logger.info(
            "Resultado do enriquecimento stub para customer_id='%s': kyc_tier=%s, hits_adversos=%d",
            customer_id,
            kyc_tier,
            adverse_hits,
        )

        return enriched

    # ------------------------------------------------------------------
    # Métodos privados de simulação
    # ------------------------------------------------------------------

    def _simulate_adverse_media(self, profile: CustomerProfile) -> int:
        """Simula hits de mídia adversa com base no país de residência."""
        if profile.country in _HIGH_ADVERSE_MEDIA_COUNTRIES:
            return 3
        if profile.country in _MEDIUM_ADVERSE_MEDIA_COUNTRIES:
            return 1
        return 0

    def _simulate_kyc_tier(self, profile: CustomerProfile) -> str:
        """Simula o nível de KYC com base na completude do nome."""
        name_parts = profile.name.strip().split()
        if len(name_parts) < 2:
            return "BASIC"
        if profile.country in _HIGH_ADVERSE_MEDIA_COUNTRIES:
            return "ENHANCED"
        return "FULL"

    def _simulate_income_range(self, profile: CustomerProfile) -> str:
        """Simula a faixa de renda declarada."""
        if profile.country in _HIGH_ADVERSE_MEDIA_COUNTRIES:
            return "USD 0-20k/year"
        return "USD 50k-100k/year"

    def _simulate_transaction_volume(self, profile: CustomerProfile) -> float:
        """Simula o volume médio mensal de transações em USD."""
        if profile.country in _HIGH_ADVERSE_MEDIA_COUNTRIES:
            return 500.0
        return 5000.0
