# 🧬 HelixIA
### The Self-Evolving AI Ecosystem

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![Next.js](https://img.shields.io/badge/Next.js-14-black?style=for-the-badge&logo=next.js)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Alpha-orange?style=for-the-badge)

> **"Intelligence building Intelligence."**

HelixIA is an autonomous, closed-loop AI pipeline designed to create, train, evaluate, and iterate on AI models without human intervention. It perceives its own knowledge gaps, hunts for data, trains new versions of itself, and evolves continuously.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [The Hive Mind (Agents)](#-the-hive-mind-agents)
- [Architecture](#-architecture)
- [Getting Started](#-getting-started)
- [Data Layer](#-data-layer-architecture)
- [Front-end (Mission Control)](#-front-end-mission-control)
- [API Documentation](#-api-documentation)
- [Deployment](#-deployment)
- [Development](#-development)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

HelixIA is a complete infrastructure for autonomous AI evolution. Unlike traditional MLOps pipelines that require constant human intervention, HelixIA operates in a closed loop where:

1. **Self-Diagnosis**: The system identifies weaknesses in the current model
2. **Self-Improvement**: It automatically hunts for data and retrains to fix those weaknesses
3. **Continuous Evolution**: It executes perpetual improvement cycles

### Key Features

- 🤖 **6 Autonomous Agents** working in harmony
- 🔄 **Closed-Loop Pipeline** for continuous improvement
- 📊 **Real-time Monitoring** via WebSocket
- 🎨 **Modern Web Interface** with Material Design 3
- 💾 **Multi-Backend Storage** (MongoDB, PostgreSQL, MinIO/S3)
- 🐳 **Dockerized** for easy deployment
- 📈 **Scalable** architecture for multi-GPU/multi-node training

---

## 🧠 The Hive Mind (Agents)

HelixIA is composed of specialized autonomous agents working in harmony:

### 🕵️ **Data Hunter**
*The Scout.*

Crawls the web, APIs, and repositories to find high-quality data. It doesn't just scrape; it *hunts* for knowledge based on specific deficits identified by the system.

**Capabilities:**
- Web scraping with Playwright/Trafilatura
- API integration
- Quality filtering heuristics
- Source tracking and metadata collection

### ⚗️ **Data Alchemist**
*The Purifier.*

Transmutes raw, noisy data into golden training datasets. Handles deduplication, PII scrubbing, and tokenization to ensure only the highest quality fuel reaches the engine.

**Capabilities:**
- HTML stripping and Unicode normalization
- MinHash-based deduplication
- PII scrubbing with Presidio
- Quality scoring and filtering

### 🔨 **Model Smith**
*The Architect.*

Designs the neural architecture. Whether fine-tuning a Llama-3 base or building from scratch, the Smith selects the best tools for the job based on performance metrics.

**Capabilities:**
- Architecture registry for supported models
- Config generation with Jinja2 templates
- Hyperparameter optimization
- Model versioning

### 🚂 **Trainer Engine**
*The Powerhouse.*

Orchestrates distributed training sessions using DeepSpeed and PyTorch. Manages GPUs, checkpoints, and optimization states to forge the new model.

**Capabilities:**
- Distributed training with DeepSpeed
- Checkpoint management
- Multi-GPU/Multi-node support
- Training metrics collection

### ⚖️ **Critic AI**
*The Judge.*

Ruthlessly evaluates the new model against rigorous benchmarks (MMLU, GSM8k) and safety standards. Only the worthy survive.

**Capabilities:**
- Benchmark execution (lm-evaluation-harness)
- Safety checks (toxicity, bias)
- Performance metrics
- Approval/rejection decisions

### ♾️ **Loopmaster**
*The Conductor.*

The central brain that orchestrates the entire lifecycle. It decides when to hunt, when to train, and when to deploy. It maintains the "State of the System."

**Capabilities:**
- State machine for cycle tracking
- Decision logic for next steps
- Agent orchestration
- Pipeline control (start, pause, stop, reset)

---

## 🏗️ Architecture

### System Flow

```mermaid
graph LR
    Loopmaster[♾️ Loopmaster] -->|Trigger| Hunter[🕵️ Hunter]
    Hunter -->|Raw Data| Alchemist[⚗️ Alchemist]
    Alchemist -->|Clean Data| Smith[🔨 Smith]
    Smith -->|Config| Trainer[🚂 Trainer]
    Trainer -->|Model| Critic[⚖️ Critic]
    Critic -->|Report| Loopmaster
```

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Language** | Python 3.10+ | Core development |
| **DL Framework** | PyTorch / DeepSpeed | Model training |
| **Orchestration** | Docker / Kubernetes | Container management |
| **Message Broker** | Redis | Agent communication |
| **Databases** | MongoDB, PostgreSQL | Data persistence |
| **Object Storage** | MinIO / S3 | Heavy file storage |
| **API Framework** | FastAPI | REST API & WebSocket |
| **Front-end** | Next.js 14 + React | Mission Control UI |
| **Web Scraping** | Playwright / Trafilatura | Data collection |

### Project Structure

```
HelixIA/
├── agents/              # Autonomous agents
│   ├── hunter.py       # Data collection
│   ├── alchemist.py    # Data processing
│   ├── smith.py        # Model configuration
│   ├── trainer.py      # Training orchestration
│   ├── critic.py       # Model evaluation
│   └── loopmaster.py   # Pipeline orchestration
├── api/                 # FastAPI application
│   ├── main.py         # API endpoints & WebSocket
│   └── routes/          # API routes
├── data_layer/          # Data storage layer
│   ├── mongodb_client.py
│   ├── postgres_client.py
│   ├── minio_client.py
│   └── data_manager.py
├── utils/               # Shared utilities
│   ├── config.py        # Configuration management
│   ├── logger.py        # Structured logging
│   └── metrics.py       # Metrics collection
├── mission-control/     # Front-end application
│   ├── app/             # Next.js pages
│   ├── components/      # React components
│   ├── lib/             # Utilities
│   └── store/           # State management
├── data/                # Data storage
│   ├── raw/             # Raw collected data
│   ├── processed/       # Processed datasets
│   └── output/          # Models & checkpoints
├── configs/             # Configuration files
├── tests/               # Test suite
├── scripts/             # Utility scripts
├── docker-compose.yml   # Docker orchestration
└── requirements.txt     # Python dependencies
```

---

## 🚀 Getting Started

> **💡 Quick Start**: See [Configuration Guide](./CONFIGURATION.md) for detailed setup instructions.

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** (for front-end)
- **Docker & Docker Compose**
- **NVIDIA GPU** (for training, optional for development)
- **8GB+ RAM** (16GB+ recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/helixia.git
   cd helixia
   ```

2. **Set up Python environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set up front-end**
   ```bash
   cd mission-control
   npm install
   cd ..
   ```

4. **Configure environment variables**
   
   ```bash
   # Backend
   cp env.example .env
   
   # Front-end
   cd mission-control
   cp env.example .env.local
   cd ..
   ```
   
   **📖 See [Configuration Guide](./CONFIGURATION.md) for detailed configuration options.**

5. **Start infrastructure services**
   ```bash
   docker-compose up -d redis postgres mongodb minio
   ```

6. **Initialize data layer and admin user**
   ```bash
   python scripts/init_data_layer.py
   ```
   
   This will:
   - Create MongoDB indexes
   - Create PostgreSQL tables
   - Create MinIO bucket
   - Create default admin user (username: `admin`, password: `admin`)

7. **Start the API server**
   ```bash
   python api/main.py
   # Or with uvicorn:
   uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
   ```

8. **Start the front-end** (in a new terminal)
   ```bash
   cd mission-control
   npm run dev
   ```

9. **Access the application**
   - **API**: http://localhost:8000
   - **API Docs**: http://localhost:8000/docs
   - **Front-end**: http://localhost:3000
   - **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)
   
   **Default Credentials:**
   - Username: `admin`
   - Password: `admin`
   
   ⚠️ **Important**: Change the default password in production!

---

## 🗄️ Data Layer Architecture

**📖 For complete Data Layer documentation, see [Data Layer README](./data_layer/README.md)**

The system uses a multi-backend storage architecture optimized for different data types:

### Storage Backends

- **MongoDB** → Logs, history, pipeline states (flexible schema)
- **PostgreSQL** → Metadata, versions, users (ACID compliance)
- **MinIO/S3** → Heavy files (datasets, models, checkpoints)

### Quick Reference

**Data Directory Structure:**
```
data/
├── raw/              # Raw collected data
├── processed/        # Processed datasets
└── output/
    ├── models/       # Trained models
    ├── checkpoints/  # Training checkpoints
    └── reports/      # Evaluation reports
```

**Data Conventions:**
- Raw: `raw_{source}_{date}.jsonl`
- Processed: `clean_{name}_{version}.jsonl`
- Models: `{name}_{version}/`

---

## 🎨 Front-end (Mission Control)

The Mission Control interface provides real-time monitoring and control of the entire pipeline.

### Features

- 📊 **Real-time Dashboard** with pipeline status
- 🔄 **WebSocket Integration** for live updates
- 🔐 **Authentication** with role-based access
- 🔔 **Notification System** for pipeline events
- 📈 **Training Monitor** with live metrics
- 📁 **Dataset & Model Management**
- 📝 **Advanced Log Explorer**
- 📤 **Data Export** (JSON, CSV, PNG)

### Tech Stack

- **Next.js 14** (App Router)
- **Material UI (MUI)** with Material Design 3
- **TypeScript** for type safety
- **Recharts** for data visualization
- **Zustand** for state management
- **WebSocket** for real-time communication

### Getting Started

See `mission-control/README.md` for detailed front-end documentation.

---

## 📡 API Documentation

### REST Endpoints

**📖 Complete API documentation available at http://localhost:8000/docs**

**Main Endpoints:**
- **Authentication**: `/auth/login`, `/auth/register`, `/auth/me`
- **System**: `/status`, `/health`
- **Pipeline**: `/pipeline/*` (requires auth, some admin-only)
- **Data**: `/models`, `/datasets`, `/logs`
- **Agents**: `/agents/{name}/status`

### WebSocket

- `WS /ws/metrics` - Real-time metrics and notifications

**See [API Documentation](http://localhost:8000/docs) for complete reference.**

---

## 🐳 Deployment

### Docker Compose

All services are configured in `docker-compose.yml`:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

**Services:**
- API: Port 8000 | PostgreSQL: Port 5432 | MongoDB: Port 27017
- MinIO: Port 9000 (API), 9001 (Console) | Redis: Port 6379

### Production Deployment

**📖 See [Configuration Guide](./CONFIGURATION.md#production-setup) for production checklist and setup.**

Key considerations:
- Secure environment variables and secrets
- HTTPS with reverse proxy (nginx/traefik)
- Automated database backups
- Monitoring (Prometheus + Grafana)
- Kubernetes for scale

---

## 🛠️ Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=agents --cov=api --cov=data_layer

# Run specific test
pytest tests/test_hunter.py
```

### Code Quality

```bash
# Format code
black .

# Lint code
ruff check .

# Type checking
mypy .
```

### Adding a New Agent

1. Create agent file in `agents/`
2. Implement the agent interface
3. Add unit tests in `tests/`
4. Register in `loopmaster.py`
5. Update documentation

---

## 🗺️ Roadmap

### ✅ Completed (Alpha)
- [x] Project structure & architecture
- [x] All 6 agents implemented
- [x] API with REST & WebSocket
- [x] Front-end Mission Control
- [x] Data Layer (MongoDB, PostgreSQL, MinIO)
- [x] Docker Compose setup
- [x] Authentication & notifications
- [x] Real-time monitoring

### 🚧 In Progress (Beta)
- [ ] Integration with real ML frameworks
- [ ] Multi-GPU training support
- [ ] Advanced evaluation metrics
- [ ] Production deployment guides

### 🔮 Planned (v1.0)
- [ ] Kubernetes deployment
- [ ] Advanced model architectures
- [ ] RLHF (Reinforcement Learning from Human Feedback)
- [ ] Multi-model ensemble
- [ ] Cost optimization
- [ ] Advanced security features

---

## 🤝 Contributing

We welcome contributions!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes with tests
4. Commit (`git commit -m 'Add amazing feature'`)
5. Push (`git push origin feature/amazing-feature`)
6. Open a Pull Request

### Guidelines

- **Python**: Follow PEP 8
- **TypeScript**: Required for front-end
- **Tests**: Write tests for new features
- **Documentation**: Update relevant docs
- **Versioning**: Follow semantic versioning

---

## 📚 Additional Documentation

### Core Documentation
- **[Project Specification](./helixia_project.md)** - Detailed project specification
- **[Implementation Tracker](./implementation_tracker.md)** - Development progress
- **[Implementation Status](./IMPLEMENTATION_STATUS.md)** - Current implementation status
- **[Configuration Guide](./CONFIGURATION.md)** - Complete configuration reference
- **[Changelog](./CHANGELOG.md)** - Version history

### Component Documentation
- **[Mission Control README](./mission-control/README.md)** - Front-end documentation
- **[Data Layer README](./data_layer/README.md)** - Data storage guide
- **[API Documentation](http://localhost:8000/docs)** - Interactive API docs (Swagger UI)

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 🙏 Acknowledgments

- Built with [PyTorch](https://pytorch.org/)
- UI powered by [Material-UI](https://mui.com/)
- Inspired by autonomous systems research

---

## 📞 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/helixia/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/helixia/discussions)
- **Email**: support@helixia.ai (example)

---

**Built with ❤️ by the HelixIA team**
