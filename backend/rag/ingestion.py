import os
import uuid
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from langchain_text_splitters import RecursiveCharacterTextSplitter  # fixed typo
from pypdf import PdfReader  # fixed casing
from qdrant_client import QdrantClient, models
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# --- Config from .env ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")  # fixed QUDRANT typo
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))   # fixed QUDRANT typo

if not GEMINI_API_KEY:
    raise ValueError("Add GEMINI_API_KEY to your .env file")

# --- Clients ---
# Using Google's free text-embedding-004 instead of paid OpenAI embeddings
embedder = GoogleGenerativeAIEmbeddings(
    model="models/text-embedding-004",
    google_api_key=GEMINI_API_KEY,
)
qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# --- Constants ---
COLLECTION_NAME = "documents"   # fixed: was "document" (singular)
EMBEDDING_DIM = 768             # text-embedding-004 outputs 768 dimensions


def setup_collection() -> None:
    """Create the Qdrant collection if it doesn't exist yet."""
    if not qdrant_client.collection_exists(COLLECTION_NAME):
        qdrant_client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=EMBEDDING_DIM,
                distance=models.Distance.COSINE,
            ),
        )
        print("Qdrant collection created ✅")
    else:
        print("Qdrant collection already exists")


def read_file(file_path: str) -> str:
    """Read a .txt or .pdf file and return its full text."""
    path = Path(file_path)
    if path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    raise ValueError(f"Unsupported file type '{path.suffix}'. Use .txt or .pdf")
    # fixed: raise was unreachable before (was after return inside if block)


def ingest_document(
    file_path: str,
    document_id: str,
    org_id: str,
    allowed_user_ids: list[str],
    allowed_group_ids: list[str],
    source: str = "upload",
) -> int:
    """Full pipeline: read → chunk → embed → store in Qdrant."""
    setup_collection()

    text = read_file(file_path)  # fixed: was calling read_document() which didn't exist
    if not text.strip():
        print("No text found in document")
        return 0

    splitter = RecursiveCharacterTextSplitter(  # fixed typo in class name
        chunk_size=500,
        chunk_overlap=50,
    )
    chunks = splitter.split_text(text)

    if not chunks:
        print("No chunks produced from document")
        return 0

    # Free Gemini embeddings — returns list[list[float]]
    embeddings = embedder.embed_documents(chunks)
    # fixed: was openai_client.embedding.create() — wrong client + missing 's'

    points = []
    for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        points.append(
            models.PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "document_id": document_id,
                    "org_id": org_id,
                    "text": chunk,
                    "chunk_index": index,
                    "source": source,
                    "allowed_user_ids": allowed_user_ids,
                    "allowed_group_ids": allowed_group_ids,
                },
            )
        )

    qdrant_client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"Successfully ingested {len(chunks)} chunks ✅")
    return len(chunks)
