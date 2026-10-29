# 🔧 Phase 1 — Workspace Setup & Foundations

> **Stop after this phase and tell me "Phase 1 done!" when finished!**

---

## 🎯 Goal

Set up your complete development workshop before writing a single line of real code.

By the end of this phase:

| What you have | Why it matters |
|--------------|---------------|
| Python 3.12 + `uv` installed | Manages all your packages cleanly |
| Node.js 20+ + Git + Docker Desktop | Powers frontend, version control, and databases |
| Project folder structure created | Every future file has a home |
| GitHub repo live and connected | Your code is safely backed up from day one |
| LangSmith + LLM accounts ready | You'll need these keys in Phase 2 |
| `.gitignore` protecting your secrets | API keys never accidentally go to GitHub |
| FastAPI "Hello World" working | Proves Python tooling is correctly set up |

---

## 🤔 Why This Phase Matters

Skipping or rushing setup causes mysterious errors later — errors that are hard to
debug because the problem is hidden in the foundations, not the code itself.

Every professional developer sets up their workspace before touching the real project.
This phase is the same thing. A good foundation = faster building for every phase after.

---

## 🧠 Core Concepts Before You Start

### What is `uv`?
`uv` is a modern Python package manager — much faster than `pip`. Instead of
`pip install`, you use `uv add`. It manages a **lockfile** (`uv.lock`) that
records the exact version of every package, so your project works the same way
on any machine.

```
OLD way:   pip install fastapi       → version might vary machine to machine
NEW way:   uv add fastapi            → version is locked in uv.lock ✅
```

### What is a Virtual Environment?
An isolated "room" for your project's packages. Without it, all your Python
projects share the same packages → version conflicts → chaos.

`uv` creates this automatically when you run `uv init` or `uv sync`.
It lives in the `.venv/` folder and is already in your `.gitignore`.

### What is `.gitignore`?
A file that tells Git: *"Never track these files."* The most important entry
is `.env` — which contains your real API keys. If `.env` ever reaches GitHub,
anyone on the internet can use your API key and spend your money.

---

## 🪜 Step-by-Step Instructions

---

### Step 1 — Install Your Five Core Tools

Install in this exact order. Verify each one before moving on.

| Tool | Why You Need It | Download |
|------|----------------|---------|
| **Python 3.12** | Main language — FastAPI, LangGraph, all AI code | python.org |
| **`uv`** | Package manager (replaces pip) | docs.astral.sh/uv |
| **Node.js 20+** | Runs the Next.js frontend | nodejs.org |
| **Git** | Version control — saves your work history | git-scm.com |
| **Docker Desktop** | Runs databases in containers | docker.com/products/docker-desktop |

Verify all tools after installing:
```
python --version          → should say 3.12.x
uv --version              → should say 0.x.x
node --version            → should say v22.x.x
git --version             → any version number
docker --version          → any version number
```

> ⚠️ **Windows:** When installing Python, tick **"Add Python to PATH"** on the first
> installer screen. Miss it → uninstall and reinstall.

> ⚠️ **Windows:** Docker Desktop needs **WSL 2**. If Docker shows a WSL 2 warning,
> follow the link it gives you — it's a 5-minute fix.

> ⚠️ **Important:** This project uses `uv`. The `uv init` command created your
> `.venv` using whatever Python `uv` found. Your `.venv` is currently running
> Python 3.14 (a preview version). Fix this by pinning to 3.12 (see Step 4).

---

### Step 2 — Create Three Free Accounts

| Account | What it does in YOUR project | Website |
|---------|----------------------------|---------|
| **GitHub** | Stores your code online safely | github.com |
| **LangSmith** | Traces every AI agent run — see what went wrong | smith.langchain.com |
| **OpenAI** OR **Anthropic** | The LLM brain that generates answers | platform.openai.com |

**After creating LangSmith:**
1. Go to **Settings → API Keys**
2. Create a new key
3. Copy it and save it somewhere private (a text file, NOT in your code)

**For OpenAI:** You need a small amount of credit (~\$5 is plenty to start).

> ⚠️ API keys are like passwords. If someone gets your OpenAI key they can spend
> your money. Keep them in `.env` only — never in any code file.

---

### Step 3 — Project Folder Structure

Your workspace is already initialized with `uv`. Check that this full structure exists.
If any folder is missing, create it now:

```
D:\Multi-Agent RAG Platform\
│
├── backend/
│   ├── __init__.py         ← makes backend a Python package
│   ├── api/
│   │   └── __init__.py
│   ├── agents/
│   │   └── __init__.py
│   ├── rag/
│   │   └── __init__.py
│   ├── decision/
│   │   └── __init__.py
│   └── db/
│       └── __init__.py
│
├── frontend/               ← Next.js goes here (Phase 2+)
│
├── infra/                  ← docker-compose.yml goes here (Phase 2)
│
├── docs/                   ← your notes + test documents
│
├── tests/                  ← test files
│
├── Phases/
│   ├── Phase1.md           ← this file
│   └── Phase2.md           ← ready and waiting
│
├── .env                    ← YOUR real secrets (never commit!)
├── .env.example            ← fake template (safe to commit ✅)
├── .gitignore              ← tells Git what to ignore
├── .python-version         ← pins Python to 3.12
├── pyproject.toml          ← project config (managed by uv)
├── uv.lock                 ← exact package versions (commit this!)
└── README.md               ← project overview
```

> ✅ The `__init__.py` files inside `backend/` and its subfolders are important.
> They tell Python: *"this folder is a module you can import from."*
> Without them, you'll get `ModuleNotFoundError` when running FastAPI.

---

### Step 4 — Pin Python to 3.12

Your `.python-version` file should say `3.12` (not 3.14 — that's a preview version
and breaks many packages). Check it:

```
cat .python-version
```

If it says `3.14`, it has already been fixed for you. Recreate your venv cleanly:

```
uv venv --python 3.12
uv sync
```

Verify:
```
uv run python --version   → should say Python 3.12.x
```

---

### Step 5 — Set Up `.env` and `.env.example`

**`.env.example`** (safe to commit — contains fake placeholder values) is already
created. It looks like this:

```
OPENAI_API_KEY=your-openai-api-key-here
LANGSMITH_API_KEY=your-langsmith-api-key-here
LANGSMITH_PROJECT=enterprise-rag-platform
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=rag_platform
POSTGRES_USER=rag_user
POSTGRES_PASSWORD=your-postgres-password-here
QDRANT_HOST=localhost
QDRANT_PORT=6333
REDIS_URL=redis://localhost:6379
```

**Your job:** Copy `.env.example` to `.env` and fill in your real values:

```
copy .env.example .env
```

Then open `.env` and replace the placeholders with your real API keys.

Verify `.env` is ignored by Git (it must NOT appear):
```
git status
```

---

### Step 6 — Fix `.gitignore`

Your `.gitignore` has been updated to include all the important entries.
Verify the key ones are there:

```
cat .gitignore
```

You should see: `.env`, `.venv`, `node_modules/`, `.next/`, `__pycache__/`

---

### Step 7 — "Hello World" Proof Test

Before moving to Phase 2, prove that Python + uv work correctly together.

Add FastAPI and uvicorn:
```
uv add fastapi uvicorn
```

Your `main.py` at the project root currently has a simple `print("Hello...")`.
Edit it to be a tiny FastAPI app with one endpoint that returns `{"message": "Hello from RAG Platform!"}`.

Run it:
```
uv run uvicorn main:app --reload --port 8000
```

Open in your browser:
```
http://localhost:8000
```

✅ You should see: `{"message": "Hello from RAG Platform!"}`

Stop the server with `Ctrl + C` when done.

---

### Step 8 — Commit Everything

```
git add .
git commit -m "Phase 1: workspace setup, gitignore, pyproject, __init__ files, hello world"
git push
```

Verify on GitHub that your repo is up to date and that `.env` is NOT visible in any file.

---

## 📁 Files Created / Fixed in Phase 1

| File | Purpose |
|------|---------|
| `.gitignore` | Updated — protects `.env`, `node_modules/`, `.next/`, logs |
| `.python-version` | Fixed to `3.12` (was incorrectly `3.14`) |
| `pyproject.toml` | Fixed `requires-python = ">=3.12"` (was `>=3.14`) |
| `README.md` | Written — full project overview and structure |
| `.env.example` | Created — safe template showing all required keys |
| `backend/__init__.py` | Created — makes backend importable as a Python package |
| `backend/api/__init__.py` | Created |
| `backend/rag/__init__.py` | Created |
| `backend/agents/__init__.py` | Created |
| `backend/decision/__init__.py` | Created |
| `backend/db/__init__.py` | Created |

---

## ⚠️ Common Mistakes

| Mistake | Why It's Bad | How to Avoid |
|---------|-------------|--------------|
| Missing "Add Python to PATH" during install | `python` command not found in terminal | Reinstall Python and tick the box |
| Using Python 3.14 (preview) | Many packages don't support it yet | Pin to 3.12 in `.python-version` |
| Running `pip install` instead of `uv add` | Installs globally, not in project venv | Always `uv add` |
| Committing `.env` to GitHub | Exposes your API keys publicly | Check `git status` before every commit |
| Missing `__init__.py` in backend folders | `ModuleNotFoundError` when running FastAPI | Every backend subfolder needs one |
| Not committing `uv.lock` | Other machines can't reproduce exact versions | `uv.lock` should be in Git |

---

## ✅ Phase 1 Success Checklist

- [ ] 🟢 `python --version` → 3.12.x
- [ ] 🟢 `uv --version` → any version
- [ ] 🟢 `node --version` → v20+ or v22+
- [ ] 🟢 `git --version` → any version
- [ ] 🟢 Docker Desktop → "Engine Running" status
- [ ] 🟢 GitHub account + LangSmith account + OpenAI/Anthropic account ready
- [ ] 🟢 All backend subfolders have `__init__.py`
- [ ] 🟢 `.env` created with your real keys (NOT committed to Git)
- [ ] 🟢 `.env.example` exists with fake placeholders (IS committed)
- [ ] 🟢 `git status` does NOT show `.env`
- [ ] 🟢 `uv run uvicorn main:app --port 8000` → browser shows Hello World ✅
- [ ] 🟢 `git push` done — repo is up to date on GitHub

---

## 🎊 What You Have After Phase 1

A **professional-grade project workspace** that mirrors how real engineering teams
set up their repositories. Your foundations are solid:

- ✅ Python 3.12 managed cleanly by `uv`
- ✅ All secrets protected by `.gitignore`
- ✅ Backend organized as proper Python packages
- ✅ Project documented with a real README
- ✅ Code safely backed up on GitHub

---

## 🎉 When Done

Tell me **"Phase 1 done!"** and we move to **Phase 2 — Permission-Aware RAG Engine** 🗄️

In Phase 2, you'll start three databases with Docker, design database tables for
users and documents, build a full ingestion pipeline, write permission-filtered search,
and create your first FastAPI endpoint that answers questions with source citations.

---

*Phase 1 — Workspace Setup & Foundations*
