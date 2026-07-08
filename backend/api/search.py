from fastapi import APIRouter

from backend.models.search_model import SearchRequest
from backend.services.embedding_service import EmbeddingService
from backend.database.chroma_service import ChromaService
from backend.services.llm_service import LLMService

router = APIRouter(
    prefix="/search",
    tags=["Search"]
)


@router.post("/")
async def search_papers(request: SearchRequest):
    """
    Semantic search over uploaded research papers
    and generate an AI answer using Gemini.
    """

    # Convert user query into embedding
    query_embedding = EmbeddingService.create_embeddings([request.query])[0]

    # Search ChromaDB
    results = ChromaService.search(
        query_embedding=query_embedding,
        top_k=request.top_k
    )

    # Extract results
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    formatted_results = []

    # Format search results
    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        similarity = max(0.0, (1 - distance) * 100)

        formatted_results.append({
            "paper": metadata.get("title", "Unknown"),
            "author": metadata.get("author", "Unknown"),
            "match_score": f"{round(similarity, 2)}%",
            "answer": document.strip()
        })

    # ------------------------------------
    # Build context for Gemini
    # ------------------------------------
    context = ""

    for result in formatted_results:
        context += f"""
        Research Paper:
        {result["paper"]}

        Author:
        {result["author"]}

        Content:
        {result["answer"]}

----------------------------------------
"""

    # ------------------------------------
    # Generate AI answer
    # ------------------------------------
    ai_answer = LLMService.generate_answer(
        request.query,
        context
    )

    # ------------------------------------
    # Return response
    # ------------------------------------
    return {
        "question": request.query,
        "ai_answer": ai_answer,
        "results_found": len(formatted_results),
        "sources": formatted_results
    }