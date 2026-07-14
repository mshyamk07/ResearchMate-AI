import time

from fastapi import APIRouter, HTTPException

from backend.models.search_model import SearchRequest
from backend.services.embedding_service import EmbeddingService
from backend.database.chroma_service import ChromaService
from backend.services.llm_service import LLMService
from backend.services.retrieval_service import RetrievalService
from backend.services.conversation_memory import ConversationMemoryService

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

    metadata_filters = RetrievalService.detect_filters(request.query)

    # ==========================================
    # Search ChromaDB
    # ==========================================

    results = ChromaService.search(
        query_embedding=query_embedding,
        top_k=request.top_k,
        where=metadata_filters or None,
    )

    formatted_results = RetrievalService.prepare_results(
        query=request.query,
        results=results,
        max_per_paper=MAX_CHUNKS_PER_PAPER,
        max_context_chunks=MAX_PAPERS_FOR_CONTEXT * MAX_CHUNKS_PER_PAPER,
    )

    # ==========================================
    # Build Gemini Context
    # ==========================================

    context = ""

    papers_used = []

    for result in formatted_results:
        if (
            result["paper"] != "Unknown"
            and result["paper"] not in papers_used
        ):
            papers_used.append(result["paper"])

        context += f"""

Research Paper:
{result['paper']}

Author:
{result['author']}

Page:
{RetrievalService.format_page_number(result['page_number'])}

Chunk:
{result['chunk_number']}

Relevant Text:
{result['content']}

------------------------------------------------

"""

    # ==========================================
    # Generate AI Answer
    # ==========================================

    LLMService._current_session_id = request.session_id

    ai_answer = LLMService.generate_answer(
        request.query,
        context,
        sources=formatted_results,
    )

    ConversationMemoryService.add_turn(
        request.session_id,
        request.query,
        ai_answer,
        topic=RetrievalService.classify_question(request.query),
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

        "question_type": RetrievalService.classify_question(request.query),

        "ai_answer": ai_answer,

        "papers_retrieved": len(papers_used),

        "papers_used": papers_used,

        "results_found": len(formatted_results),

        "time_taken": f"{time_taken} sec",

        "sources": [
            {
                **source,
                "answer": (source["content"] or "")[:350].strip() + ("..." if len(source.get("content", "")) > 350 else "")
            }
            for source in formatted_results
        ],

        "citations": [
            {
                "id": index + 1,
                "paper": source.get("paper", "Unknown"),
                "author": source.get("author", "Unknown"),
                "page": RetrievalService.format_page_number(source.get("page_number")),
                "confidence": source.get("confidence", "Low"),
            }
            for index, source in enumerate(formatted_results)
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

    formatted_results = RetrievalService.prepare_results(
        query=request.query,
        results={
            "documents": [documents],
            "metadatas": [metadatas],
            "distances": [distances],
        },
        max_per_paper=3,
        max_context_chunks=5,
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