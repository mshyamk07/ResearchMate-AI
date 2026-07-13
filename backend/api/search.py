import time

from fastapi import APIRouter, HTTPException

from backend.models.search_model import SearchRequest
from backend.services.embedding_service import EmbeddingService
from backend.database.chroma_service import ChromaService
from backend.services.llm_service import LLMService

router = APIRouter(
    prefix="/search",
    tags=["Search"]
)
SIMILARITY_THRESHOLD = 40
MAX_CHUNKS_PER_PAPER = 3
MAX_PAPERS_FOR_CONTEXT = 5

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

        similarity = round(
    (1 / (1 + distance)) * 100,
    2
)

        if similarity < SIMILARITY_THRESHOLD:
            continue

        confidence_label = (
            "High"
            if similarity >= 75
            else "Medium"
            if similarity >= 50
            else "Low"
        )

        formatted_results.append({

            "paper_id": metadata.get("paper_id"),

            "paper": metadata.get("title", "Unknown"),

            "author": metadata.get("author", "Unknown"),

            "page_number": metadata.get("page_number"),

            "chunk_number": metadata.get("chunk_number"),

            "relevance_score": similarity,

            "relevance": f"{similarity}%",

            "confidence": confidence_label,

            "answer": document.strip()

        })

    # ==========================================
    # Sort by Similarity
    # ==========================================

    formatted_results.sort(
        key=lambda x: x["relevance_score"],
        reverse=True
    )

    paper_chunks = {}

    for result in formatted_results:

        paper = result["paper"]

        if paper not in paper_chunks:
            paper_chunks[paper] = []

        paper_chunks[paper].append(result)

    filtered_results = []

    for paper, chunks in paper_chunks.items():

        chunks.sort(
            key=lambda x: x["relevance_score"],
            reverse=True
        )

        filtered_results.extend(
            chunks[:MAX_CHUNKS_PER_PAPER]
        )

    formatted_results = filtered_results
    formatted_results.sort(
        key=lambda x: x["relevance_score"],
        reverse=True
    )
    # ==========================================
    # Build Gemini Context
    # ==========================================

    context = ""

    papers_used = []

    for result in formatted_results[:MAX_PAPERS_FOR_CONTEXT * MAX_CHUNKS_PER_PAPER]:
        if (
    result["paper"] != "Unknown"
    and result["paper"] not in papers_used
):
            papers_used.append(result["paper"])
        context += f"""

Research Paper:
{result["paper"]}

Author:
{result["author"]}

Page:
{result["page_number"]}

Chunk:
{result["chunk_number"]}

Relevant Text:
{result["answer"]}

------------------------------------------------

"""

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

        "sources": [
    {
        **source,
        "answer": source["answer"][:250] + "..."
    }
    for source in formatted_results
]

    }

@router.post("/paper/{paper_id}")
async def search_specific_paper(
    paper_id: str,
    request: SearchRequest
):
    """
    Ask a question using only
    one selected research paper.
    """

    start_time = time.time()

    # ==========================================
    # Check Paper Exists
    # ==========================================

    paper = ChromaService.get_paper(
        paper_id
    )

    if paper is None:
        raise HTTPException(
            status_code=404,
            detail="Paper not found"
        )

    # ==========================================
    # Create Query Embedding
    # ==========================================

    query_embedding = (
        EmbeddingService.create_embeddings(
            [request.query]
        )[0]
    )

    # ==========================================
    # Search Only Selected Paper
    # ==========================================

    results = ChromaService.search_within_paper(
        paper_id=paper_id,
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
        similarity = round(
            (1 / (1 + distance)) * 100,
            2
        )

        confidence_label = (
            "High"
            if similarity >= 75
            else "Medium"
            if similarity >= 50
            else "Low"
        )

        formatted_results.append({

            "page_number":
                metadata.get("page_number"),

            "chunk_number":
                metadata.get("chunk_number"),

            "relevance_score":
                similarity,

            "relevance":
                f"{similarity}%",

            "confidence":
                confidence_label,

            "content":
                document
        })

    formatted_results.sort(
        key=lambda result:
            result["relevance_score"],
        reverse=True
    )

    # ==========================================
    # Build Full RAG Context
    # ==========================================

    context_parts = []

    for result in formatted_results:

        context_parts.append(
    f"""
Research Paper:
{paper["title"]}

Author:
{paper["author"]}

Page:
{result["page_number"]}

Chunk:
{result["chunk_number"]}

Content:
{result["content"]}
"""
)

    context = "\n--------------------\n".join(
        context_parts
    )

    # ==========================================
    # Generate AI Answer
    # ==========================================

    ai_answer = LLMService.generate_answer(
        request.query,
        context
    )

    # ==========================================
    # Response
    # ==========================================

    time_taken = round(
        time.time() - start_time,
        2
    )

    return {
        "question": request.query,
        "search_scope": "single_paper",
        "paper": paper,
        "ai_answer": ai_answer,
        "results_found": len(
            formatted_results
        ),
        "time_taken": f"{time_taken} sec",
        "sources": formatted_results
    }