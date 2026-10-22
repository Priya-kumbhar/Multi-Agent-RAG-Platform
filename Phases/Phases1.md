# 🚀 Enterprise RAG + Multi-Agent Platform
## Phase 1 Guide — Updated from Technical Report v1.1

---

## 🌟 What You're Actually Building (Big Picture)

This isn't just a chatbot. You're building something that solves a **real enterprise problem**:

> Companies store knowledge in Slack, Google Drive, Confluence, Jira, Notion... Knowledge workers waste hours searching across all of these. Your platform will make a smart AI that searches all of them **safely**, answers questions **with proof**, and **takes actions** (like creating Jira tickets) — all with proper permission checks.

### The 6 Core Innovations in YOUR Platform

| # | Innovation | What it means in simple words |
|---|-----------|-------------------------------|
| 1 | **Permission-First Retrieval** | Only show search results you're allowed to see |
| 2 | **Grounding Transparency** | Every answer shows WHERE it came from (no making stuff up) |
| 3 | **Stateful Multi-Step Agents** | AI that remembers what it did and does tasks step-by-step |
| 4 | **MCP-First Integrations** | Plug in Slack, Jira, Notion like Lego pieces |
| 5 | **Continuous Accuracy Measurement** | Always measuring how good the answers are |
| 6 | **System One Decisions (Jev + Laya)** | A super-fast "safety checker" that costs almost nothing |

---

## 🏛️ Your System's 6 Layers (Like a Building)

Think of your platform like a skyscraper with 6 floors:

```
🖥️  Floor 6 — CLIENT LAYER
     Next.js Chat UI · Slack Bot · REST API
     (What users see and touch)

🚪  Floor 5 — API GATEWAY (FastAPI)
     Auth · Rate limits · Org isolation · Request logging
     (The front door — checks who's allowed in)

🧠  Floor 4 — DECISION LAYER ← The Smart Safety Layer!
     Laya (local, fast) + Jev (hosted, powerful)
     Routing · Relevance checks · Guardrails · Evaluation
     (Like a quick-thinking security guard)

🤖  Floor 3 — ORCHESTRATION (LangGraph)
     Intent → Knowledge Agent / Action Agent / Multi-step Agent
     (The brain that decides what to do)

🔌  Floor 2 — MCP INTEGRATIONS
     Slack · Google Drive · Jira · Notion · Custom APIs
     (The connectors to real company tools)

🗄️  Floor 1 — RETRIEVAL & STORAGE
     Qdrant (vector search) · PostgreSQL · Redis
     (The basement where everything is stored)

📊  Basement — OBSERVABILITY
     LangSmith · OpenTelemetry · Prometheus
     (The surveillance cameras watching everything)
```

> [!NOTE]
> You don't build all 6 floors at once! Each phase adds one or two floors. Phase 1 is about getting your tools ready so you CAN build.

---

## 🛠️ Your Full Technology Stack

Here's every technology you'll use and why — no surprises later!

| Technology | What it does | When you use it |
|-----------|-------------|-----------------|
| **Python 3.11+** | Main backend language | All phases |
| **FastAPI** | Makes your Python code into a web API | Phase 2+ |
| **LangGraph** | Builds the step-by-step AI agent workflows | Phase 4 |
| **LangSmith** | Watches and measures every AI decision | Phase 5 |
| **Next.js 15** | The chat website users see | Phase 2+ |
| **Qdrant** | Stores and searches document chunks by meaning | Phase 2 |
| **PostgreSQL** | Main database (users, permissions, logs) | Phase 2 |
| **Redis** | Super-fast memory cache | Phase 3+ |
| **Laya** | Fast local decision model (safety/routing) | Phase 3 |
| **Jev** | Hosted decision model (complex safety) | Phase 3 |
| **Claude / GPT** | The LLM that writes the final answers | Phase 2+ |
| **MCP Servers** | Slack, Jira, Notion connectors | Phase 4 |
| **Docker** | Runs databases safely in containers | Phase 2 |
| **Git + GitHub** | Saves your code history | Phase 1 ← NOW |

---

## 🎯 Phase 1 — Your Mission: Set Up Your Workshop

### What we're achieving
Before a carpenter builds furniture, they set up their workshop. Phase 1 = getting every tool installed, every account created, and your project organized so ALL future phases go smoothly.

### Why this phase matters
If you skip or rush this phase, you'll hit mysterious errors later that are really hard to debug. Solid foundations = faster building! 🏗️

---

## 📋 Your 6 Steps — Do Them In Order!

---

### ✅ Step 1.1 — Install Your 5 Core Tools

Install these in this exact order. After EACH one, verify it works before moving on.

| Tool | Why You Need It | Download |
|------|----------------|---------|
| **Python 3.11 or 3.12** | Our main language — FastAPI, LangGraph, all AI code is Python | python.org |
| **Node.js 20+** | Runs the Next.js website | nodejs.org |
| **Git** | Saves your work history — like unlimited "Undo" for your whole project | git-scm.com |
| **Docker Desktop** | Runs Qdrant, PostgreSQL, Redis in isolated containers | docker.com/products/docker-desktop |
| **VS Code** | Your code editor | code.visualstudio.com |

**How to verify each tool works:**
- Open your terminal (PowerShell on Windows, Terminal on Mac)
- Ask each tool to tell you its version number
- If it responds → it's installed ✅
- If it says "not found" → reinstall and try again

> [!IMPORTANT]
> **Windows only:** When installing Python, you MUST tick the checkbox that says **"Add Python to PATH"** on the very first installer screen. If you miss it, uninstall Python and reinstall.

> [!IMPORTANT]
> **Windows only:** Docker Desktop needs something called **WSL 2** to work. If Docker shows a warning about WSL 2, follow the link it gives you — it's a 5-minute fix.

---

### ✅ Step 1.2 — Create Your Free Accounts

| Account | What it does in YOUR project | Website |
|---------|----------------------------|---------|
| **GitHub** | Stores your code online safely | github.com |
| **LangSmith** | Traces every AI agent run so you can see what went wrong | smith.langchain.com |
| **OpenAI** OR **Anthropic** | The LLM brain that generates answers | platform.openai.com |

**After creating LangSmith:**
1. Go to Settings → API Keys
2. Create a new API key
3. Copy it and save it in a **private text file** on your computer
4. Never share it or paste it in your code files directly!

**About LLM accounts (OpenAI/Anthropic):**
- You'll need a small amount of credit (\$5 is plenty to start)
- Save your API key the same way as LangSmith

> [!WARNING]
> API keys are like passwords. If someone gets your OpenAI API key, they can spend YOUR money. Keep them private. We'll set up a safe way to use them in Step 1.5.

---

### ✅ Step 1.3 — Create Your Project Folder Structure

Create a folder called `enterprise-rag-project` somewhere easy to find (like your Desktop or Documents). Then create this structure inside it **by hand** — understand what each folder is for!

```
enterprise-rag-project/
│
├── backend/                    ← All Python code lives here
│   ├── api/                    ← FastAPI endpoints (the "doors" to your app)
│   ├── agents/                 ← LangGraph multi-step agents
│   ├── rag/                    ← Document ingestion + retrieval engine
│   ├── decision/               ← Laya + Jev guardrail layer
│   └── db/                     ← Database connection helpers
│
├── frontend/                   ← Next.js chat UI goes here
│
├── infra/                      ← Docker Compose files for databases
│
├── docs/                       ← Your notes and project documentation
│
├── tests/                      ← Code to test your features work
│
├── .env.example                ← A TEMPLATE listing what secrets are needed
│                                  (fake values only — never real keys!)
└── .gitignore                  ← Tells Git what files to NEVER save
```

**What each part is connected to from the Technical Report:**
- `backend/rag/` → Floor 1 of your building (Qdrant + PostgreSQL retrieval)
- `backend/decision/` → Floor 4 (Laya + Jev decision layer)
- `backend/agents/` → Floor 3 (LangGraph orchestration)
- `backend/api/` → Floor 5 (FastAPI gateway)
- `frontend/` → Floor 6 (Next.js client)
- `infra/` → Where Docker will run Qdrant, PostgreSQL, Redis

---

### ✅ Step 1.4 — Set Up Git and GitHub

Git is your project's time machine. Every day you code, you save a "snapshot." If you break something, you can go back.

**Key vocabulary:**
- **Repository (repo)**: Your project's home on GitHub
- **Commit**: One snapshot of your work
- **Push**: Send your commit up to GitHub
- **`.gitignore`**: A list of files Git will NEVER touch

**What to do:**
1. Create a new repository on GitHub called `enterprise-rag-project`
2. Link it to your local folder
3. Create a `.gitignore` file and add these entries to it:
   - `.env` (your secret keys — NEVER commit these!)
   - `venv/` or `.venv/` (your Python virtual environment)
   - `__pycache__/` (Python auto-generated files)
   - `.next/` (Next.js build files)
   - `node_modules/` (Node.js packages)
4. Make your very first commit with a message like `"Initial project structure"`
5. Push it to GitHub and verify it appears online

> [!CAUTION]
> The MOST COMMON beginner mistake is accidentally committing a `.env` file with real API keys to GitHub. **Always set up `.gitignore` BEFORE your first commit.** Double-check that `.env` is listed in `.gitignore` before you ever run `git commit`.

---

### ✅ Step 1.5 — Set Up Python Virtual Environment

A **virtual environment** is a clean, isolated room just for your project's Python packages. It stops your project's packages from clashing with other Python projects on your computer.

**The concept:**
- Every Python project needs its own set of packages (libraries)
- Without a virtual environment, all projects share the same packages → chaos!
- With a virtual environment → each project has its own private shelf 📚

**Where to create it:** Inside your `backend/` folder.

**Your `.env` file (where secrets go):**
- Create a `.env` file inside `backend/` (this stays on YOUR computer only)
- Put your API keys in here, never in your code files
- Create a `.env.example` file at the project root with FAKE placeholder values so others know what keys are needed

**Example of what `.env.example` might look like (FAKE values):**
```
OPENAI_API_KEY=your-openai-key-here
LANGSMITH_API_KEY=your-langsmith-key-here
LANGSMITH_PROJECT=enterprise-rag-project
```

> [!TIP]
> Always activate your virtual environment BEFORE installing any Python packages. If you forget, you'll install things globally and create headaches later.

---

### ✅ Step 1.6 — The "Hello World" Proof Tests

Prove to yourself that everything works with two tiny experiments. If either fails, fix it NOW before writing hundreds of lines of code on a broken foundation!

**Test A — Tiny FastAPI Server:**
- Inside `backend/`, create a single Python file
- Make it start a web server that responds with `"Hello World"` when you visit it
- Open your browser and go to `http://localhost:8000`
- You should see Hello World ✅

**Test B — Tiny Next.js Page:**
- Inside `frontend/`, create a new Next.js project
- Run it and open your browser to `http://localhost:3000`
- You should see the Next.js welcome page ✅

> [!NOTE]
> These "Hello World" tests are NOT throwaway experiments. They prove your tools work AND they become the skeleton of your real app later. Every real project starts exactly like this!

---

## ⚠️ Common Mistakes to Watch Out For

| Mistake | How to avoid it |
|---------|----------------|
| Python not found after install | Re-install and tick "Add to PATH" |
| `npm` not found | Re-install Node.js |
| Docker "WSL 2 required" error | Follow Docker's WSL 2 setup link |
| API key committed to GitHub | Always add `.env` to `.gitignore` FIRST |
| Installing packages globally (not in venv) | Always activate venv before `pip install` |
| Using Python 3.13 (too new) | Stick to Python 3.11 or 3.12 for compatibility |
| Skipping verification steps | Verify EACH tool before installing the next |

---

## ✅ Phase 1 Completion Checklist

Don't say "Phase 1 done!" until every box is ticked:

**Tools:**
- [ ] `python --version` → shows 3.11 or 3.12
- [ ] `node --version` → shows 20+
- [ ] `git --version` → shows a version number
- [ ] Docker Desktop → shows "Engine Running"
- [ ] VS Code is installed and open

**Accounts:**
- [ ] GitHub account created
- [ ] LangSmith account + API key saved safely
- [ ] OpenAI or Anthropic account + API key saved safely

**Project Setup:**
- [ ] `enterprise-rag-project/` folder exists with all subfolders
- [ ] `.gitignore` includes `.env`, `venv/`, `node_modules/`, `__pycache__/`, `.next/`
- [ ] `.env.example` exists with fake placeholder values
- [ ] First commit pushed to GitHub
- [ ] Python virtual environment created inside `backend/`

**Proof Tests:**
- [ ] FastAPI "Hello World" → works at `http://localhost:8000`
- [ ] Next.js page → works at `http://localhost:3000`

---

## 🎉 What Comes Next (Phase 2 Preview)

Once Phase 1 is done, Phase 2 is where the real fun begins:
- Start Docker and run PostgreSQL + Qdrant + Redis
- Create database tables for users, organizations, and documents (with permission fields)
- Write your first document ingestion script
- Build your first permission-aware search function
- Create your first FastAPI endpoint: `question + user_id → answer + citations` 🔥

---

*You are the only one writing the code. I'm your guide. Every line you type yourself is a skill you're building for life! 🌟*

*— Tell me "Phase 1 done!" when your checklist is complete.*
