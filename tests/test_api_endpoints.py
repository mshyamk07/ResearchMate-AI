import json
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_summarize_endpoint(monkeypatch):
    # Mock ChromaService.get_paper
    from backend.database import chroma_service
    from backend.services import retrieval_service, llm_service, embedding_service

    monkeypatch.setattr(chroma_service.ChromaService, "get_paper", lambda pid: {"paper_id": pid, "title": "Test Paper", "author": "Author X", "chunks": 2})

    # Mock retrieval prepare_results to return formatted excerpts
    formatted = [
        {"content": "Abstract content...", "paper": "Test Paper", "author": "Author X", "paper_id": "p1", "page_number": 1, "chunk_number": 0, "relevance_score": 95},
        {"content": "Introduction content...", "paper": "Test Paper", "author": "Author X", "paper_id": "p1", "page_number": 2, "chunk_number": 1, "relevance_score": 90},
    ]

    monkeypatch.setattr(retrieval_service.RetrievalService, "prepare_results", lambda *args, **kwargs: formatted)

    # Mock embedding and LLM to return a JSON string
    monkeypatch.setattr(embedding_service.EmbeddingService, "create_embeddings", lambda chunks: [[0.0]])
    # Mock ChromaService.search_within_paper to avoid real ChromaDB calls
    def fake_search_within_paper(paper_id, query_embedding=None, top_k=5, where=None):
        return {
            "documents": [[formatted[0]["content"], formatted[1]["content"]]],
            "metadatas": [[{}, {}]],
            "distances": [[0.1, 0.2]]
        }

    monkeypatch.setattr(chroma_service.ChromaService, "search_within_paper", fake_search_within_paper)

    expected_summary = {
        "research_problem": "Test problem",
        "objective": "Test objective",
        "dataset": "Not specified in the provided excerpts.",
        "methodology": "Test methodology",
        "models": "Test model",
        "results": "Test results",
        "limitations": "Test limitations",
        "future_work": "Test future work",
        "conclusion": "Test conclusion",
    }

    monkeypatch.setattr(llm_service.LLMService, "generate_answer", lambda *a, **k: json.dumps(expected_summary))

    response = client.post("/summarize/p1", json={"max_characters": 10000, "iterative": False})

    assert response.status_code == 200
    data = response.json()
    assert data["paper_id"] == "p1"
    assert isinstance(data["summary"], dict)
    assert data["summary"]["research_problem"] == "Test problem"


def test_compare_endpoint(monkeypatch):
    from backend.database import chroma_service
    from backend.services import retrieval_service, llm_service, embedding_service

    # Mock papers
    monkeypatch.setattr(chroma_service.ChromaService, "get_paper", lambda pid: {"paper_id": pid, "title": f"Title {pid}", "author": "A", "chunks": 3})

    # Mock retrieval prepare_results for both papers
    formatted_a = [{"content": "A methodology...", "paper": "A", "author": "A", "paper_id": "pA", "page_number": 1, "chunk_number": 0, "relevance_score": 92}]
    formatted_b = [{"content": "B methodology...", "paper": "B", "author": "B", "paper_id": "pB", "page_number": 1, "chunk_number": 0, "relevance_score": 89}]

    def prep(query, results, **kwargs):
        # return based on presence of 'A' or 'B' in query string or results
        return formatted_a if 'paperA' in str(results) or 'pA' in str(results) or 'paperA' in query else formatted_b

    monkeypatch.setattr(retrieval_service.RetrievalService, "prepare_results", lambda *a, **k: formatted_a if 'pA' in str(a[1]) or a[0].startswith('Compare') else formatted_b)

    monkeypatch.setattr(embedding_service.EmbeddingService, "create_embeddings", lambda chunks: [[0.0]])
    # Mock ChromaService.search_within_paper to return simple documents for pA/pB
    def fake_search(pid, embedding, top_k=20, where=None):
        if pid == 'pA' or pid == 'pA.pdf':
            return {"documents": [[formatted_a[0]["content"]]], "metadatas": [[{}]], "distances": [[0.1]]}
        return {"documents": [[formatted_b[0]["content"]]], "metadatas": [[{}]], "distances": [[0.2]]}

    monkeypatch.setattr(chroma_service.ChromaService, "search_within_paper", fake_search)
    compare_json = {
        "paper_1": {"Objective": "Obj A", "Dataset": "D A", "Methodology": "M A", "Models": "Model A", "Results": "R A", "Limitations": "L A", "Future_Work": "F A"},
        "paper_2": {"Objective": "Obj B", "Dataset": "D B", "Methodology": "M B", "Models": "Model B", "Results": "R B", "Limitations": "L B", "Future_Work": "F B"},
        "comparison": {"Objective": "A vs B", "Dataset": "...", "Methodology": "...", "Models": "...", "Results": "...", "Limitations": "...", "Future_Work": "..."}
    }

    monkeypatch.setattr(llm_service.LLMService, "generate_answer", lambda *a, **k: json.dumps(compare_json))

    resp = client.post("/compare/", json={"paper_id_1": "pA", "paper_id_2": "pB", "query": "Compare the papers"})
    assert resp.status_code == 200
    out = resp.json()
    assert "paper_1" in out
    assert out["paper_1"]["Objective"] == "Obj A"


def test_compare_endpoint_malformed_json_body(monkeypatch):
    from backend.database import chroma_service
    from backend.services import retrieval_service, llm_service, embedding_service

    monkeypatch.setattr(chroma_service.ChromaService, "get_paper", lambda pid: {"paper_id": pid, "title": f"Title {pid}", "author": "A", "chunks": 3})
    monkeypatch.setattr(retrieval_service.RetrievalService, "prepare_results", lambda *a, **k: [{"content": "A methodology...", "paper": "A", "author": "A", "paper_id": "pA", "page_number": 1, "chunk_number": 0, "relevance_score": 92}] if a[1]["documents"] else [])
    monkeypatch.setattr(embedding_service.EmbeddingService, "create_embeddings", lambda chunks: [[0.0]])
    monkeypatch.setattr(chroma_service.ChromaService, "search_within_paper", lambda pid, embedding, top_k=20: {"documents": [["A methodology..."]], "metadatas": [[{}]], "distances": [[0.1]]})
    compare_json = {
        "paper_1": {"Objective": "Obj A", "Dataset": "D A", "Methodology": "M A", "Models": "Model A", "Results": "R A", "Limitations": "L A", "Future_Work": "F A"},
        "paper_2": {"Objective": "Obj B", "Dataset": "D B", "Methodology": "M B", "Models": "Model B", "Results": "R B", "Limitations": "L B", "Future_Work": "F B"},
        "comparison": {"Objective": "A vs B", "Dataset": "...", "Methodology": "...", "Models": "...", "Results": "...", "Limitations": "...", "Future_Work": "..."}
    }
    monkeypatch.setattr(llm_service.LLMService, "generate_answer", lambda *a, **k: json.dumps(compare_json))

    malformed = '{"paper_id_1": "pA" "paper_id_2": "pB", "query": "Compare the papers"}'
    resp = client.post("/compare/", data=malformed, headers={"Content-Type": "application/json"})
    assert resp.status_code == 200
    out = resp.json()
    assert out["paper_id_1"] == "pA"
    assert out["paper_id_2"] == "pB"


def test_compare_endpoint_get_fallback(monkeypatch):
    from backend.database import chroma_service
    from backend.services import retrieval_service, llm_service, embedding_service

    monkeypatch.setattr(chroma_service.ChromaService, "get_paper", lambda pid: {"paper_id": pid, "title": f"Title {pid}", "author": "A", "chunks": 3})
    monkeypatch.setattr(retrieval_service.RetrievalService, "prepare_results", lambda *a, **k: [{"content": "A methodology...", "paper": "A", "author": "A", "paper_id": "pA", "page_number": 1, "chunk_number": 0, "relevance_score": 92}])
    monkeypatch.setattr(embedding_service.EmbeddingService, "create_embeddings", lambda chunks: [[0.0]])
    monkeypatch.setattr(chroma_service.ChromaService, "search_within_paper", lambda pid, embedding, top_k=20: {"documents": [["A methodology..."]], "metadatas": [[{}]], "distances": [[0.1]]})
    compare_json = {
        "paper_1": {"Objective": "Obj A", "Dataset": "D A", "Methodology": "M A", "Models": "Model A", "Results": "R A", "Limitations": "L A", "Future_Work": "F A"},
        "paper_2": {"Objective": "Obj B", "Dataset": "D B", "Methodology": "M B", "Models": "Model B", "Results": "R B", "Limitations": "L B", "Future_Work": "F B"},
        "comparison": {"Objective": "A vs B", "Dataset": "...", "Methodology": "...", "Models": "...", "Results": "...", "Limitations": "...", "Future_Work": "..."}
    }
    monkeypatch.setattr(llm_service.LLMService, "generate_answer", lambda *a, **k: json.dumps(compare_json))

    resp = client.get("/compare/?paper_id_1=pA.pdf&paper_id_2=pB.pdf")
    assert resp.status_code == 200
    out = resp.json()
    assert out["paper_id_1"] == "pA"
    assert out["paper_id_2"] == "pB"
    assert "comparison" in out
