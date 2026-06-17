# Prompts Chave e Iterações na Refatoração com IA

Este documento detalha os prompts estratégicos utilizados durante a refatoração da `Customer Risk Score API (PLD)`, as ferramentas empregadas, os resultados obtidos e as iterações que moldaram a solução final. O foco é demonstrar a colaboração com a IA em decisões arquiteturais e de design, adequando-se a um perfil técnico Pleno/Sênior.

---

## 1. Análise Arquitetural e Proposta de Refatoração

*   **Prompt**: "Analise o projeto Python/FastAPI anexo (ZIP) e proponha uma refatoração completa para aderir aos princípios de Arquitetura Hexagonal e Domain-Driven Design (DDD). Inclua a separação explícita entre as camadas de Domínio e Infraestrutura, a introdução de Data Transfer Objects (DTOs) para contratos de API, a granularização de serviços de domínio e repositórios, e a implementação de um novo módulo de enriquecimento de dados. O `main.py` deve ser o entrypoint na raiz do projeto. Avalie a estrutura atual e sugira melhorias de nomenclatura e organização para garantir escalabilidade e manutenibilidade."
*   **Ferramenta**: Manus / Github Copilot
*   **Objetivo**: Obter uma análise crítica do projeto legado e um plano de refatoração alinhado com padrões arquiteturais avançados, visando escalabilidade e clareza de responsabilidades.
*   **Resultado**: A IA forneceu uma análise detalhada do projeto original e um plano de refatoração estruturado em fases, que serviu como roadmap para toda a execução. Este plano abordou a criação de camadas de domínio, infraestrutura, DTOs, serviços granulares e a reorganização do entrypoint.
*   **Iterações**: A proposta inicial foi validada e adotada como base para as fases subsequentes, sem necessidade de grandes revisões no plano macro.

---

## 2. Estruturação de Módulos e Pacotes Python

*   **Prompt**: (Implícito, baseado no plano de arquitetura) "Gere a estrutura de diretórios e os arquivos de inicialização de pacotes (`__init__.py`) para as camadas de Domínio, Infraestrutura, API e Core, conforme o plano de Arquitetura Hexagonal previamente definido."
*   **Ferramenta**: Manus / Github Copilot (via `shell` tool)
*   **Objetivo**: Estabelecer a base modular do projeto, garantindo que o Python reconheça corretamente os pacotes e módulos, e que a estrutura reflita a separação de responsabilidades.
*   **Resultado**: A IA executou comandos `mkdir -p` e `touch __init__.py` para criar a hierarquia de pastas e arquivos de inicialização, preparando o ambiente para o desenvolvimento das camadas.
*   **Iterações**: Nenhuma iteração significativa, a execução foi direta e conforme o esperado para a criação da estrutura básica.

---

## 3. Modelagem de Entidades de Domínio com Pydantic

*   **Prompt**: "Desenvolva as entidades de domínio `CustomerProfile`, `RiskFactor`, `RiskAssessment` e `EnrichedCustomerProfile` utilizando Pydantic. Assegure tipagem rigorosa, validação de dados e a inclusão de metadados relevantes via `Field`. Para `RiskAssessment`, implemente a lógica de cálculo de score e a determinação de `enhanced_due_diligence_required` com base em um `EDD_THRESHOLD` configurável. Garanta que `EnrichedCustomerProfile` capture dados de enriquecimento como `kyc_tier` e `adverse_media_hits`."
*   **Ferramenta**: Manus / Github Copilot (via `file` tool)
*   **Objetivo**: Criar a representação central da lógica de negócio, garantindo que as entidades sejam robustas, auto-validáveis e reflitam o modelo de domínio de forma clara e desacoplada de detalhes de infraestrutura.
*   **Resultado**: As entidades foram implementadas com sucesso, utilizando recursos avançados do Pydantic como `Field` para descrições e `alias` para compatibilidade com padrões de nomenclatura externos (e.g., camelCase em APIs). A lógica de cálculo de risco e EDD foi encapsulada em `RiskAssessment`.
*   **Iterações**: Ajustes finos na nomenclatura de campos para aderir às convenções Python (`dateOfBirth` para `date_of_birth` com `alias`) e garantir a correta serialização/desserialização.

---

## 4. Definição de Contratos de API com DTOs

*   **Prompt**: "Crie os Data Transfer Objects (DTOs) `CustomerRiskScoreRequest` e `CustomerRiskScoreResponse` para a API. O DTO de requisição deve espelhar os dados de entrada do cliente, enquanto o DTO de resposta deve apresentar o `RiskAssessment` de forma formatada para o consumidor da API. Implemente um método de fábrica (`from_assessment`) no DTO de resposta para mapear a entidade de domínio `RiskAssessment` para o formato de saída da API, garantindo a separação de preocupações e o uso de `serialization_alias` para manter o padrão camelCase na resposta JSON."
*   **Ferramenta**: Manus / Github Copilot (via `file` tool)
*   **Objetivo**: Estabelecer contratos claros e desacoplados para a API, protegendo o domínio de detalhes de transporte e facilitando a evolução independente das camadas.
*   **Resultado**: Os DTOs foram desenvolvidos, com o método `from_assessment` centralizando a transformação do domínio para a representação da API, utilizando `serialization_alias` para manter a consistência do formato JSON.
*   **Iterações**: Nenhuma iteração significativa, a implementação foi direta e eficaz.

---

## 5. Modelagem de Portas (Interfaces) para Adapters

*   **Prompt**: "Defina as interfaces (portas) para os repositórios de domínio (`SanctionListRepository`, `PEPListRepository`, `CountryRiskRepository`) e para o serviço de enriquecimento (`CustomerEnrichmentService`). Utilize classes abstratas (`ABC`) para formalizar os contratos que a camada de domínio espera de suas dependências externas. Essas interfaces devem especificar os métodos essenciais para acesso a dados e serviços externos, sem expor detalhes de implementação."
*   **Ferramenta**: Manus / Github Copilot (via `file` tool)
*   **Objetivo**: Implementar o conceito de portas da Arquitetura Hexagonal, garantindo que o domínio seja agnóstico às tecnologias de infraestrutura e que as dependências sejam invertidas.
*   **Resultado**: As interfaces foram criadas como classes abstratas, com métodos `abstractmethod` que definem os contratos esperados. Isso permite que diferentes implementações (e.g., in-memory, banco de dados, APIs externas) sejam plugadas sem alterar a lógica de domínio.
*   **Iterações**: Nenhuma iteração significativa.

---

## 6. Desenvolvimento de Serviços de Domínio Granulares e Orquestração

*   **Prompt**: "Refatore o `RiskService` monolítico em serviços de domínio granulares: `SanctionEvaluationService`, `PEPEvaluationService`, `CountryRiskEvaluationService`, `AdverseMediaEvaluationService`. Cada serviço deve ter uma única responsabilidade. Em seguida, crie um `RiskOrchestrator` que coordene a execução desses serviços, aplicando o pipeline de avaliação de risco de forma sequencial. O orquestrador deve receber suas dependências (os serviços de avaliação e o serviço de enriquecimento) via injeção de dependência, garantindo flexibilidade e testabilidade."
*   **Ferramenta**: Manus / Github Copilot (via `file` tool)
*   **Objetivo**: Aumentar a coesão e reduzir o acoplamento da lógica de negócio, facilitando a manutenção, o teste e a evolução individual de cada regra de risco.
*   **Resultado**: Os serviços granulares foram implementados, cada um encapsulando uma regra de negócio específica. O `RiskOrchestrator` foi criado para orquestrar o fluxo, recebendo suas dependências via construtor, o que é fundamental para a Arquitetura Hexagonal e testabilidade.
*   **Iterações**: Ajustes nos parâmetros de inicialização dos serviços para que recebessem os pesos de risco das configurações, garantindo que a lógica de negócio fosse configurável.

---

## 7. Implementação de Adapters de Infraestrutura

*   **Prompt**: "Desenvolva as implementações concretas (adapters) para as interfaces de repositório e enriquecimento definidas no domínio. Para os repositórios, crie versões `InMemory` (`InMemorySanctionRepository`, `InMemoryPEPRepository`, `InMemoryCountryRiskRepository`) que utilizem dados estáticos para simulação e testes. Para o serviço de enriquecimento, implemente um `StubCustomerEnrichmentService` que simule a resposta de um provedor externo, gerando dados como `kyc_tier` e `adverse_media_hits` com base em regras simples (e.g., país do cliente). Garanta que os repositórios utilizem técnicas de busca eficiente (e.g., `thefuzz` para correspondência aproximada de nomes)."
*   **Ferramenta**: Manus / Github Copilot (via `file` tool)
*   **Objetivo**: Fornecer as implementações tecnológicas que o domínio precisa, mantendo-as isoladas e substituíveis, conforme o princípio de adapters da Arquitetura Hexagonal.
*   **Resultado**: A camada de infraestrutura foi implementada com repositórios in-memory que utilizam `thefuzz` para correspondência fuzzy e um serviço de enriquecimento stub que simula dados externos. Isso permitiu o desenvolvimento e teste do domínio sem depender de sistemas externos reais.
*   **Iterações**: Nenhuma iteração significativa, a implementação seguiu o plano de forma eficaz.

---

## 8. Configuração, Injeção de Dependências e Entrypoint da API

*   **Prompt**: "Atualize o sistema de configuração utilizando Pydantic Settings para gerenciar variáveis de ambiente e configurações do aplicativo. Crie um módulo de Injeção de Dependências (DI) (`container.py`) para gerenciar o ciclo de vida e a resolução das dependências (serviços, repositórios, etc.), utilizando `@lru_cache` para otimização. Refatore o endpoint `/customer-risk-score` para utilizar os serviços de domínio e DTOs, e implemente autenticação via API Key. Mova o `main.py` para a raiz do projeto e configure-o para iniciar a aplicação FastAPI, encapsulando a criação do app em uma factory (`create_app`) em `src/api/application.py`."
*   **Ferramenta**: Manus / Github Copilot (via `file` tool)
*   **Objetivo**: Modernizar a configuração, centralizar a gestão de dependências e organizar o ponto de entrada da aplicação, facilitando a testabilidade e a escalabilidade.
*   **Resultado**: As configurações foram atualizadas com Pydantic Settings. Um container de DI foi implementado, garantindo que as dependências fossem resolvidas de forma eficiente. O endpoint da API foi refatorado para interagir com o domínio via DTOs e serviços, e a autenticação por API Key foi adicionada. O `main.py` foi movido para a raiz, e a factory `create_app` foi criada para inicializar o FastAPI.
*   **Iterações**: Nenhuma iteração significativa.

---

## 9. Estratégias de Teste e Depuração

*   **Prompt**: "Desenvolva uma suíte de testes abrangente, incluindo testes unitários para os serviços de domínio (`test_domain_services.py`) e testes de integração para a API (`test_api.py`). Utilize `pytest` e `httpx.TestClient` para simular requisições HTTP. Durante a execução dos testes, identifique e corrija quaisquer falhas ou `DeprecationWarnings`. Em particular, revise a lógica de teste para o fator PEP e o `EDD_THRESHOLD`, garantindo que os testes reflitam corretamente as regras de negócio configuradas (PEP com peso 40 não deve acionar EDD se o threshold for 50). Corrija também o `DeprecationWarning` de `datetime.utcnow()` para `datetime.now(timezone.utc)`."
*   **Ferramenta**: Manus / Github Copilot (via `file` e `shell` tools)
*   **Objetivo**: Garantir a correção funcional do sistema, validar a lógica de negócio e identificar e resolver problemas de código, como `DeprecationWarnings` e inconsistências em regras de negócio.
*   **Resultado**: Testes unitários e de integração foram criados e executados. A IA identificou uma inconsistência na lógica de teste do PEP vs. EDD, onde o teste original não considerava o `EDD_THRESHOLD`. Os testes foram corrigidos para alinhar com a regra de negócio real. O `DeprecationWarning` de `utcnow()` foi resolvido com a adoção de `datetime.now(timezone.utc)`.
*   **Iterações**: Duas iterações para refinar a lógica dos testes de PEP e uma para corrigir o `DeprecationWarning`, demonstrando a capacidade da IA de depurar e ajustar o código com base em feedback de testes.

---

## 10. Geração de Artefatos de Implantação e Documentação Operacional

*   **Prompt**: "Gere os arquivos `requirements.txt`, `Dockerfile`, `docker-compose.yml` e `.env.example` atualizados para o projeto refatorado. O `Dockerfile` deve otimizar o cache de camadas e o `docker-compose.yml` deve incluir um `healthcheck` e variáveis de ambiente para a API Key e o provedor de enriquecimento. Crie um `README.md` completo que documente a nova arquitetura, o pipeline de avaliação de risco, instruções detalhadas de execução local e via Docker, autenticação e exemplos de requisição, além de uma seção sobre escalabilidade e substituição de adapters."
*   **Ferramenta**: Manus / Github Copilot (via `file` tool)
*   **Objetivo**: Fornecer todos os artefatos necessários para a implantação, execução e manutenção do projeto, além de uma documentação técnica robusta para desenvolvedores e equipes de operação.
*   **Resultado**: Todos os arquivos de configuração e documentação foram gerados e atualizados, incluindo um `README.md` abrangente que serve como guia completo para o projeto. Os arquivos Docker foram otimizados e o `.env.example` foi criado para facilitar a configuração do ambiente.
*   **Iterações**: Nenhuma iteração significativa, a geração foi precisa e completa.
