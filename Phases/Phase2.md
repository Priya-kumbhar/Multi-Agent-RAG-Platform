# 🗄️ Phase 2 — Permission-Aware RAG Engine

> **Stop after this phase and tell me "Phase 2 done!" when finished!**

---

## 🎯 Goal

Build the **core RAG engine** — the heart of your whole platform.

By the end of this phase, your system can:

| What it does | How |
|-------------|-----|
| **Store documents** with permission tags | Qdrant + PostgreSQL |
| **Search only allowed documents** | Permission filter applied inside Qdrant |
| **Answer questions with citations** | LLM reads retrieved chunks + cites sources |
| **Expose it all as an API** | FastAPI `/query` and `/ingest` endpoints |

```
User sends: { "question": "What is our refund policy?", "user_id": "user_42" }
        ↓
[Retrieval]  →  Qdrant filter: only chunks where user_42 is in allowed_user_ids
        ↓
[Generator]  →  LLM reads top-5 chunks → writes grounded answer + cites sources
        ↓
[FastAPI]    →  Returns { "answer": "...", "citations": [...] }
```

```
User A asks about HR docs  →  sees HR docs  ✅
User B (no HR access) asks →  gets "No relevant documents found"  ✅
```

---

## 🤔 Why This Phase Matters

Right now your project is just an empty folder structure.

Phase 2 builds the **single most important feature** of the entire platform:
**permission-first retrieval**. Everything else — guardrails, agents, evaluation —
sits on top of this engine. If this works correctly, the rest is additive.

This is also the feature that makes enterprises pay for RAG systems.
A regular chatbot ignores permissions. Yours won't.

---

## 🧠 Core Concepts Before You Start

### What is RAG?

RAG = **Retrieval-Augmented Generation**. Instead of letting the LLM guess from memory:

```
WITHOUT RAG:
    User asks → LLM guesses → hallucinations, outdated info ❌

WITH RAG:
    User asks → search your documents → give real excerpts to LLM → grounded answer ✅
```

### What is a Chunk?

A 10-page PDF is too long to send to the LLM at once. You split it into small
pieces called **chunks** (one paragraph each, ~500 words). Each chunk is stored
separately in Qdrant with its own permission tags.

### What is an Embedding?

An embedding turns text into a list of numbers (e.g., 1536 numbers for OpenAI).
Similar-meaning sentences get similar numbers — so Qdrant can find chunks that
*mean* the same thing as your question, even without matching exact words.

```
"Our refund window is 30 days"   →  [0.12, -0.45, 0.88, ...]
"How long can I return a product?" → [0.13, -0.44, 0.87, ...]
                                      ↑ very similar numbers → matched! ✅
```

### What is a Permission Filter?

When you search Qdrant, you attach a **filter** alongside the vector search:

```
Filter condition:
    user_42 must be IN the chunk's "allowed_user_ids" list
    OR  one of user_42's groups must be IN "allowed_group_ids"

Qdrant applies this filter BEFORE returning any results.
The LLM never even sees the forbidden chunks.
```

---

## 🪜 Step-by-Step Instructions

---

### Step 1 — Create Your `.env` File

Copy `.env.example` to a new file called `.env` and fill in your real API keys.

```
cp .env.example .env
```

Open `.env` and replace every placeholder with your real values:
- Your OpenAI API key
- Your LangSmith API key
- A password you choose for PostgreSQL

> ⚠️ `.env` is already in your `.gitignore`. Never commit it.
> ✅ `.env.example` (with fake values) IS safe to commit — it already is.

Verify your `.env` is being ignored:
```
git status
```
You must NOT see `.env` in the output.

---

### Step 2 — Install Your Phase 2 Packages

Add all the packages you'll need. Do this one group at a time so you understand
what each one does:

```
uv add fastapi uvicorn
uv add openai
uv add qdrant-client
uv add sqlalchemy asyncpg psycopg2-binary
uv add langchain-text-splitters
uv add pypdf
uv add python-dotenv
uv add --dev pytest pytest-asyncio httpx
```

Verify everything installed:
```
uv run python -c "import fastapi, openai, qdrant_client, sqlalchemy; print('All packages OK')"
```

---

### Step 3 — Start Your Three Databases with Docker

Create the Docker Compose file that starts all three services at once.

**File to create:** `infra/docker-compose.yml`

```
PSEUDOCODE for infra/docker-compose.yml:

services:

  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB:       (read from .env → POSTGRES_DB)
      POSTGRES_USER:     (read from .env → POSTGRES_USER)
      POSTGRES_PASSWORD: (read from .env → POSTGRES_PASSWORD)
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  qdrant_data:
  redis_data:
```

Start all three services:
```
cd infra
docker compose up -d
cd ..
```

Verify all three are running:
```
docker ps
```

Open Qdrant dashboard in your browser:
```
http://localhost:6333/dashboard
```

✅ You should see the Qdrant web UI — that means Qdrant is alive.

> ⚠️ **Common mistake:** Running `docker compose up` from the project root instead
> of the `infra/` folder. The `docker-compose.yml` is inside `infra/` — you must
> be in that folder when you run the command.

---

### Step 4 — Create the Database Connection Helper

**File to create:** `backend/db/connection.py`

```
PSEUDOCODE for backend/db/connection.py:

IMPORTS:
    os
    load_dotenv from dotenv
    create_engine, text from sqlalchemy
    sessionmaker from sqlalchemy.orm

LOAD .env:
    load_dotenv()

BUILD the connection URL from environment variables:
    DB_URL = (
        "postgresql://"
        + POSTGRES_USER + ":"
        + POSTGRES_PASSWORD + "@"
        + POSTGRES_HOST + ":"
        + POSTGRES_PORT + "/"
        + POSTGRES_DB
    )
    (read each piece from os.getenv())

CREATE engine:
    engine = create_engine(DB_URL)

CREATE session factory:
    SessionLocal = sessionmaker(bind=engine)

FUNCTION get_db():
    → creates one database session
    → yields it (so FastAPI can use it as a dependency)
    → closes it when the request finishes
    (look up "FastAPI database dependency" for the pattern)

FUNCTION test_connection():
    → opens a session
    → runs a simple SQL: SELECT 1
    → prints "Database connected ✅" if it works
    → prints the error if it fails
```

Test the connection:
```
uv run python -c "from backend.db.connection import test_connection; test_connection()"
```

---

### Step 5 — Define Your Database Tables

**File to create:** `backend/db/models.py`

```
PSEUDOCODE for backend/db/models.py:

IMPORTS:
    Column, String, DateTime, ForeignKey, Text, Enum from sqlalchemy
    declarative_base from sqlalchemy.orm
    datetime from datetime
    uuid from uuid

Base = declarative_base()

────────────────────────────────────
TABLE 1: Organization
────────────────────────────────────
class Organization(Base):
    __tablename__ = "organizations"

    id:         String (UUID, primary key, default = new uuid)
    name:       String (max 255, not null, unique)
    created_at: DateTime (default = now)

────────────────────────────────────
TABLE 2: User
────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id:          String (UUID, primary key, default = new uuid)
    org_id:      String (ForeignKey → organizations.id, not null)
    email:       String (max 255, not null, unique)
    role:        String (max 50, default = "member")
                 → allowed values: "admin", "member"
    created_at:  DateTime (default = now)

────────────────────────────────────
TABLE 3: Document
────────────────────────────────────
class Document(Base):
    __tablename__ = "documents"

    id:          String (UUID, primary key, default = new uuid)
    org_id:      String (ForeignKey → organizations.id, not null)
    title:       String (max 500, not null)
    file_type:   String (max 50)
                 → e.g. "txt", "pdf"
    source:      String (max 100)
                 → e.g. "upload", "google_drive", "slack"
    source_id:   String (max 255)
                 → the file's ID in its original system
    uploaded_by: String (ForeignKey → users.id)
    created_at:  DateTime (default = now)

────────────────────────────────────
TABLE 4: DocumentPermission
────────────────────────────────────
class DocumentPermission(Base):
    __tablename__ = "document_permissions"

    id:             String (UUID, primary key, default = new uuid)
    document_id:    String (ForeignKey → documents.id, not null)
    principal_type: String (max 20)
                    → "user" or "group"
    principal_id:   String (max 255, not null)
                    → user ID or group ID that has access
    permission:     String (max 20, default = "read")
                    → "read", "write", or "admin"

────────────────────────────────────
FUNCTION create_all_tables():
    → calls Base.metadata.create_all(bind=engine)
    → creates all tables in PostgreSQL if they don't exist yet
    → print "Tables created ✅"
```

Create the tables:
```
uv run python -c "from backend.db.models import create_all_tables; create_all_tables()"
```

Connect to PostgreSQL and verify the tables exist:
```
docker exec -it infra-postgres-1 psql -U rag_user -d rag_platform -c "\dt"
```

✅ You should see all 4 tables listed.

---

### Step 6 — Write the Document Ingestion Pipeline

This is the factory assembly line: raw file → chunks → embeddings → stored in Qdrant.

**File to create:** `backend/rag/ingestion.py`

```
PSEUDOCODE for backend/rag/ingestion.py:

IMPORTS:
    os, uuid
    load_dotenv from dotenv
    OpenAI from openai
    QdrantClient, models from qdrant_client
    RecursiveCharacterTextSplitter from langchain_text_splitters
    PdfReader from pypdf

CONSTANTS (read from .env):
    OPENAI_API_KEY
    QDRANT_HOST, QDRANT_PORT
    COLLECTION_NAME = "documents"
    EMBEDDING_MODEL = "text-embedding-3-small"
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50

CREATE clients:
    openai_client = OpenAI(api_key=OPENAI_API_KEY)
    qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

────────────────────────────────────────────────────
FUNCTION setup_collection():
────────────────────────────────────────────────────
Purpose: Create the Qdrant collection if it doesn't exist yet

Steps:
    1. Get list of existing collections from qdrant_client
    2. If COLLECTION_NAME is NOT already in the list:
       qdrant_client.create_collection(
           collection_name = COLLECTION_NAME,
           vectors_config  = VectorParams(
               size     = 1536,   ← text-embedding-3-small output size
               distance = Distance.COSINE
           )
       )
       print "Collection created ✅"
    3. Else: print "Collection already exists"

────────────────────────────────────────────────────
FUNCTION read_file(file_path: str) → str:
────────────────────────────────────────────────────
Purpose: Read a .txt or .pdf file and return its text

Steps:
    1. Check the file extension (os.path.splitext)
    2. If ".txt":
       open the file in read mode
       return file.read()
    3. If ".pdf":
       open with PdfReader(file_path)
       loop over all pages
       extract text from each page
       join all pages and return
    4. Else:
       raise ValueError("Unsupported file type. Use .txt or .pdf")

────────────────────────────────────────────────────
FUNCTION split_into_chunks(text: str) → list[str]:
────────────────────────────────────────────────────
Purpose: Break a long text into overlapping chunks

Steps:
    1. Create splitter:
       splitter = RecursiveCharacterTextSplitter(
           chunk_size    = CHUNK_SIZE,
           chunk_overlap = CHUNK_OVERLAP
       )
    2. chunks = splitter.split_text(text)
    3. return chunks

────────────────────────────────────────────────────
FUNCTION create_embeddings(chunks: list[str]) → list[list[float]]:
────────────────────────────────────────────────────
Purpose: Turn each chunk into a vector of numbers

Steps:
    1. Call OpenAI:
       response = openai_client.embeddings.create(
           model = EMBEDDING_MODEL,
           input = chunks
       )
    2. Extract vectors:
       return [item.embedding for item in response.data]

────────────────────────────────────────────────────
FUNCTION ingest_document(
    file_path: str,
    document_id: str,
    org_id: str,
    allowed_user_ids: list[str],
    allowed_group_ids: list[str],
    source: str = "upload"
) → int:
────────────────────────────────────────────────────
Purpose: Full pipeline — read → chunk → embed → store

Steps:
    1. setup_collection()   ← make sure collection exists

    2. text = read_file(file_path)

    3. chunks = split_into_chunks(text)

    4. embeddings = create_embeddings(chunks)

    5. Build Qdrant points — one per chunk:
       For each (index, chunk, embedding):
           point = PointStruct(
               id      = str(uuid4()),     ← unique ID for this chunk
               vector  = embedding,
               payload = {
                   "document_id":      document_id,
                   "org_id":           org_id,
                   "text":             chunk,
                   "chunk_index":      index,
                   "source":           source,
                   "allowed_user_ids": allowed_user_ids,
                   "allowed_group_ids": allowed_group_ids,
               }
           )
           add to points list

    6. Upload to Qdrant:
       qdrant_client.upsert(
           collection_name = COLLECTION_NAME,
           points          = points
       )

    7. print f"Ingested {len(chunks)} chunks ✅"
    8. return len(chunks)
```

Test ingestion with a sample text file:
```
uv run python -c "
from backend.rag.ingestion import ingest_document
ingest_document(
    file_path='docs/test_doc.txt',
    document_id='doc-001',
    org_id='org-001',
    allowed_user_ids=['user-alice'],
    allowed_group_ids=['group-hr'],
    source='upload'
)
"
```

Create a `docs/test_doc.txt` file first with a few paragraphs of dummy text.
Then open `http://localhost:6333/dashboard` and verify you can see chunks in
the `documents` collection. ✅

---

### Step 7 — Write the Permission-Aware Retrieval Function

**File to create:** `backend/rag/retrieval.py`

```
PSEUDOCODE for backend/rag/retrieval.py:

IMPORTS:
    os
    OpenAI from openai
    QdrantClient, models from qdrant_client
    load_dotenv from dotenv

CONSTANTS (from .env):
    COLLECTION_NAME = "documents"
    EMBEDDING_MODEL = "text-embedding-3-small"
    TOP_K = 5   ← return top 5 most relevant chunks

CREATE clients (same pattern as ingestion.py):
    openai_client = OpenAI(...)
    qdrant_client = QdrantClient(...)

────────────────────────────────────────────────────
FUNCTION embed_query(question: str) → list[float]:
────────────────────────────────────────────────────
Steps:
    1. Call openai_client.embeddings.create(
           model = EMBEDDING_MODEL,
           input = [question]
       )
    2. Return the first embedding: response.data[0].embedding

────────────────────────────────────────────────────
FUNCTION retrieve(
    question: str,
    user_id: str,
    group_ids: list[str] = []
) → list[dict]:
────────────────────────────────────────────────────
Purpose: Search Qdrant — only returning chunks this user can see

Steps:
    1. query_vector = embed_query(question)

    2. Build the permission filter:
       The filter uses "should" (OR logic):
         CONDITION A: "allowed_user_ids" contains this user_id
         CONDITION B: for each group in group_ids:
                      "allowed_group_ids" contains that group_id

       Filter structure (using qdrant_client.models):
           filter = Filter(
               should=[
                   FieldCondition(
                       key="allowed_user_ids",
                       match=MatchValue(value=user_id)
                   ),
                   ... one FieldCondition per group_id ...
               ]
           )

    3. Search Qdrant:
       results = qdrant_client.search(
           collection_name = COLLECTION_NAME,
           query_vector    = query_vector,
           query_filter    = filter,
           limit           = TOP_K,
           with_payload    = True
       )

    4. Format results into a clean list:
       For each result in results:
           append {
               "text":        result.payload["text"],
               "document_id": result.payload["document_id"],
               "chunk_index": result.payload["chunk_index"],
               "source":      result.payload["source"],
               "score":       result.score     ← similarity score 0.0–1.0
           }

    5. return the formatted list
```

Test permission isolation:
```
uv run python -c "
from backend.rag.retrieval import retrieve

# User alice (has access)
chunks = retrieve('What is the refund policy?', user_id='user-alice')
print(f'Alice got {len(chunks)} chunks')

# User bob (no access)
chunks = retrieve('What is the refund policy?', user_id='user-bob')
print(f'Bob got {len(chunks)} chunks')  # should be 0
"
```

✅ Alice sees chunks. Bob sees zero. That's permission-first retrieval working!

---

### Step 8 — Write the Answer Generator

**File to create:** `backend/rag/generator.py`

```
PSEUDOCODE for backend/rag/generator.py:

IMPORTS:
    os
    OpenAI from openai
    load_dotenv from dotenv

CONSTANTS:
    CHAT_MODEL = "gpt-4o-mini"   ← cheap and fast, great for RAG
    MAX_CHUNKS = 5

CREATE client:
    openai_client = OpenAI(api_key=OPENAI_API_KEY)

────────────────────────────────────────────────────
FUNCTION build_context(chunks: list[dict]) → str:
────────────────────────────────────────────────────
Purpose: Format retrieved chunks into a readable context block

Steps:
    Build a string like this:
        "--- Document doc-001 (chunk 0) ---
         <chunk text here>

         --- Document doc-001 (chunk 1) ---
         <chunk text here>"

    For each chunk:
        add a header line: "--- Document {document_id} (chunk {chunk_index}) ---"
        add the chunk text
        add a blank line

    return the full string

────────────────────────────────────────────────────
FUNCTION generate_answer(
    question: str,
    chunks: list[dict]
) → dict:
────────────────────────────────────────────────────
Purpose: Call LLM with context → get grounded answer + citations

Steps:
    1. If chunks is empty:
       return {
           "answer": "I couldn't find any relevant documents for your question. "
                     "You may not have access to related content, or it hasn't "
                     "been ingested yet.",
           "citations": []
       }

    2. context = build_context(chunks[:MAX_CHUNKS])

    3. Build messages:
       system_message:
           "You are a helpful enterprise assistant.
            Answer the user's question using ONLY the provided context below.
            If the answer is not in the context, say 'I don't have that information.'
            Always be concise and factual.
            Never make up information not present in the context."

       user_message:
           "Context:\n"
           + context
           + "\n\nQuestion: "
           + question
           + "\n\nAnswer:"

    4. Call LLM:
       response = openai_client.chat.completions.create(
           model    = CHAT_MODEL,
           messages = [
               {"role": "system", "content": system_message},
               {"role": "user",   "content": user_message}
           ]
       )

    5. Build citations list:
       For each chunk in chunks[:MAX_CHUNKS]:
           citation = {
               "document_id": chunk["document_id"],
               "chunk_index": chunk["chunk_index"],
               "excerpt":     first 150 characters of chunk["text"] + "...",
               "score":       chunk["score"]
           }

    6. return {
           "answer":    response.choices[0].message.content,
           "citations": citations list
       }
```

---

### Step 9 — Build the FastAPI Endpoints

**File to create:** `backend/api/main.py`

```
PSEUDOCODE for backend/api/main.py:

IMPORTS:
    FastAPI, UploadFile, File, HTTPException from fastapi
    BaseModel from pydantic
    load_dotenv from dotenv
    retrieve from backend.rag.retrieval
    generate_answer from backend.rag.generator
    ingest_document from backend.rag.ingestion
    os, uuid, shutil

app = FastAPI(
    title       = "Enterprise RAG Platform",
    description = "Permission-aware RAG API",
    version     = "0.1.0"
)

────────────────────────────────────────────────────
PYDANTIC MODELS (data shapes for requests/responses):
────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    question: str
    user_id:  str
    group_ids: list[str] = []   ← optional, defaults to empty list

class Citation(BaseModel):
    document_id: str
    chunk_index: int
    excerpt:     str
    score:       float

class QueryResponse(BaseModel):
    answer:    str
    citations: list[Citation]

────────────────────────────────────────────────────
ENDPOINT 1: GET /health
────────────────────────────────────────────────────
Purpose: Proves the server is alive

Returns:
    {"status": "ok", "service": "Enterprise RAG Platform"}

────────────────────────────────────────────────────
ENDPOINT 2: POST /query
────────────────────────────────────────────────────
Purpose: Ask a question → get grounded answer + citations

Input:  QueryRequest (question, user_id, group_ids)
Output: QueryResponse (answer, citations)

Steps:
    1. Validate: question must not be empty
       If empty: raise HTTPException(400, "Question cannot be empty")

    2. chunks = retrieve(
           question  = request.question,
           user_id   = request.user_id,
           group_ids = request.group_ids
       )

    3. result = generate_answer(
           question = request.question,
           chunks   = chunks
       )

    4. Return QueryResponse(
           answer    = result["answer"],
           citations = result["citations"]
       )

    Wrap in try/except → if anything fails:
        raise HTTPException(500, detail=str(error))

────────────────────────────────────────────────────
ENDPOINT 3: POST /ingest
────────────────────────────────────────────────────
Purpose: Upload a document and make it searchable

Input:
    file:             UploadFile (the actual file)
    user_id:          str (Form field)
    org_id:           str (Form field)
    allowed_user_ids: str (Form field, comma-separated)
    allowed_group_ids: str (Form field, comma-separated, optional)

Steps:
    1. Save the uploaded file to a temp path:
       temp_path = f"docs/temp_{uuid4()}_{file.filename}"
       open temp_path in write-binary mode
       shutil.copyfileobj(file.file, temp file)

    2. Parse allowed_user_ids → split by comma → strip whitespace
       Parse allowed_group_ids → same (handle empty string → empty list)

    3. document_id = str(uuid4())

    4. chunk_count = ingest_document(
           file_path         = temp_path,
           document_id       = document_id,
           org_id            = org_id,
           allowed_user_ids  = user_ids list,
           allowed_group_ids = group_ids list,
           source            = "upload"
       )

    5. Delete the temp file (os.remove)

    6. Return:
       {
           "message":     "Document ingested successfully",
           "document_id": document_id,
           "chunks":      chunk_count
       }

    Wrap in try/except → if anything fails, delete temp file, raise 500
```

Run the server:
```
uv run uvicorn backend.api.main:app --reload --port 8000
```

Open the auto-generated Swagger docs:
```
http://localhost:8000/docs
```

✅ You should see all three endpoints listed and testable from the browser!

---

### Step 10 — Write Tests

**Files to create in `tests/`:**

```
PSEUDOCODE for tests/test_retrieval.py:

IMPORTS:
    pytest
    retrieve from backend.rag.retrieval
    ingest_document from backend.rag.ingestion

TEST 1: test_retrieval_returns_results_for_allowed_user()
    1. Ingest a temp document with allowed_user_ids=["test-user-1"]
    2. Call retrieve("test question", user_id="test-user-1")
    3. Assert: len(results) > 0

TEST 2: test_retrieval_blocks_unauthorized_user()
    1. (Same ingested doc — still accessible to test-user-1 only)
    2. Call retrieve("test question", user_id="test-user-unknown")
    3. Assert: len(results) == 0   ← permission filter works!

TEST 3: test_retrieval_with_group_access()
    1. Ingest a temp document with allowed_group_ids=["group-hr"]
    2. Call retrieve("test question",
                     user_id="any-user",
                     group_ids=["group-hr"])
    3. Assert: len(results) > 0
```

```
PSEUDOCODE for tests/test_api.py:

IMPORTS:
    pytest
    TestClient from starlette.testclient
    app from backend.api.main

client = TestClient(app)

TEST 1: test_health_endpoint()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

TEST 2: test_query_endpoint_empty_question()
    response = client.post("/query", json={
        "question": "",
        "user_id": "user-1"
    })
    assert response.status_code == 400   ← should reject empty questions

TEST 3: test_query_returns_answer_and_citations()
    response = client.post("/query", json={
        "question": "What is the refund policy?",
        "user_id": "user-alice"
    })
    assert response.status_code == 200
    body = response.json()
    assert "answer" in body
    assert "citations" in body
    assert isinstance(body["citations"], list)
```

Run all tests:
```
uv run pytest -v
```

---

### Step 11 — Ruff Check and Commit

```
uv run ruff check .
uv run ruff format .
git add .
git commit -m "Phase 2: Permission-aware RAG engine (PostgreSQL + Qdrant + FastAPI)"
git push
```

---

## 📁 New Files in Phase 2

| File | Purpose |
|------|---------|
| `infra/docker-compose.yml` | Starts PostgreSQL + Qdrant + Redis |
| `backend/db/connection.py` | PostgreSQL connection + session helper |
| `backend/db/models.py` | SQLAlchemy table definitions (4 tables) |
| `backend/rag/ingestion.py` | Read → chunk → embed → store in Qdrant |
| `backend/rag/retrieval.py` | Permission-filtered Qdrant vector search |
| `backend/rag/generator.py` | LLM answer generation with citations |
| `backend/api/main.py` | FastAPI app: `/health`, `/query`, `/ingest` |
| `tests/test_retrieval.py` | Tests permission isolation |
| `tests/test_api.py` | Tests all API endpoints |
| `docs/test_doc.txt` | A dummy document to test ingestion |

---

## ⚠️ Common Mistakes

| Mistake | Why It's Bad | How to Avoid |
|---------|-------------|--------------|
| Running `pip install` instead of `uv add` | Breaks the managed environment | Always use `uv add package-name` |
| Forgetting to create `.env` from `.env.example` | Docker and Python silently use empty values | Do Step 1 before anything else |
| Starting Docker from the wrong folder | Docker can't find `docker-compose.yml` | Always `cd infra` first |
| Not calling `setup_collection()` before `upsert` | Qdrant throws "collection not found" error | Call it at the start of `ingest_document()` |
| Hardcoding `user_id` in permission filter | Every user sees everything | Always pass `user_id` as a function parameter |
| Sending ALL chunks to the LLM | Hits token limits, wastes money | Use only top 5 chunks (`[:MAX_CHUNKS]`) |
| Not testing with two different users | Can't tell if permission filter really works | Always test with one allowed + one denied user |
| Running `python backend/api/main.py` directly | Relative imports break | Always use `uv run uvicorn backend.api.main:app` |

---

## ✅ Phase 2 Success Checklist

**Databases:**
- [ ] 🟢 `docker ps` shows PostgreSQL, Qdrant, and Redis all running
- [ ] 🟢 Qdrant dashboard loads at `http://localhost:6333/dashboard`
- [ ] 🟢 All 4 PostgreSQL tables exist (verified with `\dt` inside container)

**Ingestion:**
- [ ] 🟢 `docs/test_doc.txt` is ingested without errors
- [ ] 🟢 Qdrant dashboard shows chunks in the `documents` collection
- [ ] 🟢 Each chunk payload includes `allowed_user_ids` and `org_id`

**Retrieval (permission isolation):**
- [ ] 🟢 Allowed user gets chunks back ✅
- [ ] 🟢 Unauthorized user gets zero chunks ✅

**API:**
- [ ] 🟢 FastAPI Swagger UI loads at `http://localhost:8000/docs`
- [ ] 🟢 `GET /health` returns `{"status": "ok"}`
- [ ] 🟢 `POST /ingest` successfully ingests a test file
- [ ] 🟢 `POST /query` returns an answer + citations list

**Tests:**
- [ ] 🟢 `uv run pytest -v` — all tests pass
- [ ] 🟢 At least one test confirms permission isolation

**Project hygiene:**
- [ ] 🟢 All packages added via `uv add` — `pyproject.toml` is updated
- [ ] 🟢 `uv run ruff check .` — zero errors
- [ ] 🟢 `.env` is NOT in `git status` output
- [ ] 🟢 `git commit + push` done with a clear message

---

## 🎊 What You Have After Phase 2

Your platform now has a **real, working RAG engine** — the same core technology
that powers enterprise AI search at companies like Notion, Glean, and Microsoft Copilot.

You built:
- ✅ A permission-first document store (Qdrant + PostgreSQL)
- ✅ An ingestion pipeline that reads, chunks, embeds, and stores documents
- ✅ A retrieval function that filters by user permissions BEFORE returning results
- ✅ A grounded answer generator that cites its sources
- ✅ A FastAPI backend with `/health`, `/ingest`, and `/query` endpoints

---

## 🎉 When Done

Tell me **"Phase 2 done!"** and we move to **Phase 3 — Decision Layer + Guardrails** 🛡️

In Phase 3 you will install **Laya** (a fast local decision model) and wire it into
your pipeline. After retrieval, Laya asks: *"Is this chunk actually relevant?"*
Junk chunks get filtered out BEFORE the LLM sees them. Before the final answer,
Laya asks: *"Is this response safe and in-scope?"* Your logs will show decision
scores for every single query.

---

*Phase 2 — Permission-Aware RAG Engine*
