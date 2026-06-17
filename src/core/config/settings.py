"""
Configurações centralizadas da aplicação via Pydantic Settings.

Todas as configurações podem ser sobrescritas por variáveis de ambiente
ou por um arquivo .env na raiz do projeto. Valores padrão são adequados
para desenvolvimento local.

Grupos de configuração:
  - API: metadados e roteamento.
  - Security: autenticação por API Key.
  - Risk Weights: pesos dos fatores de risco no cálculo da pontuação.
  - Thresholds: limiares para decisões de negócio (EDD, fuzzy matching).
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ------------------------------------------------------------------
    # API
    # ------------------------------------------------------------------
    PROJECT_NAME: str = "Customer Risk Scoring API"
    VERSION: str = "2.0.0"
    API_V1_STR: str = "/api/v1"

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------
    API_KEY: str = "secret-key-2026"
    API_KEY_NAME: str = "X-API-Key"

    # ------------------------------------------------------------------
    # Risk Weights (0-100)
    # ------------------------------------------------------------------
    WEIGHT_SANCTION: int = 60
    WEIGHT_PEP: int = 40
    WEIGHT_HIGH_RISK_COUNTRY: int = 30
    WEIGHT_MEDIUM_RISK_COUNTRY: int = 10

    # ------------------------------------------------------------------
    # Thresholds
    # ------------------------------------------------------------------
    EDD_THRESHOLD: int = 50
    FUZZY_THRESHOLD: int = 85

    # ------------------------------------------------------------------
    # Enrichment
    # ------------------------------------------------------------------
    ENRICHMENT_PROVIDER: str = "stub"  # "stub" | "external" — extensível para produção

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
