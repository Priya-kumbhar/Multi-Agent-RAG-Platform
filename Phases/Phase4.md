# 🤖 Phase 4 — LangGraph Multi-Step Agents

> **Stop after this phase and tell me "Phase 4 done!" when finished!**

---

## 🎯 Goal

Replace the single `/query` endpoint with a **multi-step AI agent** built on LangGraph.

By the end of this phase, your system has three specialised nodes working as a team:

| Node | Job |
|------|-----|
| **Classifier** | Reads the user's question, decides intent: `knowledge` vs `action` |
| **RAG Node** | Handles knowledge questions — runs retrieval + decision gates + generation |
| **Action Node** | Handles action requests — shows a plan and waits for confirmation |

```
User asks "What is our refund policy?"
        ↓
[Classifier]  →  intent="knowledge"
        ↓
[RAG Node]    →  retrieve → relevance gate → safety gate → answer + citations
        ↓
[END]         →  { answer, citations, grounding_score, safety, relevance_gate }

User asks "Create a Jira ticket about the login bug"
        ↓
[Classifier]  →  intent="action"
        ↓
[Action Node] →  writes a plan, asks for confirmation
        ↓
[END]         →  { plan, needs_confirmation: true }
               (actual execution comes in Phase 5 — for now it shows the plan)
```

---

## 🤔 Why This Phase Matters

Right now your `/query` endpoint is one straight line of code: retrieve → generate → return.

Real enterprise tasks are multi-step. A user might say:
*"Find the security policy and create a Jira ticket for anything outdated."*

That's two steps: first search documents, then take an action — with user confirmation
before anything irreversible happens. A single function can't do this cleanly.

LangGraph gives you a **state machine**: each node is one agent, each arrow is a route.
Every node reads from and writes to a shared "whiteboard" (the state). This is the same
architecture used at Google DeepMind, OpenAI, and Anthropic. Learning it now puts you
ahead of most developers. 🏆

---

## 🧠 Core Concepts Before You Start

### What is a State Machine?

Think of it like a flowchart where each box is an agent and each arrow is a decision:

```
START
  |
  v
[Classifier] --"knowledge"--> [RAG Node] --> END
      |
   "action"
      |
      v
[Action Node] --> END
```

### What is State?

State is the **shared whiteboard** that every node can read and write.
It travels through the entire graph — each node adds its piece.

```
PSEUDOCODE for AgentState:

CLASS AgentState(TypedDict):
    question:        str     ← what the user typed
    user_id:         str     ← who is asking (for permission filtering)
    group_ids:       list[str]   ← their group memberships
    intent:          str     ← "knowledge" or "action" — set by Classifier
    answer:          str     ← the final answer text
    citations:       list[dict]
    grounding_score: float
    safety:          dict
    relevance_gate:  dict
    plan:            str     ← written by Action Node for action requests
    needs_confirmation: bool ← True = frontend must show a confirm button
    error:           str     ← any error message (empty string = no error)
```

### What is a Node?

A node is just a Python function that takes the state and returns the keys it changed:

```
PSEUDOCODE:

def my_node(state: AgentState) -> dict:
    # read whatever you need from state
    # do your work
    # return ONLY the keys you changed (LangGraph merges them in)
    return {"answer": "hello", "citations": []}
```

---

## 🪜 Step-by-Step Instructions

---

### Step 1 — Install LangGraph

```
uv add langgraph
```

Verify:
```
uv run python -c "import langgraph; print('LangGraph', langgraph.__version__)"
```

---

### Step 2 — Create the Folder Structure

```
backend/
└── agents/
    ├── __init__.py        ← already exists (empty)
    └── graph/             ← NEW folder
        ├── __init__.py    ← NEW (empty — marks it as a Python package)
        ├── state.py       ← NEW: AgentState TypedDict
        ├── nodes.py       ← NEW: classifier_node, rag_node, action_node
        └── graph.py       ← NEW: builds and compiles the StateGraph
```

Create the `backend/agents/graph/` folder and all four files.

---

### Step 3 — Write `backend/agents/graph/__init__.py`

This file stays **completely empty**. It just tells Python that `graph` is a module
you can import from. Create it and leave it blank.

---

### Step 4 — Write `backend/agents/graph/state.py`

```
PSEUDOCODE for backend/agents/graph/state.py:

IMPORTS:
    TypedDict from typing

CLASS AgentState(TypedDict):

    # ── Input (set before the graph runs) ──────────────────
    question:  str        ← the user's question
    user_id:   str        ← for permission-filtered retrieval
    group_ids: list[str]  ← the user's group memberships

    # ── Set by Classifier node ──────────────────────────────
    intent: str
        → "knowledge"  = answer a question using documents
        → "action"     = do something (create ticket, send message, etc.)

    # ── Set by RAG node ────────────────────────────────────
    answer:          str
    citations:       list[dict]
    grounding_score: float
    safety:          dict
    relevance_gate:  dict

    # ── Set by Action node ─────────────────────────────────
    plan:                str    ← step-by-step plan for the action
    needs_confirmation:  bool   ← True = wait for user to click "Confirm"

    # ── Error handling ─────────────────────────────────────
    error: str
        → empty string "" = no error
        → any other value = something went wrong, show this to the user
```

---

### Step 5 — Write `backend/agents/graph/nodes.py`

This file has three node functions and one router function.

```
PSEUDOCODE for backend/agents/graph/nodes.py:

IMPORTS:
    from backend.rag.retrieval import retrieve
    from backend.rag.generator import generate_answer
    from langchain_groq import ChatGroq
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.messages import HumanMessage, SystemMessage
    from .state import AgentState
    os, load_dotenv

LOAD .env and set up one shared LLM instance
(same pattern you used in generator.py — Groq first, Gemini fallback)

────────────────────────────────────────────────
NODE 1: classifier_node(state: AgentState) → dict
────────────────────────────────────────────────
Purpose: Decide if the question needs a knowledge lookup or an action

Steps:
    1. Build messages:
       system = """
           You are an intent classifier for an enterprise AI system.
           Classify the user's question into EXACTLY ONE of these:
           - "knowledge": user wants information, facts, or a document search
           - "action": user wants to DO something (create ticket, send message,
                       generate report, update a record, schedule something)
           Reply with ONLY one word: knowledge OR action
       """
       messages = [SystemMessage(system), HumanMessage(state["question"])]

    2. Call LLM:
       response = llm.invoke(messages)
       intent = response.content.strip().lower()

    3. Validate — if intent is not "knowledge" or "action":
       intent = "knowledge"   ← default to safe option

    4. print(f"Classifier: intent = {intent}")

    5. Return: {"intent": intent}

────────────────────────────────────────────────
NODE 2: rag_node(state: AgentState) → dict
────────────────────────────────────────────────
Purpose: Full RAG pipeline — retrieve + decision gates + generate answer

Steps:
    1. Wrap in try/except so errors don't crash the whole graph

    2. chunks = retrieve(
           question  = state["question"],
           user_id   = state["user_id"],
           group_ids = state.get("group_ids", []),
       )

    3. result = generate_answer(
           question = state["question"],
           chunks   = chunks,
       )
       (generate_answer already runs relevance gate + safety gate internally)

    4. Return:
       {
           "answer":          result["answer"],
           "citations":       result["citations"],
           "grounding_score": result["grounding_score"],
           "safety":          result["safety"],
           "relevance_gate":  result["relevance_gate"],
           "error":           "",
       }

    5. In the except block:
       return {
           "answer": "Something went wrong while searching documents.",
           "citations": [],
           "grounding_score": 0.0,
           "safety": {},
           "relevance_gate": {},
           "error": str(the_exception),
       }

────────────────────────────────────────────────
NODE 3: action_node(state: AgentState) → dict
────────────────────────────────────────────────
Purpose: Write a step-by-step plan for the requested action and ask for confirmation

Steps:
    1. Build messages:
       system = """
           You are an enterprise AI assistant planning tool.
           The user wants to perform an action.
           Write a clear, numbered step-by-step plan showing exactly what you
           would do. Be specific. Do NOT execute anything — just plan.
           Keep the plan under 5 steps.
       """
       user_msg = f"Action requested: {state['question']}"

    2. Call LLM:
       response = llm.invoke([SystemMessage(system), HumanMessage(user_msg)])
       plan = response.content

    3. answer = (
           "Here is my plan for your requested action:\n\n"
           + plan
           + "\n\n⚠️ This action requires your confirmation before execution."
       )

    4. Return:
       {
           "plan":               plan,
           "answer":             answer,
           "needs_confirmation": True,
           "citations":          [],
           "grounding_score":    0.0,
           "safety":             {"is_safe": True, "final_score": 1.0},
           "relevance_gate":     {},
           "error":              "",
       }

────────────────────────────────────────────────
ROUTER FUNCTION: route_after_classifier(state) → str
────────────────────────────────────────────────
Purpose: Tell LangGraph which node to visit after the Classifier

    if state["intent"] == "action":
        return "action"
    else:
        return "rag"    ← default: go to RAG node
```

---

### Step 6 — Write `backend/agents/graph/graph.py`

```
PSEUDOCODE for backend/agents/graph/graph.py:

IMPORTS:
    StateGraph, END from langgraph.graph
    from .state import AgentState
    from .nodes import classifier_node, rag_node, action_node, route_after_classifier

FUNCTION build_graph():

    1. Create the graph:
       graph = StateGraph(AgentState)

    2. Add all three nodes:
       graph.add_node("classifier", classifier_node)
       graph.add_node("rag",        rag_node)
       graph.add_node("action",     action_node)

    3. Set the entry point (where every run starts):
       graph.set_entry_point("classifier")

    4. Add a conditional edge from classifier:
       graph.add_conditional_edges(
           "classifier",
           route_after_classifier,
           {"rag": "rag", "action": "action"}
       )

    5. Both branches lead to the end:
       graph.add_edge("rag",    END)
       graph.add_edge("action", END)

    6. Compile and return:
       return graph.compile()


# Build at module level — imported by the API
rag_agent = build_graph()
```

---

### Step 7 — Update `backend/api/main.py`

Wire the graph into the existing `/query` endpoint. Also add a new `/confirm`
endpoint (for when the user clicks "Confirm" on an action plan).

```
PSEUDOCODE — changes to backend/api/main.py:

NEW IMPORT:
    from backend.agents.graph.graph import rag_agent

UPDATE class QueryRequest(BaseModel):
    question:  str
    user_id:   str
    group_ids: list[str] = []

UPDATE class QueryResponse(BaseModel):
    answer:             str
    citations:          list[dict]  ← keep as dict, simpler than nested model
    grounding_score:    float = 0.0
    relevance_gate:     dict  = {}
    safety:             dict  = {}
    intent:             str   = "knowledge"      ← NEW
    plan:               str   = ""               ← NEW
    needs_confirmation: bool  = False            ← NEW
    error:              str   = ""               ← NEW

UPDATE /query endpoint:

    REPLACE the old retrieve → generate_answer calls with:

        initial_state = {
            "question":           question,
            "user_id":            request.user_id,
            "group_ids":          request.group_ids,
            "intent":             "knowledge",   ← default, overwritten by classifier
            "answer":             "",
            "citations":          [],
            "grounding_score":    0.0,
            "safety":             {},
            "relevance_gate":     {},
            "plan":               "",
            "needs_confirmation": False,
            "error":              "",
        }

        result = rag_agent.invoke(initial_state)

        return QueryResponse(
            answer             = result["answer"],
            citations          = result["citations"],
            grounding_score    = result.get("grounding_score", 0.0),
            relevance_gate     = result.get("relevance_gate", {}),
            safety             = result.get("safety", {}),
            intent             = result.get("intent", "knowledge"),
            plan               = result.get("plan", ""),
            needs_confirmation = result.get("needs_confirmation", False),
            error              = result.get("error", ""),
        )

ADD new endpoint: POST /confirm

    Purpose: User clicked "Confirm" on an action plan
    Input:  { "plan": str, "user_id": str }
    Output: { "message": str, "status": str }

    For now, just return:
        {
            "message": "Action confirmed. Execution coming in Phase 5!",
            "status":  "confirmed",
            "plan":    request.plan,
        }

    (Real execution with Jira/Slack MCP connectors comes in Phase 5)
```

---

### Step 8 — Write Tests for the Agent Graph

**File to create:** `tests/test_graph.py`

```
PSEUDOCODE for tests/test_graph.py:

IMPORTS:
    pytest
    from backend.agents.graph.graph import rag_agent
    from backend.agents.graph.state import AgentState

HELPER FUNCTION make_state(question, user_id="test-user") → dict:
    Returns a fully initialised state dict with the given question and user_id.
    Fill all other fields with their defaults (empty strings, False, etc.)

────────────────────────────────────────────────
TEST 1: test_classifier_routes_knowledge_question()
────────────────────────────────────────────────
    state = make_state("What is the refund policy?")
    result = rag_agent.invoke(state)

    → assert result["intent"] == "knowledge"
    → assert "answer" in result
    → assert isinstance(result["citations"], list)

────────────────────────────────────────────────
TEST 2: test_classifier_routes_action_question()
────────────────────────────────────────────────
    state = make_state("Create a Jira ticket about the login bug")
    result = rag_agent.invoke(state)

    → assert result["intent"] == "action"
    → assert result["needs_confirmation"] is True
    → assert result["plan"] != ""

────────────────────────────────────────────────
TEST 3: test_response_has_all_required_fields()
────────────────────────────────────────────────
    state = make_state("What is the leave policy?")
    result = rag_agent.invoke(state)

    required_fields = [
        "answer", "citations", "grounding_score",
        "safety", "relevance_gate", "intent", "error"
    ]
    for field in required_fields:
        assert field in result, f"Missing field: {field}"

────────────────────────────────────────────────
TEST 4: test_api_query_endpoint_uses_graph()
────────────────────────────────────────────────
    IMPORTS:
        from fastapi.testclient import TestClient
        from backend.api.main import app

    client = TestClient(app)
    response = client.post("/query", json={
        "question": "What is our vacation policy?",
        "user_id":  "test-user",
    })

    assert response.status_code == 200
    body = response.json()
    assert "answer" in body
    assert "intent" in body         ← new field
    assert "grounding_score" in body
```

Run all tests:
```
uv run pytest -v
```

---

### Step 9 — Manual End-to-End Test

Test both routes through the graph directly:

```
uv run python -c "
from backend.agents.graph.graph import rag_agent

base = {
    'question': '', 'user_id': 'user-alice', 'group_ids': [],
    'intent': 'knowledge', 'answer': '', 'citations': [],
    'grounding_score': 0.0, 'safety': {}, 'relevance_gate': {},
    'plan': '', 'needs_confirmation': False, 'error': '',
}

# Test 1 - Knowledge
r = rag_agent.invoke({**base, 'question': 'What is the refund policy?'})
print('TEST 1 - Knowledge')
print('Intent:', r['intent'])
print('Answer:', r['answer'][:80])
print('Grounding:', r['grounding_score'])
print()

# Test 2 - Action
r2 = rag_agent.invoke({**base, 'question': 'Create a Jira ticket for the login bug'})
print('TEST 2 - Action')
print('Intent:', r2['intent'])
print('Plan:', r2['plan'][:80])
print('Needs confirmation:', r2['needs_confirmation'])
"
```

---

### Step 10 — Ruff Check

```
uv run ruff check .
uv run ruff format .
```

Fix any warnings ruff reports before moving on.

---

## 📁 New Files in Phase 4

| File | Purpose |
|------|---------|
| `backend/agents/graph/__init__.py` | Module marker (empty) |
| `backend/agents/graph/state.py` | `AgentState` TypedDict — the shared whiteboard |
| `backend/agents/graph/nodes.py` | Three node functions + router |
| `backend/agents/graph/graph.py` | Builds and compiles the StateGraph |
| `tests/test_graph.py` | Tests all three graph routes |

**Modified files:**

| File | What changes |
|------|-------------|
| `backend/api/main.py` | `/query` now invokes the graph; adds `/confirm` endpoint |

---

## ⚠️ Common Mistakes

| Mistake | Why It's Bad | How to Avoid |
|---------|-------------|--------------|
| Returning the full state from a node | Overwrites keys other nodes set | Only return the keys YOUR node changed |
| Forgetting `__init__.py` in `graph/` | `ModuleNotFoundError` on import | Empty file is enough |
| Setting `set_entry_point` after `add_edge` | Graph compiles wrong | Always set entry point BEFORE adding edges |
| Not initialising all state keys before `invoke()` | `KeyError` inside nodes | Use a complete initial state dict (Step 9 shows all keys) |
| Skipping the try/except in `rag_node` | One bad query crashes the whole server | Always wrap node logic in try/except |
| Calling `generate_answer` directly instead of through the graph | Bypasses the classifier and routing logic | Route all queries through `rag_agent.invoke()` |
| Forgetting to update `QueryResponse` with new fields | Frontend gets old shape, tests fail | Add `intent`, `plan`, `needs_confirmation`, `error` |

---

## ✅ Phase 4 Success Checklist

- [ ] 🟢 `uv run python -c "import langgraph; print(langgraph.__version__)"` — no error
- [ ] 🟢 `backend/agents/graph/` folder has all 4 files
- [ ] 🟢 `rag_agent.invoke(state)` — knowledge question → `intent="knowledge"` with answer
- [ ] 🟢 `rag_agent.invoke(state)` — action question → `intent="action"`, `needs_confirmation=True`
- [ ] 🟢 `POST /query` returns `intent`, `plan`, `needs_confirmation`, `error` fields
- [ ] 🟢 `POST /confirm` endpoint returns `{"status": "confirmed"}`
- [ ] 🟢 `uv run pytest -v` — all tests pass (including new `test_graph.py`)
- [ ] 🟢 `uv run ruff check .` — zero errors

---

## 🎊 What You Have After Phase 4

Your platform is now a **real multi-agent system** — the same architecture pattern
used in production AI products at every major tech company. You built it from scratch.

```
User question
      |
      v
[Classifier] ──knowledge──> [RAG Node] ──> answer + citations + scores
      |
   action
      |
      v
[Action Node] ──> plan + needs_confirmation=True
```

You now have:
- ✅ Permission-aware document retrieval (Phase 2)
- ✅ Relevance gate + safety gate + grounding scores (Phase 3)
- ✅ A LangGraph agent that routes intelligently between knowledge and action
- ✅ User confirmation before any action runs
- ✅ Full test coverage across all phases

---

## 🎉 When Done

Tell me **"Phase 4 done!"** and we move to **Phase 5 — LangSmith Tracing + Evaluation** 📊

In Phase 5 you will:
- Connect LangSmith to every LangGraph run (traces every node, cost, latency)
- Create a labeled evaluation dataset (20 test questions)
- Run automated evaluations using LangSmith's evaluation runner
- See accuracy, grounding, and routing metrics on a dashboard
- Debug failures by clicking through traces

---

*Phase 4 — LangGraph Multi-Step Agents*

