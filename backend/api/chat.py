
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.database.chroma_service import ChromaService
from backend.services.embedding_service import EmbeddingService
from backend.services.llm_service import LLMService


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
                top_k=request.top_k
            )
        )

        search_scope = "single_paper"

    else:

        paper = None

        results = ChromaService.search(
            query_embedding=query_embedding,
            top_k=request.top_k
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


    # =====================================================
    # BUILD RAG CONTEXT
    # =====================================================

    context_parts = []

    sources = []

    papers_used = []


    for (
        document,
        metadata,
        distance
    ) in zip(
        documents,
        metadatas,
        distances
    ):

        title = metadata.get(
            "title",
            "Unknown"
        )

        author = metadata.get(
            "author",
            "Unknown"
        )

        paper_id = metadata.get(
            "paper_id",
            ""
        )

        chunk_number = metadata.get(
            "chunk_number",
            0
        )


        similarity = round(
            (
                1
                /
                (
                    1
                    + float(distance)
                )
            )
            * 100,
            2
        )


        context_parts.append(
            f"""
Research Paper:
{title}

Author:
{author}

Chunk Number:
{chunk_number}

Content:
{document}
"""
        )


        confidence_label = (
            "High"
            if similarity >= 75
            else "Medium"
            if similarity >= 50
            else "Low"
        )

        sources.append({

            "paper_id":
                paper_id,

            "paper":
                title,

            "author":
                author,

            "chunk_number":
                chunk_number,

            "match_score":
                similarity,

            "relevance_score":
                similarity,

            "relevance":
                f"{similarity}%",

            "confidence":
                confidence_label,

            "preview":
                document[:500].strip()

        })


        if (
            title != "Unknown"
            and title not in papers_used
        ):

            papers_used.append(
                title
            )


    context = (
        "\n\n"
        "========================================\n\n"
        .join(
            context_parts
        )
    )


    # =====================================================
    # GENERATE AI RESPONSE
    # =====================================================

    ai_answer = (
        LLMService.generate_answer(
            message,
            context
        )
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

