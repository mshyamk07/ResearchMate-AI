import time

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
    Semantic Search + Gemini RAG
    """

    start_time = time.time()

    # ==========================================
    # Create Query Embedding
    # ==========================================

    query_embedding = EmbeddingService.create_embeddings(
        [request.query]
    )[0]

    # ==========================================
    # Search ChromaDB
    # ==========================================

    results = ChromaService.search(
        query_embedding=query_embedding,
        top_k=request.top_k
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    formatted_results = []

    # ==========================================
    # Format Results
    # ==========================================

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        similarity = max(
            0,
            round((1 - distance) * 100, 2)
        )

        formatted_results.append({

            "paper": metadata.get("title", "Unknown"),

            "author": metadata.get("author", "Unknown"),

            "match_score": similarity,

            "answer": document.strip()[:500] + "..."

        })

    # ==========================================
    # Sort by Similarity
    # ==========================================

    formatted_results.sort(
        key=lambda x: x["match_score"],
        reverse=True
    )

    # ==========================================
    # Remove Duplicate Chunks
    # Keep Best Chunk Per Paper
    # ==========================================

    seen_answers = set()
    best_results = {}

    for result in formatted_results:

        answer_key = result["answer"][:200]

        if answer_key in seen_answers:
            continue

        seen_answers.add(answer_key)

        paper = result["paper"]

        if (
            paper not in best_results
            or result["match_score"] > best_results[paper]["match_score"]
        ):
            best_results[paper] = result

    formatted_results = list(best_results.values())

    # Sort again after filtering

    formatted_results.sort(
        key=lambda x: x["match_score"],
        reverse=True
    )

    # ==========================================
    # Build Gemini Context
    # ==========================================

    context = ""

    papers_used = []

    for result in formatted_results:

        context += f"""

Research Paper:
{result["paper"]}

Author:
{result["author"]}

Content:
{result["answer"]}

------------------------------------------------

"""

        if (
            result["paper"] != "Unknown"
            and result["paper"] not in papers_used
        ):
            papers_used.append(result["paper"])

    # ==========================================
    # Generate AI Answer
    # ==========================================

    ai_answer = LLMService.generate_answer(
        request.query,
        context
    )

    # ==========================================
    # Search Time
    # ==========================================

    end_time = time.time()

    time_taken = round(
        end_time - start_time,
        2
    )

    # ==========================================
    # Response
    # ==========================================

    return {

        "question": request.query,

        "ai_answer": ai_answer,

        "papers_retrieved": len(papers_used),

        "papers_used": papers_used,

        "results_found": len(formatted_results),

        "time_taken": f"{time_taken} sec",

        "sources": formatted_results

    }