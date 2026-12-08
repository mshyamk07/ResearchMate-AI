
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.database.chroma_service import ChromaService
from backend.services.embedding_service import EmbeddingService
from backend.services.llm_service import LLMService
from backend.services.retrieval_service import RetrievalService
from backend.services.conversation_memory import ConversationMemoryService


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


# =========================================================
# REQUEST MODEL
# =========================================================

class ChatRequest(BaseModel):

    message: str = Field(
        ...,
        min_length=1
    )

    paper_id: str | None = None

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )

    session_id: str | None = None


# =========================================================
# CHAT WITH RESEARCH PAPERS
# =========================================================

@router.post("/")
async def chat_with_papers(
    request: ChatRequest
):
    """
    Conversational RAG endpoint.

    If paper_id is provided:
        Search only that paper.

    If paper_id is not provided:
        Search across all uploaded papers.
    """

    start_time = time.time()

    message = request.message.strip()

    if not message:

        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )


    # =====================================================
    # CHECK DATABASE
    # =====================================================

    if ChromaService.count_documents() == 0:

        raise HTTPException(
            status_code=400,
            detail=(
                "No research papers are currently "
                "stored in the database."
            )
        )


    # =====================================================
    # CREATE QUERY EMBEDDING
    # =====================================================

    query_embedding = (
        EmbeddingService.create_embeddings(
            [message]
        )[0]
    )

    metadata_filters = RetrievalService.detect_filters(message)


    # =====================================================
    # SEARCH CHROMADB
    # =====================================================

    if request.paper_id:

        paper = ChromaService.get_paper(
            request.paper_id
        )

        if paper is None:

            raise HTTPException(
                status_code=404,
                detail="Paper not found."
            )


        results = (
            ChromaService.search_within_paper(
                paper_id=request.paper_id,
                query_embedding=query_embedding,
                top_k=request.top_k,
                where=metadata_filters or None,
            )
        )

        search_scope = "single_paper"

    else:

        paper = None

        results = ChromaService.search(
            query_embedding=query_embedding,
            top_k=request.top_k,
            where=metadata_filters or None,
        )

        search_scope = "all_papers"


    # =====================================================
    # EXTRACT SEARCH RESULTS
    # =====================================================

    documents = (
        results.get(
            "documents",
            [[]]
        )[0]
    )

    metadatas = (
        results.get(
            "metadatas",
            [[]]
        )[0]
    )

    distances = (
        results.get(
            "distances",
            [[]]
        )[0]
    )


    if not documents:

        raise HTTPException(
            status_code=404,
            detail=(
                "No relevant research content "
                "was found."
            )
        )


    formatted_results = RetrievalService.prepare_results(
        query=message,
        results={
            "documents": [documents],
            "metadatas": [metadatas],
            "distances": [distances],
        },
        max_per_paper=3,
        max_context_chunks=12,
    )

    # =====================================================
    # BUILD RAG CONTEXT
    # =====================================================

    context_parts = []

    sources = []

    papers_used = []

    for result in formatted_results:
        title = result.get("paper", "Unknown")
        author = result.get("author", "Unknown")
        paper_id = result.get("paper_id", "")
        chunk_number = result.get("chunk_number", 0)
        page_number = result.get("page_number")
        similarity = result.get("relevance_score", 0)

        context_parts.append(
            f"""
Research Paper:
{title}

Author:
{author}

Page:
{RetrievalService.format_page_number(page_number)}

Chunk:
{chunk_number}

Content:
{result.get('content', '')}
"""
        )

        sources.append({
            "paper_id": paper_id,
            "paper": title,
            "author": author,
            "page_number": page_number,
            "chunk_number": chunk_number,
            "match_score": similarity,
            "relevance_score": similarity,
            "relevance": f"{similarity}%",
            "confidence": result.get("confidence", "Low"),
            "preview": result.get("content", "")[:500].strip(),
        })

        if title != "Unknown" and title not in papers_used:
            papers_used.append(title)

    context = (
        "\n\n"
        "========================================\n\n"
        .join(context_parts)
    )


    # =====================================================
    # GENERATE AI RESPONSE
    # =====================================================

    LLMService._current_session_id = request.session_id

    question_type = RetrievalService.classify_question(message)

    structured_response = None
    raw_ai = None

    if question_type in ("comparison", "methodology", "pros_cons", "future_work"):
        json_schema = '{"objective":"string","dataset":"string","methodology":"string","models":"string","results":"string","limitations":"string","future_work":"string","conclusion":"string"}'
        ai_answer = LLMService.generate_answer(
            message,
            context,
            sources=formatted_results,
            force_json=True,
            json_schema=json_schema,
        )
        try:
            import json as _json

            structured_response = _json.loads(ai_answer)
        except Exception:
            structured_response = None
            raw_ai = ai_answer
    else:
        ai_answer = LLMService.generate_answer(
            message,
            context,
            sources=formatted_results,
        )

    # If we received a structured response, set ai_answer to that; otherwise keep text.
    if structured_response is not None:
        ai_answer = structured_response
    elif raw_ai is not None:
        ai_answer = raw_ai

    ConversationMemoryService.add_turn(
        request.session_id,
        message,
        ai_answer,
        paper_id=request.paper_id,
        topic=RetrievalService.classify_question(message),
    )


    # =====================================================
    # RESPONSE
    # =====================================================

    time_taken = round(
        time.time()
        - start_time,
        2
    )


    return {

        "message":
            message,

        "search_scope":
            search_scope,

        "paper_id":
            request.paper_id,

        "ai_answer":
            ai_answer,

        "papers_retrieved":
            len(
                papers_used
            ),

        "papers_used":
            papers_used,

        "sources_found":
            len(
                sources
            ),

        "time_taken":
            f"{time_taken} sec",

        "sources":
            sources

    }

