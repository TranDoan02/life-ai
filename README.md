# Molecule Design Pipeline 🧪

An agentic molecule generation and screening pipeline using **FastAPI**, **Celery**, **RDKit**, and **PostgreSQL**.

## 🏗️ Architecture

```text
Client
  |
  |  POST /runs
  v
FastAPI (API layer)
  |
  |  enqueue task
  v
Redis (Broker)
  |
  v
Celery Worker
  |
  |  Planner → Generator → RDKit → Screening → Ranker
  v
PostgreSQL (asyncpg + SQLAlchemy)
```

## 🚀 Quick Start

### 1. Prerequisites
- Docker & Docker Compose
- Python 3.10+
- Conda or Venv (recommended)

### 2. Environment Setup
Clone the repository and choose your favorite package manager:

#### Option A: Using `uv` (Recommended - Ultra Fast)
```bash
# Create venv and install dependencies in one go
uv venv
uv pip install -r requirements.txt
```

#### Option B: Using `pip`
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

> **Note**: If you encounter NumPy errors with RDKit, ensure `numpy<2.0.0` is installed.

### 3. Infrastructure (Docker)
Start PostgreSQL and Redis:

```bash
docker-compose up -d
```

### 4. Database Initialization
Since the project uses asyncpg, manually initialize the tables:

```bash
# PowerShell
Get-Content schema.sql | docker exec -i molecule_db psql -U postgres -d molecule_db

# Linux/macOS
docker exec -i molecule_db psql -U postgres -d molecule_db < schema.sql
```

### 5. Start the Services

**Start Celery Worker:**
```bash
celery -A app.core.celery_app worker --loglevel=info
```

**Start FastAPI Server:**
```bash
uvicorn app.main:app --reload
```

## 📡 API Usage

### Start a Molecule Design Run
```bash
curl -X POST http://127.0.0.1:8000/runs \
  -H "Content-Type: application/json" \
  -d '{
    "rounds": 3,
    "candidates_per_round": 50,
    "max_violations": 1
  }'
```

### Get Run Status & Results
```bash
curl http://127.0.0.1:8000/runs/{run_id}
```

### View Audit Trail (Trace System) ⭐
See exactly what decisions each agent made:
```bash
curl http://127.0.0.1:8000/runs/{run_id}/trace
```

## 📁 Project Structure

- `app/api`: FastAPI route handlers
- `app/agents`: Agentic logic (Planner, Generator, Ranker)
- `app/services`: Chemistry tools (RDKit, Screening) and Audit (Trace)
- `app/models`: SQLAlchemy 2.0 models (Run, Molecule, Trace)
- `app/tasks`: Celery background tasks
- `schema.sql`: Database initialization script

## ✨ Key Features
- **Agentic Loop**: Decoupled agents for planning, generating, and ranking.
- **Trace System**: Every decision is logged for reproducibility and audit.
- **Modern Stack**: SQLAlchemy 2.0 (Mapped/mapped_column), Async I/O, Pydantic v2.
- **Production Ready**: Celery for long-running chemical simulations, keeping the API responsive.

---
Developed for **LIFE AI** Interview demo.
