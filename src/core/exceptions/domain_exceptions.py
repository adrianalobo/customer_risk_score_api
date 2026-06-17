"""
Hierarquia de exceções de domínio da aplicação.

Exceções de domínio representam violações de regras de negócio e são
tratadas de forma diferenciada na camada de API (retornam HTTP 4xx),
ao contrário de exceções de infraestrutura (HTTP 5xx).
"""


class DomainException(Exception):
    """
    Classe base para todas as exceções de domínio.
    Deve ser capturada na camada de API para retornar respostas HTTP adequadas.
    """


class RiskAssessmentError(DomainException):
    """
    Erro durante o processo de avaliação de risco do cliente.
    Indica que os dados fornecidos são insuficientes ou inválidos
    para que o cálculo seja realizado.
    """


class EnrichmentError(DomainException):
    """
    Erro durante o processo de enriquecimento de dados do cliente.
    Indica falha na comunicação com o provedor de enriquecimento.
    """


class CustomerNotFoundError(DomainException):
    """
    Erro quando o cliente solicitado não é encontrado no sistema.
    """


class UnauthorizedAccessError(DomainException):
    """
    Erro de autenticação ou autorização na API.
    """
