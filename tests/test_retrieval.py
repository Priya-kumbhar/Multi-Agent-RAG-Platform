import uuid
import pytest
from backend.rag.ingestion import ingest_document
from backend.rag.retrieval import retrieve


@pytest.fixture
def test_document(tmp_path):
    document_id=str(uuid.uuid4())
    file_path=tmp_path / "test_policy.txt"

    file_path.write_text(
        "TESTPOLICY2026: Employees can apply for annual leave.",
        encoding="utf-8",
        )
    return {
        "file_path":str(file_path),
        "document_id":document_id,
        "org_id":f"test-org-{uuid.uuid4()}",
        "question":"What is TESTPOLICY2026?",
        }

def ingest_test_document(
    document,
    allowed_user_ids=None,
    allowed_group_ids=None,
):
    return ingest_document(
        file_path=document["file_path"],
        document_id=document["document_id"],
        org_id=document["org_id"],
        allowed_user_ids=allowed_user_ids or [],
        allowed_group_ids=allowed_group_ids or [],
         source="test",
         )


def test_retrieval_returns_results_for_allowed_user(test_document):
    ingest_test_document(
        test_document,
        allowed_user_ids=["test-user-1"],
    )
    results = retrieve(
        question=test_document["question"],
        user_id="test-user-1",
        group_ids=[],
    )
    assert len(results)>0


def test_retrieval_blocks_unauthorized_user(test_document):
    ingest_test_document(
        test_document,
        allowed_user_ids=["test-user-1"],
    )
    results = retrieve(
        question=test_document["question"],
        user_id="test-user-unknown",
        group_ids=[],
    )
    assert len(results)==0


def test_retrieval_with_group_access(test_document):
    ingest_test_document(
        test_document,
        allowed_group_ids=["group-hr"],
)
    results = retrieve(
        question=test_document["question"],
        user_id="any-user",
        group_ids=["group-hr"],
)

    assert len(results)>0