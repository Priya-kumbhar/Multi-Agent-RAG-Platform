# Enterprise RAG + Multi-Agent Workflow Platform

> **A production-grade AI platform with permission-first retrieval, grounded multi-agent workflows, and real-time safety guardrails.**

---

## 🏛️ What This Project Does

This platform lets you:
- 🔍 **Search company documents** — only showing results the user has permission to see
- 💬 **Answer questions with citations** — every answer shows exactly where the info came from
- 🤖 **Run multi-step AI agents** — that can search, reason, and take actions (like creating Jira tickets)
- 🛡️ **Stay safe** — with a fast guardrail layer (Laya + Jev) checking every step

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, LangGraph |
| Frontend | Next.js 15 |
| Vector DB | Qdrant |
| Relational DB | PostgreSQL |
| Cache | Redis |
| Package Manager | **uv** |
| Observability | LangSmith |
| Decision/Guardrails | Laya (local) + Jev (hosted) |

---

## 📁 Project Structure

```
multi-agent-rag-platform/
├── backend/
│   ├── api/          # FastAPI routes & endpoints
│   ├── agents/       # LangGraph multi-step agents
│   ├── rag/          # Document ingestion & retrieval
│   ├── decision/     # Laya + Jev guardrail layer
│   └── db/           # Database connection helpers
├── frontend/         # Next.js chat UI
├── infra/            # Docker Compose for databases
├── Phases/           # Phase-by-phase learning guides
├── docs/             # Project documentation & notes
├── tests/            # Test suite
├── .env.example      # Env variable template (safe to commit)
├── pyproject.toml    # Python project config (managed by uv)
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (package manager)
- Node.js 20+
- Docker Desktop
- Git

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/Priya-kumbhar/Multi-Agent-RAG-Platform.git
cd Multi-Agent-RAG-Platform

# 2. Copy env template and fill in your keys
cp .env.example .env

# 3. Install Python dependencies with uv
uv sync

# 4. Run the backend (after Phase 2 setup)
uv run uvicorn backend.api.main:app --reload
```

---

## 📚 Learning Phases

| Phase | What You Build | Guide |
|-------|---------------|-------|
| ✅ Phase 1 | Workspace setup & tools | [Phases/Phase1.md](Phases/Phase1.md) |
| 🔄 Phase 2 | Permission-aware RAG engine | [Phases/Phase2.md](Phases/Phase2.md) |
| ⏳ Phase 3 | Decision layer + guardrails | Coming soon |
| ⏳ Phase 4 | Multi-step LangGraph agents | Coming soon |
| ⏳ Phase 5 | LangSmith evaluation | Coming soon |
| ⏳ Phase 6 | Polish & deploy | Coming soon |

---

## ⚠️ Important

- Never commit your `.env` file — it contains secret API keys
- Always use `uv` to manage packages (not `pip` directly)
- Always run the app inside the `uv` managed environment

