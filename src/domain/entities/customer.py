"""
Entidades de domínio relacionadas ao Cliente.

Representam os objetos de negócio puros, sem acoplamento com
frameworks de API ou persistência.
"""
from datetime import date
from pydantic import BaseModel, Field


class CustomerProfile(BaseModel):
    """
    Perfil do cliente submetido para avaliação de risco.
    Contém os dados de identificação e localização necessários
    para as verificações de PLD/AML.
    """

    name: str = Field(..., description="Nome completo do cliente")
    date_of_birth: date = Field(..., alias="dateOfBirth", description="Data de nascimento")
    country: str = Field(..., description="Código ISO 3166-1 alpha-2 do país de residência")
    customer_since: date = Field(..., alias="customerSince", description="Data de início do relacionamento")

    model_config = {"populate_by_name": True}
