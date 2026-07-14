from fastapi.testclient import TestClient

from backend.main import app
from backend.api import research_gap


class DummyEmbeddingService:
    @staticmethod
    def create_embeddings(_texts):
        return [[0.1, 0.2, 0.3]]


class DummyChromaService:
    @staticmethod
    def get_paper(paper_id):
        return {
            "paper_id": paper_id,
            "title": f"Paper {paper_id}",
            "author": "Test Author",
        }

    @staticmethod
    def search_within_paper(paper_id, query_embedding, top_k=5, where=None):
        return {
            "documents": [[
                f"This paper studies {paper_id} and notes that the sample is small and the results may not generalize.",
                f"The authors recommend future work to expand the dataset and compare more baselines."
            ]],
            "metadatas": [[
                {"title": f"Paper {paper_id}", "author": "Test Author", "page_number": 4, "chunk_number": 1},
                {"title": f"Paper {paper_id}", "author": "Test Author", "page_number": 8, "chunk_number": 2},
            ]],
            "distances": [[0.1, 0.2]],
        }


def test_research_gap_endpoint_returns_structured_report(monkeypatch):
    monkeypatch.setattr(research_gap, "EmbeddingService", DummyEmbeddingService)
    monkeypatch.setattr(research_gap, "ChromaService", DummyChromaService)

    client = TestClient(app)

    response = client.post(
        "/research-gap/",
        json={
            "paper_ids": ["paper-a", "paper-b"],
            "query": "Find the main research gaps",
        },
    )

    assert response.status_code == 200

    payload = response.json()
    assert payload["query"] == "Find the main research gaps"
    assert payload["paper_ids"] == ["paper-a", "paper-b"]
    assert payload["summary"]
    assert payload.get("gaps") or payload.get("explicit_gaps") or payload.get("inferred_gaps")
    assert payload.get("explicit_gaps")
    assert payload.get("inferred_gaps")
    assert payload["recommendations"]
    assert payload["sources"]
    assert payload["citations"]
