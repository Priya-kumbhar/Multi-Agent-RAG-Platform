import os
from dotenv import load_dotenv

load_dotenv()

from qdrant_client import QdrantClient, models
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# --- Config from .env ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")  # fixed QUDRANT typo
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))   # fixed QUDRANT typo

if not GEMINI_API_KEY:
    raise ValueError("Add GEMINI_API_KEY to your .env file")

# --- Clients ---
embedder = GoogleGenerativeAIEmbeddings(
    model="models/text-embedding-004",
    google_api_key=GEMINI_API_KEY,
)
qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
# fixed: was named qudrant_client (typo) but then called as qdrant_client

# --- Constants ---
COLLECTION_NAME = "documents"
TOP_K = 5


def embed_query(question: str) -> list[float]:
    """Embed a single question string using Gemini."""
    return embedder.embed_query(question)
    # fixed: was openai_client.embedding.create() — wrong client, missing 's'


def retrieve(
    question: str,
    user_id: str,
    group_ids: list[str] | None = None,
) -> list[dict]:
    """Search Qdrant — only returning chunks this user is allowed to see."""
    if group_ids is None:
        group_ids = []

    query_vector = embed_query(question)

    # Build permission conditions (OR logic — user OR any of their groups)
    permission_conditions: list[models.FieldCondition] = [
        models.FieldCondition(
            key="allowed_user_ids",
            match=models.MatchValue(value=user_id),
        )
    ]
    for group_id in group_ids:
        permission_conditions.append(
            models.FieldCondition(
                key="allowed_group_ids",
                match=models.MatchValue(value=group_id),
            )
        )

    # fixed: removed hardcoded "REPLACE_WITH_ORG_ID" in must clause —
    # org scoping is enforced via user/group permissions instead
    permission_filter = models.Filter(should=permission_conditions)

    results = qdrant_client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=permission_filter,  # fixed: was passing 'filter' (shadows built-in)
        limit=TOP_K,
        with_payload=True,
    ).points

    formatted_results = []
    for result in results:
        payload = result.payload or {}
        formatted_results.append(
            {
                "text": payload.get("text", ""),
                "document_id": payload.get("document_id", ""),
                "chunk_index": payload.get("chunk_index", 0),
                "source": payload.get("source", ""),
                "score": result.score,
            }
        )

    return formatted_results
