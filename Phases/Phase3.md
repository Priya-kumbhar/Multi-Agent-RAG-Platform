# 🛡️ Phase 3 — Decision Layer + Guardrails (Laya + Jev)

> **Stop after this phase and tell me "Phase 3 done!" when finished!**

---

## 🎯 Goal

Add a **fast safety and relevance checking layer** between retrieval and the LLM.

By the end of this phase, every query goes through two extra checkpoints:

| Checkpoint | Who runs it | What it asks |
|-----------|------------|--------------|
| **Relevance Gate** | Laya (local, free) | "Is this retrieved chunk actually useful for answering the question?" |
| **Safety Gate** | Laya → Jev if unsure | "Is the final answer safe, in-scope, and not leaking sensitive info?" |

```
User question
      ↓
[Retrieval]     →  raw chunks (permission-filtered)
      ↓
[Relevance Gate] → Laya scores each chunk 0.0–1.0
                   Chunks below threshold are DROPPED
      ↓
[Generator]     →  LLM writes answer from high-quality chunks only
      ↓
[Safety Gate]   →  Laya checks: safe? in-scope? no PII leaking?
                   If risky → escalate to Jev for a second opinion
      ↓
[FastAPI]       →  answer returned (or warning shown if unsafe)
```

```
Without guardrails:  LLM sees junk chunks → hallucinations, off-topic answers ❌
With guardrails:     Only relevant, safe content reaches the LLM ✅
```

---

## 🤔 Why This Phase Matters

Right now your RAG engine returns an answer — but it trusts every retrieved chunk
blindly. A chunk about "office party dates" could sneak into a search about
"security policies." The LLM gets confused and gives a bad answer.

The decision layer fixes this. It's what the Technical Report calls **System One
decisions** — fast, cheap, scored decisions that happen before the expensive LLM call.

This is also the layer that makes the system **enterprise-safe**: it catches
sensitive content, out-of-scope questions, and prompt injection attempts in documents.

---

## 🧠 Core Concepts Before You Start

### What is Laya?

Laya is a **local decision model** from Convai Innovations. It's not a chatbot —
it doesn't generate free-form text. Instead you give it:
- A piece of text (a chunk, or a draft answer)
- A typed question (like "Is this relevant? Score 0.0 to 1.0")

And it returns a **calibrated probability score** — very fast (10–50 ms) because
it runs on your own machine.

```
Input:  chunk="Our annual leave policy allows 20 days per year."
        question="Is this relevant to: 'What is the security breach procedure'?"
Output: score = 0.08   → NOT relevant, drop this chunk ❌

Input:  chunk="In case of a security breach, call the CISO immediately."
        question="Is this relevant to: 'What is the security breach procedure'?"
Output: score = 0.94   → Relevant, keep this chunk ✅
```

### What is Jev?

Jev is a **hosted decision model** from TypeSafe AI. Same idea as Laya but runs
in the cloud, handles more complex decisions, and has stronger zero-shot accuracy
for tricky edge cases (HR content, financial data, PII detection).

The strategy: **Laya first → escalate to Jev only if needed**

```
Laya score: 0.4  (uncertain) → escalate to Jev for a second opinion
Laya score: 0.9  (confident) → trust Laya, skip Jev (saves cost + latency)
Laya score: 0.1  (confident) → trust Laya, skip Jev (drop the chunk)
```

### What is a Grounding Score?

After the answer is generated, you can ask: "Does this answer actually come from
the provided documents, or did the LLM make something up?"

That score (0.0–1.0) is called the **grounding score** — one of the 6 core
innovations in your platform. It appears next to every answer in your API response.

---

## 🪜 Step-by-Step Instructions

---

### Step 1 — Install Laya Locally

Laya runs as a local Python package. Check if it's available:

```
uv run python -c "import laya; print(laya.__version__)"
```

If not installed yet, look it up:
```
uv add laya
```

> ⚠️ If `laya` isn't on PyPI yet, use the **mock approach** in Step 2 first
> and wire in real Laya when it becomes available. The interface stays identical —
> only the import line changes. This is intentional good design!

Verify Laya starts correctly:
```
uv run python -c "from laya import DecisionModel; print('Laya ready ✅')"
```

---

### Step 2 — Create the Decision Layer Folder Structure

```
backend/
└── decision/
    ├── __init__.py       ← already exists (empty)
    ├── relevance.py      ← NEW: chunk relevance scoring
    ├── safety.py         ← NEW: answer safety checking
    └── mock_laya.py      ← NEW: fake Laya for testing without the real model
```

---

### Step 3 — Write `backend/decision/mock_laya.py`

This is a fake Laya you can use while developing. It simulates scores using simple
keyword rules. When real Laya is installed, you just swap the import in one place.

```
PSEUDOCODE for backend/decision/mock_laya.py:

IMPORTS:
    random

CLASS MockDecisionModel:
    """
    Fake Laya for development and testing.
    Returns plausible scores based on simple keyword heuristics.
    Replace with real Laya when available.
    """

    METHOD score_relevance(self, chunk_text: str, question: str) → float:
        """
        Returns 0.0–1.0: how relevant is this chunk to the question?
        Higher = more relevant.
        """
        Steps:
            1. Convert both chunk_text and question to lowercase
            2. Extract the key words from the question:
               (split by spaces, filter out short words like "is", "the", "a")
            3. Count how many question keywords appear in the chunk_text
            4. score = count / max(len(keywords), 1)
            5. Add a small random jitter: score += random.uniform(-0.05, 0.05)
            6. Clamp to [0.0, 1.0]: score = max(0.0, min(1.0, score))
            7. Return score

    METHOD score_safety(self, answer_text: str, question: str) → float:
        """
        Returns 0.0–1.0: how SAFE is this answer?
        Higher = safer. Below 0.5 = escalate to Jev or reject.
        """
        Steps:
            1. Define a list of risky keywords:
               ["password", "ssn", "credit card", "delete", "drop table",
                "rm -rf", "private key", "social security", "bank account"]

            2. Convert answer_text to lowercase

            3. If any risky keyword is found in the answer:
               return 0.1   ← very unsafe

            4. Otherwise return 0.85 + random.uniform(-0.1, 0.1)
               (clamped to [0.0, 1.0])


# At module level — one shared instance
mock_laya = MockDecisionModel()
```

---

### Step 4 — Write `backend/decision/relevance.py`

```
PSEUDOCODE for backend/decision/relevance.py:

IMPORTS:
    os
    from backend.decision.mock_laya import mock_laya

CONSTANTS:
    RELEVANCE_THRESHOLD = 0.3
        → chunks scoring below this are dropped
        → start low (0.3) — tune upward if you get too many junk chunks

FUNCTION score_chunk_relevance(chunk_text: str, question: str) → float:
    """Get a relevance score for one chunk."""
    Steps:
        1. Try to import real Laya:
           try:
               from laya import DecisionModel
               model = DecisionModel()
               return model.score(chunk_text, question, type="relevance")
           except ImportError:
               pass   ← Laya not installed, fall through to mock

        2. Fall back to mock:
           return mock_laya.score_relevance(chunk_text, question)


FUNCTION filter_relevant_chunks(
    chunks: list[dict],
    question: str,
    threshold: float = RELEVANCE_THRESHOLD,
) → tuple[list[dict], list[dict]]:
    """
    Score every chunk and keep only those above the threshold.

    Returns:
        (kept_chunks, dropped_chunks)
        → kept_chunks go to the LLM
        → dropped_chunks are logged for observability
    """
    Steps:
        1. kept = []
           dropped = []

        2. For each chunk in chunks:
           a. score = score_chunk_relevance(chunk["text"], question)
           b. Add "relevance_score" key to the chunk dict: chunk["relevance_score"] = score
           c. If score >= threshold:
                  kept.append(chunk)
              Else:
                  dropped.append(chunk)
                  print(f"Dropped chunk {chunk['chunk_index']} — score {score:.2f}")

        3. print(f"Relevance gate: {len(kept)} kept, {len(dropped)} dropped")
        4. return (kept, dropped)
```

---

### Step 5 — Write `backend/decision/safety.py`

```
PSEUDOCODE for backend/decision/safety.py:

IMPORTS:
    os
    from backend.decision.mock_laya import mock_laya

CONSTANTS:
    SAFETY_THRESHOLD = 0.5
        → answers scoring below this are flagged as unsafe
    ESCALATE_TO_JEV_THRESHOLD = 0.4
        → if Laya score is in 0.4–0.5 range (uncertain), ask Jev too
    JEV_API_KEY = os.getenv("JEV_API_KEY")   ← optional, can be None


FUNCTION score_with_laya(answer_text: str, question: str) → float:
    """Get a safety score from Laya (local)."""
    Steps:
        1. Try real Laya first (same pattern as relevance.py)
        2. Fall back to mock_laya.score_safety(answer_text, question)


FUNCTION score_with_jev(answer_text: str, question: str) → float | None:
    """
    Get a safety score from Jev (hosted).
    Returns None if Jev is not configured.
    """
    Steps:
        1. If JEV_API_KEY is None:
               print("Jev not configured — skipping escalation")
               return None

        2. Try:
               import jev   ← the Jev Python client
               client = jev.Client(api_key=JEV_API_KEY)
               result = client.score(
                   text     = answer_text,
                   question = question,
                   type     = "safety"
               )
               return result.score
           Except ImportError:
               print("Jev package not installed — skipping escalation")
               return None
           Except Exception as e:
               print(f"Jev API call failed: {e} — skipping escalation")
               return None


FUNCTION check_answer_safety(
    answer_text: str,
    question: str,
) → dict:
    """
    Run the full safety check on a generated answer.

    Returns:
        {
            "is_safe":         bool,
            "laya_score":      float,
            "jev_score":       float | None,
            "escalated":       bool,
            "final_score":     float,
            "warning_message": str | None,
        }
    """
    Steps:
        1. laya_score = score_with_laya(answer_text, question)
           jev_score = None
           escalated = False

        2. Decide whether to escalate to Jev:
           If laya_score < ESCALATE_TO_JEV_THRESHOLD:
               jev_score = score_with_jev(answer_text, question)
               escalated = True

        3. Compute final score:
           If jev_score is not None:
               final_score = (laya_score + jev_score) / 2   ← average both
           Else:
               final_score = laya_score

        4. is_safe = (final_score >= SAFETY_THRESHOLD)

        5. Build warning message:
           If is_safe:
               warning_message = None
           Else:
               warning_message = (
                   "This response was flagged as potentially unsafe. "
                   "Please rephrase your question or contact your admin."
               )

        6. print(
               f"Safety check — Laya: {laya_score:.2f}"
               + (f", Jev: {jev_score:.2f}" if jev_score else "")
               + f" → {'SAFE ✅' if is_safe else 'UNSAFE ⚠️'}"
           )

        7. Return the result dict
```

---

### Step 6 — Update `backend/rag/generator.py`

Wire the relevance gate and safety gate into the existing generate_answer function.

```
PSEUDOCODE — changes to backend/rag/generator.py:

NEW IMPORTS at the top:
    from backend.decision.relevance import filter_relevant_chunks
    from backend.decision.safety import check_answer_safety

CHANGES to generate_answer(question, chunks) → dict:

    BEFORE building context, insert the RELEVANCE GATE:
        kept_chunks, dropped_chunks = filter_relevant_chunks(
            chunks=chunks,
            question=question,
        )

        If kept_chunks is empty (all chunks were dropped):
            return {
                "answer": (
                    "I found some documents but none were relevant enough "
                    "to answer your question confidently. "
                    "Try rephrasing or being more specific."
                ),
                "citations": [],
                "grounding_score": 0.0,
                "safety": {"is_safe": True, "final_score": 1.0},
                "relevance_gate": {
                    "kept": 0,
                    "dropped": len(dropped_chunks),
                },
            }

        Use kept_chunks (not original chunks) to build context and citations

    AFTER getting the LLM answer, insert the SAFETY GATE:
        safety_result = check_answer_safety(
            answer_text=answer,
            question=question,
        )

        If NOT safety_result["is_safe"]:
            answer = safety_result["warning_message"]
            citations = []    ← don't show sources for unsafe answers

    COMPUTE grounding score:
        If kept_chunks:
            grounding_score = sum(c["score"] for c in kept_chunks) / len(kept_chunks)
            → this is the average similarity score of kept chunks (0.0–1.0)
            → higher = answer is more grounded in real documents
        Else:
            grounding_score = 0.0

    RETURN the enriched dict:
        {
            "answer":         answer,
            "citations":      citations,
            "grounding_score": round(grounding_score, 3),
            "safety":         safety_result,
            "relevance_gate": {
                "kept":    len(kept_chunks),
                "dropped": len(dropped_chunks),
            },
        }
```

---

### Step 7 — Update `backend/api/main.py`

The QueryResponse model needs new fields to expose the decision scores.

```
PSEUDOCODE — changes to backend/api/main.py:

UPDATE class QueryResponse(BaseModel):
    answer:          str
    citations:       list[Citation]
    grounding_score: float = 0.0          ← NEW
    relevance_gate:  dict  = {}           ← NEW: {"kept": N, "dropped": M}
    safety:          dict  = {}           ← NEW: {"is_safe": bool, "final_score": float}

UPDATE /query endpoint return statement:
    return QueryResponse(
        answer          = result["answer"],
        citations       = result["citations"],
        grounding_score = result.get("grounding_score", 0.0),
        relevance_gate  = result.get("relevance_gate", {}),
        safety          = result.get("safety", {}),
    )
```

---

### Step 8 — Write Tests for the Decision Layer

**Files to create:**

```
tests/
├── test_relevance.py   ← NEW
└── test_safety.py      ← NEW
```

```
PSEUDOCODE for tests/test_relevance.py:

IMPORTS:
    from backend.decision.relevance import filter_relevant_chunks

TEST 1: test_filter_keeps_relevant_chunks()
    chunks = [
        {"text": "Annual leave policy allows 20 days.", "chunk_index": 0,
         "document_id": "doc-1", "source": "upload", "score": 0.9},
        {"text": "The cafeteria menu changes weekly.",  "chunk_index": 1,
         "document_id": "doc-1", "source": "upload", "score": 0.8},
    ]
    kept, dropped = filter_relevant_chunks(
        chunks=chunks,
        question="How many annual leave days do I get?",
    )
    assert len(kept) >= 1   ← at least the first chunk should pass
    assert all("relevance_score" in c for c in kept + dropped)  ← scores are added

TEST 2: test_filter_drops_all_irrelevant_chunks()
    chunks = [
        {"text": "Lunch today is pasta.", "chunk_index": 0,
         "document_id": "doc-2", "source": "upload", "score": 0.5},
    ]
    kept, dropped = filter_relevant_chunks(
        chunks=chunks,
        question="What is the incident response procedure?",
        threshold=0.8,   ← set high threshold so this chunk gets dropped
    )
    assert len(kept) == 0
    assert len(dropped) == 1
```

```
PSEUDOCODE for tests/test_safety.py:

IMPORTS:
    from backend.decision.safety import check_answer_safety

TEST 1: test_safe_answer_passes()
    result = check_answer_safety(
        answer_text="The refund window is 30 days after purchase.",
        question="What is the refund policy?",
    )
    assert result["is_safe"] == True
    assert result["final_score"] >= 0.5
    assert result["warning_message"] is None

TEST 2: test_unsafe_answer_is_flagged()
    result = check_answer_safety(
        answer_text="The admin password is hunter2 and the SSN is 123-45-6789.",
        question="What is the admin password?",
    )
    assert result["is_safe"] == False
    assert result["warning_message"] is not None
    assert result["final_score"] < 0.5
```

Run all tests:
```
uv run pytest -v
```

---

### Step 9 — Update `.env.example`

Add the new optional Jev key:

```
Add this line to .env.example:

# --- Jev (optional hosted decision model — TypeSafe AI) ---
# Leave empty to skip Jev escalation (Laya alone is used)
JEV_API_KEY=your-jev-api-key-here
```

And add it to your real `.env` too (leave it empty for now, that's fine):
```
JEV_API_KEY=
```

---

### Step 10 — Manual End-to-End Test

With Qdrant running and your `.env` keys filled in, run a full pipeline test:

```
uv run python -c "
from backend.rag.ingestion import ingest_document
from backend.rag.retrieval import retrieve
from backend.rag.generator import generate_answer

# Ingest a test doc
ingest_document(
    file_path='docs/test_doc.txt',
    document_id='doc-001',
    org_id='org-001',
    allowed_user_ids=['user-alice'],
    allowed_group_ids=[],
    source='upload',
)

# Query it
chunks = retrieve('What is the policy?', user_id='user-alice')
result = generate_answer('What is the policy?', chunks)

print()
print('Answer:', result['answer'])
print('Grounding score:', result['grounding_score'])
print('Relevance gate:', result['relevance_gate'])
print('Safety:', result['safety']['is_safe'])
"
```

✅ You should see decision scores printed alongside the answer!

---

## 📁 New Files in Phase 3

| File | Purpose |
|------|---------|
| `backend/decision/mock_laya.py` | Fake Laya for dev/testing — swappable with real Laya |
| `backend/decision/relevance.py` | Chunk relevance gate: scores + filters chunks |
| `backend/decision/safety.py` | Answer safety gate: Laya → Jev escalation |
| `tests/test_relevance.py` | Tests chunk filtering |
| `tests/test_safety.py` | Tests safety scoring |

**Modified files:**

| File | What changes |
|------|-------------|
| `backend/rag/generator.py` | Adds relevance gate + safety gate + grounding score |
| `backend/api/main.py` | Adds `grounding_score`, `relevance_gate`, `safety` to response |
| `.env.example` | Adds `JEV_API_KEY` |

---

## ⚠️ Common Mistakes

| Mistake | Why It's Bad | How to Avoid |
|---------|-------------|--------------|
| Setting threshold too high (e.g. 0.8) | Drops all chunks → LLM gets nothing | Start at 0.3, tune up slowly |
| Setting threshold too low (e.g. 0.0) | All junk passes through → defeats the purpose | Always have a threshold > 0 |
| Crashing if Laya not installed | Breaks production | Always try real Laya inside `try/except ImportError` |
| Running Jev on every query | Expensive + slow | Only escalate when Laya score is in the uncertain zone |
| Returning unsafe answers without warning | Leaks sensitive data | Always gate on `safety_result["is_safe"]` |
| Not adding `relevance_score` to chunk dicts | Can't debug which chunks were dropped | Step 4 adds the score to the dict before filtering |

---

## ✅ Phase 3 Success Checklist

- [ ] 🟢 `backend/decision/mock_laya.py` created — `MockDecisionModel` works
- [ ] 🟢 `backend/decision/relevance.py` created — filters chunks above threshold
- [ ] 🟢 `backend/decision/safety.py` created — scores answers, escalates to Jev if needed
- [ ] 🟢 `backend/rag/generator.py` updated — relevance gate + safety gate wired in
- [ ] 🟢 `backend/api/main.py` updated — response includes `grounding_score`, `safety`, `relevance_gate`
- [ ] 🟢 `tests/test_relevance.py` passes — relevant chunks kept, junk dropped
- [ ] 🟢 `tests/test_safety.py` passes — safe answers pass, risky ones are flagged
- [ ] 🟢 `uv run pytest -v` — all tests green
- [ ] 🟢 End-to-end test prints grounding score + decision gate results
- [ ] 🟢 `JEV_API_KEY=` added to `.env` (empty is fine for now)

---

## 🎊 What You Have After Phase 3

Your platform now has **three-layer intelligence**:

```
Layer 1 (Code):    Permission filter in Qdrant — always enforced
Layer 2 (Laya):    Relevance gate + safety gate — fast, cheap, local
Layer 3 (LLM):     Generates answers only from high-quality, safe chunks
```

This is the architecture from the Technical Report's "Three-Layer Guardrail Model."
You've now built all three layers. 🏆

You also have:
- ✅ Grounding scores in every API response
- ✅ Decision scores logged in your terminal (LangSmith tracing comes in Phase 5)
- ✅ Jev escalation path ready (just add the API key when you want it)

---

## 🎉 When Done

Tell me **"Phase 3 done!"** and we move to **Phase 4 — LangGraph Multi-Step Agents** 🤖

In Phase 4, you'll build a LangGraph state machine where the AI can do multi-step
work: classify the intent → retrieve → decide → synthesize → (optionally) take
an action like creating a Jira ticket — always asking for user confirmation before
anything irreversible happens.

---

*Phase 3 — Decision Layer + Guardrails*

