
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.database.chroma_service import ChromaService
from backend.services.llm_service import LLMService
from backend.services.embedding_service import EmbeddingService
from backend.services.retrieval_service import RetrievalService


router = APIRouter(
    prefix="/summarize",
    tags=["Summarize"]
)


# =========================================================
# REQUEST MODEL
# =========================================================

class SummaryRequest(BaseModel):

    max_characters: int = Field(
        default=30000,
        ge=5000,
        le=100000
    )

    iterative: bool = True


# =========================================================
# SUMMARIZE ONE RESEARCH PAPER
# =========================================================

@router.post("/{paper_id}")
async def summarize_paper(
    paper_id: str,
    request: SummaryRequest
):
    """
    Generate an AI summary of one uploaded research paper.

    The paper chunks are retrieved from ChromaDB,
    ordered by chunk number, combined, and sent
    to the LLM for summarization.
    """

    start_time = time.time()


    # =====================================================
    # CHECK PAPER EXISTS
    # =====================================================

    paper = ChromaService.get_paper(
        paper_id
    )


    if paper is None:

        raise HTTPException(
            status_code=404,
            detail="Paper not found."
        )


    # =====================================================
    # SEMANTIC RETRIEVAL PER SECTION + MERGE ADJACENT
    # =====================================================

    # Create a lightweight query embedding for retrieving representative
    # chunks across major sections of the paper.
    embedding = EmbeddingService.create_embeddings([
        f"Summarize the paper titled: {paper.get('title','')}"
    ])[0]

    results = ChromaService.search_within_paper(
        paper_id=paper_id,
        query_embedding=embedding,
        top_k=20
    )

    if not results:
        raise HTTPException(status_code=404, detail=(
            "No relevant research content was found for this paper."
        ))

    # Prepare results grouped by section, merged and trimmed by relevance.
    formatted_results = RetrievalService.prepare_results(
        query=f"Summarize: {paper.get('title','')}",
        results=results,
        max_per_paper=3,
        max_context_chunks=12,
    )

    if not formatted_results:
        raise HTTPException(status_code=404, detail=(
            "No useful excerpts could be retrieved for summarization."
        ))

    # Combine merged excerpts into a single context preserving order.
    full_text = "\n\n---\n\n".join(
        item.get("content", "") for item in formatted_results
    )

    # =====================================================

    original_characters = len(full_text)

    truncated = original_characters > request.max_characters

    summary_text = full_text

    if request.iterative and truncated:
        chunk_size = max(6000, request.max_characters // 4)
        text_chunks = [
            full_text[i:i + chunk_size]
            for i in range(0, len(full_text), chunk_size)
        ]
        chunk_summaries = []
        for chunk in text_chunks:
            chunk_summaries.append(
                LLMService.generate_answer(
                    f"Summarize the following paper excerpt into 3-5 bullet points.\n\nPaper: {paper['title']}",
                    chunk,
                )
            )
        summary_text = "\n\n".join(chunk_summaries)[:request.max_characters]
    else:
        summary_text = full_text[:request.max_characters]


    # =====================================================
    # BUILD SUMMARY INSTRUCTION
    # =====================================================

    summary_query = f"""
Generate a structured JSON summary of the paper using ONLY the provided excerpts.

Return a JSON object with the following keys: "research_problem", "objective",
"dataset", "methodology", "models", "results", "limitations", "future_work",
and "conclusion". For any field not present in the excerpts, use the value
"Not specified in the provided excerpts." Do NOT fabricate information.

Paper Title:
{paper.get('title')}

Authors:
{paper.get('author')}

Provide concise, evidence-backed text for each key.
"""


    # =====================================================
    # GENERATE SUMMARY
    # =====================================================

    summary = LLMService.generate_answer(
        summary_query,
        full_text,
        sources=formatted_results,
        force_json=True,
        json_schema='{"research_problem":"string","objective":"string","dataset":"string","methodology":"string","models":"string","results":"string","limitations":"string","future_work":"string","conclusion":"string"}'
    )

    # Try to parse JSON summary; if parsing fails, return raw text in `raw_summary`.
    parsed_summary = None
    try:
        import json as _json

        parsed_summary = _json.loads(summary)
    except Exception:
        parsed_summary = None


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
            "Paper summarized successfully.",

        "paper_id":
            paper_id,

        "title":
            paper["title"],

        "author":
            paper["author"],

        "total_chunks":
            paper.get("chunks", 0),

        "original_characters":
            original_characters,

        "characters_used":
            len(
                summary_text
            ),

        "truncated":
            truncated,

        "summary":
            parsed_summary if parsed_summary is not None else summary,
        "raw_summary": None if parsed_summary is not None else summary,

        "time_taken":
            f"{time_taken} sec"

    }

