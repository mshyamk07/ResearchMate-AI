from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.database.chroma_service import ChromaService
from backend.services.embedding_service import EmbeddingService
from backend.services.llm_service import LLMService
from backend.services.retrieval_service import RetrievalService

router = APIRouter(prefix="/compare", tags=["Compare"])


class CompareRequest(BaseModel):
    paper_id_1: str = Field(..., min_length=1)
    paper_id_2: str = Field(..., min_length=1)
    query: str = Field(default="Compare the papers")


@router.post("/")
async def compare_papers(request: CompareRequest):
    """
    Compare two uploaded papers using the current retrieval pipeline.
    """
    paper_one = ChromaService.get_paper(request.paper_id_1)
    paper_two = ChromaService.get_paper(request.paper_id_2)

    if not paper_one or not paper_two:
        raise HTTPException(status_code=404, detail="One or both papers were not found.")

    embedding = EmbeddingService.create_embeddings([request.query])[0]
    results_a = ChromaService.search_within_paper(request.paper_id_1, embedding, top_k=5)
    results_b = ChromaService.search_within_paper(request.paper_id_2, embedding, top_k=5)

    context = []
    for results, title in [(results_a, paper_one.get("title", "Paper A")), (results_b, paper_two.get("title", "Paper B"))]:
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]
        formatted = RetrievalService.prepare_results(request.query, {"documents": [documents], "metadatas": [metadatas], "distances": [distances]}, max_per_paper=2, max_context_chunks=4)
        context.append(f"Paper: {title}\n" + "\n\n".join(item.get("content", "") for item in formatted))

    answer = LLMService.generate_answer(
        f"Compare the two papers for the question: {request.query}",
        "\n\n---\n\n".join(context),
    )

    return {
        "query": request.query,
        "paper_id_1": request.paper_id_1,
        "paper_id_2": request.paper_id_2,
        "metadata": {
            "paper_1": paper_one,
            "paper_2": paper_two,
        },
        "research_objective": answer,
        "methodology": "See the generated comparison above.",
        "dataset": "See the generated comparison above.",
        "models": "See the generated comparison above.",
        "results": answer,
        "limitations": "See the generated comparison above.",
        "future_work": answer,
        "conclusion": answer,
    }
