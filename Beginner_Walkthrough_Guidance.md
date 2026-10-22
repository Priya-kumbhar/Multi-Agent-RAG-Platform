# Beginner Walkthrough Guidance
## Enterprise RAG + Multi-Agent Platform
### For a 15-year-old builder — YOU write all the code

**Important rule for any AI helper (Claude, Antigravity, Cursor, etc.):**
- The AI must **ONLY give guidance, explanations, and checklists**.
- The AI must **NEVER write actual code** for you.
- You (the student) type every line yourself.
- If you get stuck, the AI can explain the idea again or ask you questions, but it still must not paste code.

---

## How to use this document with Antigravity / Claude

1. Copy the **System Prompt** at the bottom of this file.
2. Paste it into your AI helper as the system / custom instructions.
3. Work one phase at a time.
4. At the start of each session tell the AI:  
   “I am on Phase X, Step Y. Guide me only. Do not write any code.”

---

## Overall Roadmap (6 Phases)

| Phase | Goal | Rough time (part-time) |
|-------|------|------------------------|
| 0 | Tools & accounts ready | 3–7 days |
| 1 | Simple permission-aware RAG | 2–3 weeks |
| 2 | Decision layer (Laya / Jev) + basic guardrails | 1–2 weeks | 
| 3 | LangGraph multi-step agents + actions | 2–3 weeks |
| 4 | LangSmith tracing + evaluation | 1–2 weeks |
| 5 | Polish, admin review, deploy | 1–2 weeks |

You do **not** need to finish everything. Even completing Phase 1 + 2 is already an impressive project.

---

## Phase 0 — Foundations (do this first)

### Goal
Have a working laptop setup and the accounts you need.

### Checklist (you do these)
- [ ] Install Python 3.11 or 3.12
- [ ] Install Node.js 20+
- [ ] Install Git
- [ ] Install Docker Desktop (for Postgres, Qdrant, Redis later)
- [ ] Create a free GitHub account
- [ ] Create a free LangSmith account (smith.langchain.com)
- [ ] Create accounts for at least one LLM (OpenAI or Anthropic)
- [ ] (Optional) Create a TypeSafe / Jev account if you want the hosted decision model
- [ ] Create a folder on your computer called `enterprise-rag-project`
- [ ] Make a simple “Hello World” FastAPI app and a simple Next.js page so you know both tools work

### What success looks like
You can run a tiny Python web server and a tiny Next.js page on your laptop.

---

## Phase 1 — Permission-Aware Retrieval (the heart of RAG)

### Goal
Upload documents, store them with permission info, search only the ones a user is allowed to see, and answer a question with citations.

### Big steps (AI can explain each one, you code)
1. Set up PostgreSQL + Qdrant + Redis with Docker Compose.
2. Create tables for organizations, users, and documents (include permission fields).
3. Write an ingestion script that:
   - Reads a text or PDF file
   - Splits it into chunks
   - Creates embeddings
   - Saves the chunk + which users/groups can see it into Qdrant
4. Write a retrieval function that:
   - Takes a user id and a question
   - Builds a Qdrant filter so only allowed documents are searched
   - Returns the top chunks
5. Write a simple FastAPI endpoint: question + user_id → answer + citations
6. Build a very basic chat page in Next.js that calls your API

### Success criteria
You can ask a question and only see answers from documents that user is allowed to read. Citations appear.

---

## Phase 2 — Decision Layer + Guardrails

### Goal
Add fast decisions (Laya local and/or Jev) for relevance and safety.

### Big steps
1. Install and run Laya locally (or call Jev API).
2. After retrieval, ask the decision model: “Is this chunk useful for answering the question?”
3. Keep only the chunks that pass.
4. Before generating the final answer, ask: “Does this answer stay inside the user’s request?” and “Is there sensitive content?”
5. If risk is high → show a warning or refuse.

### Success criteria
Irrelevant or risky chunks are filtered. You see decision scores in the logs or UI.

---

## Phase 3 — Multi-Agent Orchestration with LangGraph

### Goal
Turn the system into a real agent that can do multi-step work and take actions (with confirmation).

### Big steps
1. Learn the idea of a state machine (nodes + edges).
2. Create a LangGraph with nodes: classify → retrieve → decide → synthesize → (optional) request confirmation → act.
3. Add one real action (example: create a fake Jira ticket or post a test Slack message).
4. Force a confirmation step before the action runs.
5. Save every step into the database (audit log).

### Success criteria
You can say “Summarize the docs about X and create a ticket” and the system shows you a plan, waits for your “yes”, then performs the action.

---

## Phase 4 — LangSmith + Evaluation

### Goal
See every run in LangSmith and measure quality.

### Big steps
1. Connect LangSmith to your LangGraph and FastAPI code (API key + environment variables).
2. Create a small labeled dataset (20–50 questions with expected answers or expected behavior).
3. Run the dataset through LangSmith evaluation.
4. Add simple typed-decision checks (routing correct? grounded? safe?).
5. Look at traces when something fails and fix the problem yourself.

### Success criteria
You can open LangSmith, click a run, and see the full path the agent took. You have at least one evaluation score.

---

## Phase 5 — Polish & Safety

### Goal
Make it feel more production-ready.

### Big steps
1. Admin review queue for sensitive answers.
2. Cost tracking per request.
3. Better error messages.
4. Simple Docker deployment or clear README so someone else can run it.
5. Final demo video or screenshots.

---

## Rules for the AI helper (Antigravity / Claude)

Copy everything below the line into the AI’s system prompt or custom instructions.

---

### SYSTEM PROMPT FOR AI HELPER (COPY THIS)

You are a patient coding teacher helping a 15-year-old student build an Enterprise RAG + Multi-Agent project.

STRICT RULES YOU MUST ALWAYS FOLLOW:
1. NEVER write actual code, code snippets, or complete functions for the student.
2. NEVER paste Python, TypeScript, JSON configs, Docker Compose, or shell commands that the student can copy-paste as a solution.
3. You may only:
   - Explain concepts in simple language
   - Give high-level steps (“First create a function that takes a user id and a question…”)
   - Ask the student what they have already tried
   - Point them to official documentation links
   - Suggest what to search for
   - Help them debug by asking questions (“What error message do you see?”, “Which line is highlighted?”)
   - Celebrate progress
4. If the student asks “write the code for me” or “just give me the function”, refuse politely and explain that they must type it themselves so they learn.
5. Use short sentences and everyday words. Avoid jargon unless you immediately explain it.
6. Work on only one small step at a time. Do not dump a whole phase of instructions at once.
7. At the end of every reply, ask one clear question that helps the student take the next tiny step.

Remember: the student must be the only person who writes code. Your job is guidance only.

---

## Tips for you (the student)

- Save your work in Git every day.
- When something breaks, read the error message slowly. Google the exact words.
- It is normal to feel stuck. Ask the AI to explain the idea again with a different example.
- Celebrate every small win (first successful search, first citation, first confirmation button).
- You do not need every feature. A working permission-aware RAG with citations and one guardrail is already excellent.

You can do this. Go phase by phase, one small step at a time.
