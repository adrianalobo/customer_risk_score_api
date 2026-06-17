# Customer Risk Score API (PLD)

## Visão Geral

Este projeto implementa um sistema backend responsável por calcular a pontuação de risco de clientes para fins de Prevenção à Lavagem de Dinheiro (PLD).

A avaliação de risco considera:

* Correspondência em listas de sanções
* Status de Pessoa Politicamente Exposta (PEP)
* Classificação de risco do país
* Dados enriquecidos por fontes externas simuladas

A solução foi construída utilizando FastAPI e segue princípios inspirados em Clean Architecture e Ports & Adapters, priorizando separação de responsabilidades, testabilidade e facilidade de evolução.

---

# Tecnologias Utilizadas

* Python 3.11+
* FastAPI
* Pydantic
* Uvicorn
* Pytest
* Docker
* Ruff
* Coverage

---

# Arquitetura

O projeto é organizado em camadas independentes, permitindo que a lógica de negócio permaneça desacoplada de frameworks e detalhes de infraestrutura.

```text
customer_risk_api/
├── main.py
├── src/
│   ├── api/
│   │   ├── application.py
│   │   ├── dependencies/
│   │   │   ├── auth.py
│   │   │   └── container.py
│   │   └── v1/
│   │       ├── router.py
│   │       └── endpoints/
│   │           └── customer_risk.py
│   │
│   ├── core/
│   │   ├── config/
│   │   │   └── settings.py
│   │   └── exceptions/
│   │       └── domain_exceptions.py
│   │
│   ├── domain/
│   │   ├── entities/
│   │   ├── dtos/
│   │   ├── interfaces/
│   │   └── services/
│   │
│   └── infrastructure/
│       ├── data/
│       ├── repositories/
│       └── enrichment/
│
└── tests/
```

## Responsabilidades das Camadas

### API

Responsável por:

* Receber requisições HTTP
* Validar payloads
* Resolver dependências
* Retornar respostas HTTP

Não contém regras de negócio.

### Domain

Contém a lógica principal da aplicação:

* Entidades
* DTOs
* Interfaces (Ports)
* Serviços de domínio
* RiskOrchestrator

Essa camada não depende do FastAPI nem de implementações concretas.

### Infrastructure

Implementa os contratos definidos no domínio:

* Repositórios
* Serviços de enriquecimento
* Dados simulados

Pode ser substituída por integrações reais sem alterar a lógica de negócio.

### Core

Contém:

* Configurações
* Pesos de risco
* Exceções customizadas
* Componentes compartilhados

---

# Pipeline de Avaliação de Risco

O fluxo principal é coordenado pelo RiskOrchestrator.

```text
Request
   │
   ▼
RiskOrchestrator
   │
   ├── Customer Enrichment Service
   ├── Sanction Evaluation Service
   ├── PEP Evaluation Service
   ├── Country Risk Evaluation Service
   ▼
Risk Assessment
   ▼
Response
```

## Regras de Pontuação

| Fator                               | Peso |
| ----------------------------------- | ---- |
| Correspondência em Lista de Sanções | 60   |
| Pessoa Politicamente Exposta (PEP)  | 40   |
| País de Alto Risco                  | 30   |
| País de Médio Risco                 | 10   |

A pontuação final é limitada a 100.

Enhanced Due Diligence (EDD) é acionada quando:

```text
risk_score >= 50
```

---

# Decisões de Arquitetura

## 1. Risk Orchestrator

Foi adotado um componente central de orquestração responsável por coordenar todas as etapas do processo de avaliação de risco.

Benefícios:

* Fluxo único de negócio
* Fácil inclusão de novos fatores de risco
* Baixo acoplamento entre componentes

## 2. Dependency Injection

A API utiliza Depends() do FastAPI para resolução de dependências.

Benefícios:

* Facilidade de testes
* Menor acoplamento
* Substituição simples de implementações

## 3. Ports & Adapters

A camada de domínio depende apenas de interfaces.

Exemplos:

* SanctionRepository
* PEPRepository
* CountryRiskRepository
* CustomerEnrichmentService

As implementações concretas ficam na camada infrastructure.

## 4. Configuração Centralizada

Pesos e parâmetros de negócio ficam centralizados em configuração.

Benefícios:

* Evita valores hardcoded
* Facilita manutenção
* Permite futura integração com serviços de configuração

## 5. Tratamento de Erros

Foram criadas exceções específicas:

* ProviderException
* RiskCalculationException

A API converte essas exceções em respostas HTTP apropriadas.

---

# Pré-requisitos

* Python 3.11+
* pip
* Docker (opcional)

---

# Instalação

Clone o repositório:

```bash
git clone <repository-url>
cd customer_risk_api
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

---

# Executando Localmente

Execute a aplicação:

```bash
uvicorn main:app --reload
```

ou

```bash
python main.py
```

A API ficará disponível em:

```text
http://localhost:8000
```

---

# Documentação da API

Após iniciar a aplicação:

Swagger UI:

```text
http://localhost:8000/docs
```

ReDoc:

```text
http://localhost:8000/redoc
```

---

# Autenticação

Todos os endpoints protegidos exigem o cabeçalho:

```http
X-API-Key: secret-key-2026
```

---

# Endpoint

## POST /api/v1/customer-risk-score

Calcula a pontuação de risco de um cliente.

### Request

```json
{
  "customerId": "CUST-001",
  "customerProfile": {
    "name": "John Smith",
    "dateOfBirth": "1980-05-15",
    "country": "IR",
    "customerSince": "2010-01-01"
  }
}
```

### Response

```json
{
  "customerId": "CUST-001",
  "riskScore": 90,
  "riskFactors": [
    {
      "factor": "SANCTIONS_MATCH",
      "value": "John Smith",
      "weight": 60
    },
    {
      "factor": "HIGH_RISK_COUNTRY",
      "value": "IR",
      "weight": 30
    }
  ],
  "enhancedDueDiligenceRequired": true,
  "scoreTimestamp": "2026-06-17T15:30:00Z"
}
```

---

# Exemplo de Requisição

```bash
curl -X POST http://localhost:8000/api/v1/customer-risk-score \
  -H "Content-Type: application/json" \
  -H "X-API-Key: secret-key-2026" \
  -d '{
    "customerId": "CUST-001",
    "customerProfile": {
      "name": "John Smith",
      "dateOfBirth": "1980-05-15",
      "country": "IR",
      "customerSince": "2010-01-01"
    }
  }'
```

---

# Docker

Construir e executar:

```bash
docker-compose up --build
```

---

# Executando os Testes

Executar todos os testes:

```bash
pytest tests/ -v
```

Executar com cobertura:

```bash
pytest --cov=src --cov-report=term-missing
```

---

# Respostas às Perguntas do Case

## Testes Unitários

A lógica de pontuação foi isolada em serviços de domínio, permitindo validação sem dependência de HTTP, banco de dados ou APIs externas.

Os serviços são testados individualmente utilizando mocks das interfaces de repositório e enriquecimento.

## Simulação de Dados de Enriquecimento

As dependências externas são abstraídas por interfaces.

Nos testes utilizamos implementações fake ou mocks para retornar cenários específicos de sanções, PEP e países de risco.

## Testes de Integração

Os testes de integração utilizam o TestClient do FastAPI para validar:

* Recebimento da requisição
* Validação dos dados
* Execução da lógica de negócio
* Estrutura da resposta
* Códigos HTTP

## Validação do Fluxo Completo

Os testes validam o ciclo completo:

```text
Request
→ API
→ Domain
→ Infrastructure
→ Response
```

Garantindo que a resposta esteja correta para cada cenário.

## Desempenho e Escalabilidade

Para cenários de produção seriam utilizados:

* Locust
* k6

Monitorando:

* Latência
* Throughput
* Uso de CPU
* Uso de Memória

Possíveis evoluções:

* Redis para cache
* Processamento assíncrono
* Banco de dados dedicado para enriquecimentos

## Atualização de Pesos

Os pesos são centralizados em configuração.

Novos fatores podem ser adicionados criando novos serviços de avaliação e registrando-os no RiskOrchestrator.

## Tratamento de Erros e Logs

O sistema utiliza logging estruturado e exceções específicas para registrar falhas sem expor informações sensíveis ao consumidor da API.

---

# Escalabilidade

A arquitetura permite substituir facilmente os componentes simulados por integrações reais:

| Atual                         | Produção                  |
| ----------------------------- | ------------------------- |
| InMemorySanctionRepository    | API OFAC / Banco de Dados |
| InMemoryPEPRepository         | World-Check               |
| InMemoryCountryRiskRepository | FATF                      |
| StubCustomerEnrichmentService | LexisNexis / Refinitiv    |

Nenhuma alteração é necessária na camada de domínio.

---

# Observação Sobre o Requisito

Foi identificada uma inconsistência no enunciado:

* A tabela de pesos define PEP = 40
* O exemplo de cálculo utiliza PEP = 10

A implementação considera a tabela de requisitos como fonte oficial de verdade e utiliza peso 40 para PEP.

---

# Jornada com IA

O uso de Inteligência Artificial durante o desenvolvimento está documentado na pasta:

```text
ai-journey/
├── README.md
├── prompts.md
└── learnings.md
```

Essa documentação descreve:

* Ferramentas utilizadas
* Principais prompts
* Iterações realizadas
* Lições aprendidas durante o desenvolvimento
