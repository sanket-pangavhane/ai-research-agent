# Autonomous AI Research Agent

A full-stack agentic AI system that autonomously researches any topic and produces a structured Markdown report with PDF export.

## Tech Stack

| Layer               | Technology                          |
| ------------------- | ----------------------------------- |
| Backend API         | FastAPI + Python 3.14               |
| Agent Orchestration | LangGraph + LangChain               |
| LLMs                | OpenAI GPT-4.1 / GPT-4.1-mini      |
| Search Tools        | DuckDuckGo, Wikipedia, ArXiv        |
| Database            | PostgreSQL 18                       |
| Cache / Queue       | Redis 8                             |
| Async Tasks         | Celery                              |
| Real-time           | WebSocket + Redis Pub/Sub           |
| PDF Export          | WeasyPrint                          |
| Auth                | JWT (access + refresh) + bcrypt     |
| Frontend            | React 18 + TypeScript + TailwindCSS |

## Quick Start

### 1. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and fill in:

- `OPENAI_API_KEY` — your OpenAI API key (**required**)
- `SECRET_KEY` — a long random string for JWT signing (**required**)

### 2. Start all services

```bash
docker-compose up --build
```

This starts: `postgres`, `redis`, `backend` (FastAPI), `worker` (Celery), `frontend` (React).

Alembic migrations run automatically on backend startup.

### 3. Access

| Service      | URL                          |
| ------------ | ---------------------------- |
| API Docs     | http://localhost:8000/docs   |
| Frontend     | http://localhost:3000        |
| Health Check | http://localhost:8000/health |

## Agent Pipeline

```
POST /api/research/start
        ↓
   [Celery Worker]
        ↓
Orchestrator  → creates research plan + search queries
        ↓
Search        → DuckDuckGo / Wikipedia / ArXiv per query
        ↓
Analyzer      → synthesizes results → key facts
        ↓
Fact-Checker  → verified / disputed facts
        ↓
Writer        → full Markdown report
        ↓
Evaluator     → scores 0-10, triggers revision if < 7.0
        ↓         (max 2 revisions)
   DB saved + WebSocket event sent
```

## API Endpoints

### Auth

| Method | Endpoint               | Description     |
| ------ | ---------------------- | --------------- |
| POST   | `/api/auth/register` | Create account  |
| POST   | `/api/auth/login`    | Get token pair  |
| POST   | `/api/auth/refresh`  | Rotate tokens   |
| POST   | `/api/auth/logout`   | Blacklist token |
| GET    | `/api/auth/me`       | Current user    |

### Research

| Method | Endpoint                          | Description          |
| ------ | --------------------------------- | -------------------- |
| POST   | `/api/research/start`           | Start research (202) |
| GET    | `/api/research/history`         | All user reports     |
| GET    | `/api/research/{id}`            | Report + status      |
| DELETE | `/api/research/{id}`            | Delete report        |
| GET    | `/api/research/{id}/export/pdf` | Download PDF         |

### Real-time

```
WS  /ws/{report_id}?token=<access_token>
```

Events: `status`, `agent_progress`, `completed`, `failed`

## Project Structure

```
Project/
├── docker-compose.yml
├── .env.example
├── backend/
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── requirements.txt
│   ├── alembic/
│   │   └── versions/001_initial_schema.py
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── agents/         ← 6 LangGraph agent nodes
│       │   ├── orchestrator.py
│       │   ├── search.py
│       │   ├── analyzer.py
│       │   ├── fact_checker.py
│       │   ├── writer.py
│       │   └── evaluator.py
│       ├── graph/          ← StateGraph + conditional edges
│       │   ├── state.py
│       │   ├── workflow.py
│       │   └── runner.py
│       ├── tools/          ← LLM factory + search tools
│       ├── tasks/          ← Celery async task
│       ├── websocket/      ← WS manager + router
│       ├── auth/           ← JWT register/login/refresh
│       ├── research/       ← CRUD + PDF export
│       ├── core/           ← security, deps, exceptions
│       └── db/             ← SQLAlchemy session + base
└── frontend/
    ├── Dockerfile
    └── src/
        ├── api/            ← axios client + auth/research API
        ├── contexts/       ← AuthContext
        ├── hooks/          ← useWebSocket
        ├── pages/          ← Login, Register, Dashboard, Report
        └── components/     ← Navbar, ResearchForm, ReportCard, ProgressStream
```

## Architecture Highlights

- **Orchestrator-Worker pattern** — Orchestrator LLM plans strategy; specialist agents execute
- **Reflection loop** — Evaluator scores output (0–10), routes back to Writer if quality < 7.0
- **Async pipeline** — Celery decouples 60–90s LLM execution from HTTP request lifecycle
- **Real-time streaming** — Worker publishes to Redis pub/sub → FastAPI WebSocket → React UI
- **Role-based LLMs** — GPT-4.1 for orchestration reasoning, GPT-4.1-mini for worker tasks
