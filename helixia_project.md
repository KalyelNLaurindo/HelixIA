# Documentação do Projeto HelixIA

## Resumo
HelixIA é uma infraestrutura de "Self-Evolving AI" (IA Auto-Evolutiva) projetada para automatizar o ciclo de vida completo de modelos de inteligência artificial. O sistema opera em um loop fechado, onde agentes autônomos identificam lacunas de conhecimento, coletam dados, treinam novos modelos e avaliam seu desempenho sem intervenção humana contínua.

## Abstract
HelixIA is a Self-Evolving AI infrastructure designed to automate the complete lifecycle of artificial intelligence models. The system operates in a closed loop, where autonomous agents identify knowledge gaps, collect data, train new models, and evaluate their performance without continuous human intervention.

---

## 1. Introdução

### 1.1. Contexto e Problema
O desenvolvimento tradicional de IA (MLOps) sofre de gargalos significativos devido à dependência humana em etapas críticas: curadoria de dados, ajuste de hiperparâmetros e avaliação qualitativa. Isso limita a velocidade de iteração e a capacidade dos modelos de se adaptarem a novos domínios de forma autônoma.

### 1.2. Objetivos e Escopo
O objetivo do HelixIA é criar um sistema autônomo capaz de:
1.  **Auto-diagnóstico:** Identificar fraquezas no modelo atual.
2.  **Auto-melhoria:** Buscar dados e re-treinar para corrigir essas fraquezas.
3.  **Evolução Contínua:** Executar ciclos de melhoria perpétuos.

O escopo abrange desde a coleta de dados na web até o deploy do modelo, passando por limpeza, treinamento distribuído e avaliação rigorosa.

### 1.3. Público-Alvo
*   Pesquisadores de IA e Cientistas de Dados.
*   Engenheiros de MLOps.
*   Organizações que buscam automação extrema em pipelines de IA.

---

## 2. Requisitos

### 2.1. Requisitos Funcionais (RF)
*   **RF01 - Coleta de Dados (Hunter):** O sistema deve ser capaz de rastrear a web e APIs para coletar dados textuais baseados em palavras-chave dinâmicas.
*   **RF02 - Processamento de Dados (Alchemist):** O sistema deve limpar, normalizar, deduplicar e anonimizar os dados coletados automaticamente.
*   **RF03 - Treinamento de Modelo (Trainer):** O sistema deve orquestrar o treinamento distribuído de LLMs usando técnicas como LoRA ou Full Fine-Tuning.
*   **RF04 - Avaliação (Critic):** O sistema deve submeter os modelos a benchmarks padronizados (MMLU, GSM8k) e verificações de segurança.
*   **RF05 - Orquestração (Loopmaster):** O sistema deve gerenciar o fluxo de trabalho entre os agentes e tomar decisões de aprovação/rejeição de modelos.

### 2.2. Requisitos Não Funcionais (RNF)
*   **RNF01 - Escalabilidade:** O sistema deve suportar treinamento em múltiplos nós (Multi-GPU/Multi-Node).
*   **RNF02 - Modularidade:** Cada agente deve ser um container independente, permitindo substituição ou atualização sem parar o sistema.
*   **RNF03 - Observabilidade:** O sistema deve fornecer métricas em tempo real e logs estruturados de todas as operações.
*   **RNF04 - Resiliência:** O sistema deve ser capaz de retomar o treinamento a partir de checkpoints em caso de falha de hardware.

---

## 3. Arquitetura e Modelagem

### 3.1. Arquitetura e Tecnologias

| Categoria | Tecnologia | Justificativa |
| :--- | :--- | :--- |
| **Linguagem** | Python 3.10+ | Padrão da indústria para IA/ML. |
| **Framework DL** | PyTorch / DeepSpeed | Flexibilidade e eficiência em treinamento distribuído. |
| **Orquestração** | Docker / Kubernetes | Gerenciamento de containers e escalabilidade. |
| **Mensageria** | RabbitMQ / Redis | Comunicação assíncrona e desacoplada entre agentes. |
| **Banco de Dados** | PostgreSQL / MongoDB | Armazenamento de metadados e logs de execução. |
| **Crawler** | Scrapy / Playwright | Capacidade de lidar com JS e extração robusta. |

### 3.2. Arquitetura de Front-end

O front-end do HelixIA funciona como **central de controle** e **visualização da pipeline**. Não é sobre estética — é sobre **precisão cirúrgica**, como um cockpit de nave.

#### Stack Tecnológico
*   **React + Next.js** - SSR para dashboards, API Routes para integração
*   **TailwindCSS** - Estilização rápida e padronizada
*   **Recharts / ECharts** - Visualização de métricas de treinamento
*   **Zustand / Redux Toolkit** - Gerenciamento de estado global
*   **WebSockets** - Monitoramento em tempo real

#### Páginas Essenciais

##### 1. Dashboard (Visão Geral)
A "sala de guerra" do sistema.

**Elementos:**
*   Status da pipeline (rodando / parada / erro)
*   Último modelo gerado
*   Ciclos concluídos
*   Gráfico de performance evolutiva
*   Últimos eventos do Loopmaster
*   "Big Red Button" para pausar pipeline

##### 2. Pipeline Viewer
Visão do fluxo:
```
Hunter → Alchemist → Smith → Trainer → Critic → Loopmaster
```

**Cada bloco exibe:**
*   Logs resumidos
*   Status atual
*   Dados processados
*   Próxima ação prevista

##### 3. Dataset Center
Gerenciamento visual dos datasets:
*   Quantidade de dados brutos
*   Quantidade processada
*   Qualidade média (score)
*   Pré-visualização de exemplos
*   Ferramentas de limpeza manual (opcional)
*   Comparação entre datasets

##### 4. Model Center
Gerenciamento dos modelos:
*   Lista de modelos treinados
*   Tamanho, arquitetura, versão
*   Pontuação em benchmarks
*   Download (se permitido)
*   Logs de treinamento
*   Peso total em MB/GB

##### 5. Training Monitor
Monitor em tempo real:
*   Loss por batch
*   Perplexity
*   Tempo restante
*   GPU usage (via integração)
*   Checkpoints criados

##### 6. Log Explorer
Com filtros poderosos:
*   Agente (Hunter, Alchemist, Smith…)
*   Severidade (info/warn/error)
*   Data
*   Ciclo

#### Filosofia UX
**"Só mostra o que importa."**

Nada de dashboard entulhado. Cada tela serve para uma coisa. Tudo é modular porque a pipeline cresce.

---

### 3.3. Arquitetura da Camada de Dados

A pipeline funciona sobre três camadas de dados distintas:

#### 📁 1. Raw Data Layer (Dados Brutos)
**Diretório:** `data/raw/`

**Características:**
*   Dados crus, sem tratamento
*   Podem ser enormes
*   Formatos: JSONL, texto, HTML, PDF convertido, áudio para texto

**Exemplos:**
*   `raw_web_2025_11_23.jsonl`
*   `raw_stackoverflow.jsonl`

#### 🧪 2. Processed Data Layer (Dados Preparados)
**Diretório:** `data/processed/`

**Processos aplicados:**
*   Limpeza
*   Remoção de duplicatas
*   Normalização
*   Tokenização opcional
*   Rotulagem automática

**Formatos:**
*   **JSONL** (preferido para legibilidade)
*   **Parquet** (para volumes grandes)

**Exemplos:**
*   `clean_dataset_v1.jsonl`
*   `python_coding_labeled.parquet`

#### 📦 3. Model Data Layer (Modelos, Checkpoints, Pesos)
**Diretório:** `data/output/`

**Armazena:**
*   Modelos finalizados
*   Checkpoints intermediários
*   Métricas
*   Relatórios

**Estrutura:**
```
data/output/
 ├── models/
 │    ├── model_v1/
 │    │     ├── config.json
 │    │     ├── tokenizer.json
 │    │     └── pytorch_model.bin
 │    └── model_v2/
 ├── checkpoints/
 └── reports/
```

#### Arquitetura de Banco de Dados

Para persistência séria e profissional:

*   **MongoDB** → Logs, histórico, ciclos, estados da pipeline (schema flexível para logs irregulares)
*   **PostgreSQL** → Metadados, versões, usuários (integridade e schema rígido)
*   **MinIO / S3** → Datasets, modelos e checkpoints (arquivos pesados)

**Justificativa:** Velocidade, coerência e custo-efetividade.

#### Integração Backend → Frontend

**Endpoints REST (FastAPI):**
```
GET  /status
GET  /pipeline/stage/{agent}
GET  /models
GET  /datasets
GET  /metrics/{model}
POST /pipeline/start
POST /pipeline/stop
```

**Modos de Comunicação:**
*   **REST** para estado e dados
*   **WebSocket** para métricas ao vivo
*   **Streaming** de logs

---

### 3.4. Fluxograma (Data Flow)

```mermaid
graph TD
    subgraph "Fase 1: Aquisição & Processamento"
        A[Loopmaster] -->|Trigger| B(Data Hunter)
        B -->|Raw Data| C{Data Lake}
        C --> D(Data Alchemist)
        D -->|Clean Data| E{Feature Store}
    end

    subgraph "Fase 2: Engenharia de Modelo"
        E --> F(Model Smith)
        F -->|Config| G(Trainer Engine)
        G -->|Model Checkpoint| H{Model Registry}
    end

    subgraph "Fase 3: Avaliação & Decisão"
        H --> I(Critic AI)
        I -->|Report| J[Loopmaster]
        J -->|Decision| A
    end
```

### 3.3. Diagramas de Modelagem

#### Diagrama de Casos de Uso
```mermaid
useCaseDiagram
    actor Admin
    actor System as "HelixIA System"

    Admin --> (Iniciar Ciclo)
    Admin --> (Visualizar Métricas)
    Admin --> (Parar Ciclo)

    System --> (Coletar Dados)
    System --> (Processar Dados)
    System --> (Treinar Modelo)
    System --> (Avaliar Modelo)
```

#### Diagrama de Classes (Agentes)
```mermaid
classDiagram
    class Agent {
        +run(input: dict) dict
        +health_check() bool
    }
    class Hunter {
        +crawl(keywords: list)
    }
    class Alchemist {
        +clean(data: str)
        +deduplicate()
    }
    class Trainer {
        +train(config: dict)
    }
    class Critic {
        +evaluate(model_path: str)
    }
    
    Agent <|-- Hunter
    Agent <|-- Alchemist
    Agent <|-- Trainer
    Agent <|-- Critic
```

#### Diagrama de Sequência (Ciclo de Treinamento)
```mermaid
sequenceDiagram
    participant LM as Loopmaster
    participant H as Hunter
    participant T as Trainer
    participant C as Critic

    LM->>H: Iniciar Coleta (Keywords)
    H-->>LM: Dados Coletados (Path)
    LM->>T: Iniciar Treinamento (Data Path)
    T-->>LM: Modelo Treinado (Checkpoint)
    LM->>C: Solicitar Avaliação (Checkpoint)
    C-->>LM: Relatório de Métricas
    LM->>LM: Decidir (Aprovar/Rejeitar)
```

#### Diagrama de Estados (Loopmaster)
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Hunting: Start Cycle
    Hunting --> Processing: Data Collected
    Processing --> Training: Data Ready
    Training --> Evaluating: Model Trained
    Evaluating --> Deciding: Report Ready
    Deciding --> Idle: Cycle Complete
```

---

## 4. Design de Interface e Experiência (UI/UX)

### Guia de Estilo (Style Guide)
*   **Paleta de Cores:**
    *   Background: `#0a0a0a` (Deep Black)
    *   Primary: `#00ff9d` (Neon Green - Success/Active)
    *   Secondary: `#bd00ff` (Neon Purple - AI/Magic)
    *   Error: `#ff0055` (Neon Red - Alert)
*   **Tipografia:**
    *   Headings: 'Inter', sans-serif (Bold, Uppercase)
    *   Body: 'Roboto Mono', monospace (Code-like feel)
*   **Iconografia:** Ícones minimalistas, outline, estilo "Cyberpunk".

### Protótipos
*   **CLI (Command Line Interface):** Interface rica com barras de progresso (Rich/Tqdm), logs coloridos e tabelas ASCII para status.
*   **Web Dashboard:**
    *   **Home:** Visão geral do ciclo atual, status dos agentes (Online/Offline).
    *   **Metrics:** Gráficos de Loss em tempo real (integração W&B).
    *   **Logs:** Stream de logs filtrável por agente.

---

## 5. Plano de Testes e Qualidade

*   **Testes Unitários:** Cobertura mínima de 80% para lógica core dos agentes (PyTest).
*   **Testes de Integração:** Simulação de um ciclo completo com dados sintéticos (Mocked Data).
*   **Testes de Sistema:** Execução ponta-a-ponta em ambiente de staging.
*   **Qualidade de Código:** Linting (Ruff/Black), Tipagem Estática (MyPy).

---

## 6. Gestão e Planejamento do Projeto

### Metodologia
Adotaremos uma metodologia **Híbrida**:
*   **Scrum** para o desenvolvimento das funcionalidades dos agentes (Sprints de 2 semanas).
*   **Kanban** para a gestão de infraestrutura e operações (Fluxo contínuo).

### Ferramentas
*   **Gestão:** GitHub Projects (Kanban Board).
*   **Documentação:** Markdown (Repositório) + Notion (Wiki interna).
*   **Comunicação:** Discord / Slack.

### 6.1. Matriz de Priorização (Impacto vs. Complexidade)

| | Baixa Complexidade | Alta Complexidade |
| :--- | :--- | :--- |
| **Alto Impacto** | **1. Fazer Agora (Quick Wins)**<br>- Crawler Básico<br>- Pipeline de Limpeza Simples<br>- Fine-tuning TinyLlama | **2. Planejar (Grandes Projetos)**<br>- Treinamento Multi-Node<br>- RLHF Loop<br>- Dashboard Web Completo |
| **Baixo Impacto** | **3. Considerar Depois**<br>- Suporte a JAX<br>- Temas de UI customizáveis | **4. Evitar**<br>- Criar framework de DL próprio<br>- Suporte a hardware legado |

### 6.2. Roadmap de Entregas
*   **Q3 2025 (MVP):**
    *   Estrutura base funcional.
    *   Agentes Hunter e Trainer operacionais.
    *   Ciclo fechado simples (Local).
*   **Q4 2025 (Alpha):**
    *   Lançamento do Dashboard Web.
    *   Integração com Critic AI e benchmarks reais.
    *   Relatórios automatizados.
*   **Q1 2026 (Beta):**
    *   Integração com sistemas externos (API X).
    *   Suporte total a cluster Kubernetes.
    *   Versão 1.0 estável.

---

## 7. Estrutura do Projeto

```text
helixia/
├── agents/             # Agentes Autônomos
├── utils/              # Utilitários Compartilhados
├── api/                # API REST (FastAPI)
├── configs/            # Configurações (YAML)
├── data/               # Dados (Raw/Processed)
├── docs/               # Documentação Adicional
├── tests/              # Testes Automatizados
├── docker-compose.yml  # Orquestração Local
└── README.md           # Entrypoint
```

---

## 8. Plano de Implantação (Deploy)

### Processo de Deploy (Detalhado)
1.  **Build:** O CI (GitHub Actions) constrói as imagens Docker para cada agente e para a API.
2.  **Test:** Execução da suíte de testes unitários e de integração.
3.  **Push:** Imagens aprovadas são enviadas para o Container Registry (Docker Hub / ECR).
4.  **Deploy (Staging):** Atualização automática do ambiente de staging via Helm Chart.
5.  **Validation:** Smoke tests automáticos para verificar saúde dos serviços.
6.  **Deploy (Production):** Aprovação manual para promoção à produção.
