"""
Interface (porta) do serviço de enriquecimento de dados do cliente.

Define o contrato que a camada de domínio espera do serviço responsável
por enriquecer o perfil do cliente com dados externos antes da avaliação.
"""
from abc import ABC, abstractmethod

from src.domain.entities.customer import CustomerProfile
from src.domain.entities.enriched_customer import EnrichedCustomerProfile


class CustomerEnrichmentService(ABC):
    """
    Porta de saída para o serviço de enriquecimento de dados do cliente.

    Implementações concretas podem consultar provedores externos (KYC,
    mídias adversas, bureaus de crédito) ou simular dados para ambientes
    de desenvolvimento e teste.
    """

    @abstractmethod
    def enrich(self, customer_id: str, profile: CustomerProfile) -> EnrichedCustomerProfile:
        """
        Enriquece o perfil do cliente com dados adicionais.

        Args:
            customer_id: Identificador único do cliente.
            profile: Perfil original do cliente.

        Returns:
            EnrichedCustomerProfile com dados complementares preenchidos.
        """
        ...
