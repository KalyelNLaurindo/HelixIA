# 🧬 HelixIA
### The Self-Evolving AI Ecosystem

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Alpha-orange?style=for-the-badge)

> **"Intelligence building Intelligence."**

HelixIA is an autonomous, closed-loop AI pipeline designed to create, train, evaluate, and iterate on AI models without human intervention. It perceives its own knowledge gaps, hunts for data, trains new versions of itself, and evolves.

---

## 🧠 The Hive Mind (Agents)

HelixIA is composed of specialized autonomous agents working in harmony:

### 🕵️ **Data Hunter**
*The Scout.*
Crawls the web, APIs, and repositories to find high-quality data. It doesn't just scrape; it *hunts* for knowledge based on specific deficits identified by the system.

### ⚗️ **Data Alchemist**
*The Purifier.*
Transmutes raw, noisy data into golden training datasets. Handles deduplication, PII scrubbing, and tokenization to ensure only the highest quality fuel reaches the engine.

### 🔨 **Model Smith**
*The Architect.*
Designs the neural architecture. Whether fine-tuning a Llama-3 base or building from scratch, the Smith selects the best tools for the job based on performance metrics.

### 🚂 **Trainer Engine**
*The Powerhouse.*
Orchestrates distributed training sessions using DeepSpeed and PyTorch. Manages GPUs, checkpoints, and optimization states to forge the new model.

### ⚖️ **Critic AI**
*The Judge.*
Ruthlessly evaluates the new model against rigorous benchmarks (MMLU, GSM8k) and safety standards. Only the worthy survive.

### ♾️ **Loopmaster**
*The Conductor.*
The central brain that orchestrates the entire lifecycle. It decides when to hunt, when to train, and when to deploy. It maintains the "State of the System."

---

## 🏗️ Architecture

```mermaid
graph LR
    Loopmaster[♾️ Loopmaster] -->|Trigger| Hunter[🕵️ Hunter]
    Hunter -->|Raw Data| Alchemist[⚗️ Alchemist]
    Alchemist -->|Clean Data| Smith[🔨 Smith]
    Smith -->|Config| Trainer[🚂 Trainer]
    Trainer -->|Model| Critic[⚖️ Critic]
    Critic -->|Report| Loopmaster
```

---

## 🚀 Getting Started

### Prerequisites
*   Python 3.10+
*   Docker & Docker Compose
*   NVIDIA GPU (for training)

### Installation

1.  **Clone the repository**
    ```bash
    git clone https://github.com/yourusername/helixia.git
    cd helixia
    ```

2.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Start the Infrastructure**
    ```bash
    docker-compose up -d
    ```

4.  **Ignite the Spark**
    ```bash
    python api/main.py
    ```

---

## 🔮 Front-end Architecture

The HelixIA front-end operates as a **mission control center** for the entire AI pipeline. It's not about aesthetics—it's about **precision** and **real-time visibility**.

### Tech Stack
*   **React + Next.js** - SSR for dashboards, API Routes for backend integration
*   **TailwindCSS** - Fast, standardized styling
*   **Recharts / ECharts** - Training metrics visualization
*   **Zustand / Redux Toolkit** - Global state management
*   **WebSockets** - Real-time monitoring

### Core Pages

#### 1. **Dashboard** (Command Center)
The "war room" for system oversight.
*   Pipeline status (running / paused / error)
*   Latest model generated
*   Completed evolution cycles
*   Performance evolution chart
*   Recent Loopmaster events
*   Emergency stop button

#### 2. **Pipeline Viewer**
Visual flow representation:
```
Hunter → Alchemist → Smith → Trainer → Critic → Loopmaster
```
Each stage displays:
*   Condensed logs
*   Current status
*   Data processed
*   Next predicted action

#### 3. **Dataset Center**
Visual dataset management:
*   Raw data volume
*   Processed data count
*   Average quality score
*   Sample preview
*   Manual cleaning tools (optional)
*   Dataset comparison

#### 4. **Model Center**
Model lifecycle management:
*   List of trained models
*   Size, architecture, version
*   Benchmark scores
*   Download links (if permitted)
*   Training logs
*   Total weight (MB/GB)

#### 5. **Training Monitor**
Real-time training oversight:
*   Loss per batch
*   Perplexity
*   ETA
*   GPU usage (via integration)
*   Checkpoint creation log

#### 6. **Log Explorer**
Advanced filtering:
*   By agent (Hunter, Alchemist, Smith…)
*   By severity (info/warn/error)
*   By date
*   By cycle

### UX Philosophy
**"Show only what matters."**

No cluttered dashboards. Each screen serves one purpose. Everything is modular because the pipeline grows.

---

## 🗄️ Data Layer Architecture

The lifeblood of the system operates across three distinct layers:

### 📁 1. Raw Data Layer
**Directory:** `data/raw/`

**Characteristics:**
*   Unprocessed, raw data
*   Can be massive in size
*   Formats: JSONL, text, HTML, converted PDF, audio-to-text

**Examples:**
*   `raw_web_2025_11_23.jsonl`
*   `raw_stackoverflow.jsonl`

### 🧪 2. Processed Data Layer
**Directory:** `data/processed/`

**Processing pipeline:**
*   Cleaning
*   Deduplication
*   Normalization
*   Optional tokenization
*   Automated labeling

**Formats:**
*   **JSONL** (preferred for readability)
*   **Parquet** (for large volumes)

**Examples:**
*   `clean_dataset_v1.jsonl`
*   `python_coding_labeled.parquet`

### 📦 3. Model Data Layer
**Directory:** `data/output/`

**Storage:**
*   Finalized models
*   Intermediate checkpoints
*   Metrics
*   Reports

**Structure:**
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

### Database Architecture

For serious persistence:

*   **MongoDB** → Logs, history, cycles, pipeline states (flexible schema for irregular logs)
*   **PostgreSQL** → Metadata, versions, users (integrity and strict schema)
*   **MinIO / S3** → Datasets, models, checkpoints (heavy file storage)

**Rationale:** Speed, coherence, and cost efficiency.

### Backend → Frontend Integration

**REST API Endpoints:**
```
GET  /status
GET  /pipeline/stage/{agent}
GET  /models
GET  /datasets
GET  /metrics/{model}
POST /pipeline/start
POST /pipeline/stop
```

**Communication:**
*   REST for state and data
*   WebSocket for live metrics
*   Log streaming

---

## 🗺️ Roadmap

- [x] **Genesis**: Project structure & Architecture definition.
- [ ] **Alpha**: Mocked agent logic & flow testing.
- [ ] **Beta**: Integration with real APIs (OpenAI, HuggingFace).
- [ ] **V1.0**: First successful autonomous self-improvement cycle.

---

## 🤝 Contributing

We welcome fellow architects of the future! Please check out `CONTRIBUTING.md` for guidelines on how to help HelixIA evolve.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
