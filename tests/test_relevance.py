from backend.decision.relevance import filter_relevant_chunks

def test_filter_keeps_relevant_chunks():
    chunks = [{
            "text":"Annual leave policy allows 20 days.",
            "chunk_index":0,
            "document_id":"doc-1",
            "source":"upload",
            "score":0.9,
            },
            {
            "text":"The cafeteria menu changes weekly.",
            "chunk_index":1,
            "document_id":"doc-1",
            "source":"upload",
            "score":0.8,
        },
        ]
    kept, dropped=filter_relevant_chunks(
        chunks=chunks,
        question="How many annual leave days do I get?",
    )

    assert len(kept)>=1
    assert all(
        "relevance_score" in chunk
        for chunk in kept + dropped
    )

def test_filter_drops_all_irrelevant_chunks():
    chunks = [{
            "text":"Lunch today is pasta.",
            "chunk_index":0,
            "document_id":"doc-2",
            "source":"upload",
            "score":0.5,
            },
    ]

    kept,dropped=filter_relevant_chunks(chunks=chunks,question="What is the incident response procedure?",threshold=0.8,
    )
    assert len(kept)==0
    assert len(dropped)==1
