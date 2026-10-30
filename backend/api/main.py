import os
import uuid
import shutil

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from pydantic import BaseModel,Field
from dotenv import load_dotenv

from backend.rag.retrieval import retrieve
from backend.rag.generator import generate_answer
from backend.rag.ingestion import ingest_document

load_dotenv()

app=FastAPI(
    title="Enterprise RAG Platform",
    description="Permission-aware RAG API",
    version="0.1.0",
)


class QueryRequest(BaseModel):
    question:str
    user_id:str
    group_ids:list[str]=[]


class Citation(BaseModel):
    document_id:str
    chunk_index:int
    excerpt:str
    score:float


class QueryResponse(BaseModel):
    answer:str
    citations:list[Citation]
    grounding_score:float=0.0
    relevance_gate:dict=Field(default_factory=dict)
    safety:dict=Field(default_factory=dict)

@app.get("/health")
def health_check():
    return {
        "status":"ok",
        "service":"Enterprise RAG Platform",
    }


@app.post("/query", response_model=QueryResponse)
def query_rag(request:QueryRequest):
    try:
        question=request.question.strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty",
            )

        chunks=retrieve(
            question=question,
            user_id=request.user_id,
            group_ids=request.group_ids,
        )

        result=generate_answer(
            question=question,
            chunks=chunks,
        )
        return QueryResponse(
    answer=result["answer"],
    citations=result["citations"],
    grounding_score=result.get("grounding_score", 0.0),
    relevance_gate=result.get("relevance_gate", {}),
    safety=result.get("safety", {}),
)

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Failed to process the question",
        ) from error


@app.post("/ingest")
def ingest(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    org_id: str = Form(...),
    allowed_user_ids: str = Form(...),
    allowed_group_ids: str = Form(""),
):
    temp_path = None

    try:
        os.makedirs("docs", exist_ok=True)

        safe_filename = os.path.basename(file.filename or "upload")
        temp_path = os.path.join(
            "docs",
            f"temp_{uuid.uuid4()}_{safe_filename}",
        )
        with open(temp_path, "wb") as temp_file:
            shutil.copyfileobj(file.file, temp_file)

        user_ids=[
            item.strip()
            for item in allowed_user_ids.split(",")
            if item.strip()
        ]
        group_ids=[
            item.strip()
            for item in allowed_group_ids.split(",")
            if item.strip()
        ]

        document_id=str(uuid.uuid4())

        chunk_count=ingest_document(
            file_path=temp_path,
            document_id=document_id,
            org_id=org_id,
            allowed_user_ids=user_ids,
            allowed_group_ids=group_ids,
            source="upload",
        )

        return {
            "message":"Document ingested successfully",
            "document_id":document_id,
            "chunks":chunk_count,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed",
        ) from error

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
