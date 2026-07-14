
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.database.chroma_service import ChromaService
from backend.services.llm_service import LLMService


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
    # GET ALL PAPER CHUNKS
    # =====================================================

    paper_chunks = ChromaService.get_paper_chunks(
        paper_id
    )


    if not paper_chunks:

        raise HTTPException(
            status_code=404,
            detail=(
                "No text chunks were found "
                "for this paper."
            )
        )


    # =====================================================
    # COMBINE PAPER CONTENT
    # =====================================================

    full_text = "\n\n".join(

        chunk["content"]

        for chunk in paper_chunks

        if chunk.get(
            "content"
        )

    )


    if not full_text.strip():

        raise HTTPException(
            status_code=400,
            detail=(
                "The paper does not contain "
                "readable text."
            )
        )


    # =====================================================
    # LIMIT CONTEXT SIZE
    # =====================================================

    original_characters = len(
        full_text
    )

    truncated = (
        original_characters
        > request.max_characters
    )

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
        summary_text = "\n\n".join(chunk_summaries)
        summary_text = summary_text[:request.max_characters]
    else:
        summary_text = full_text[:request.max_characters]


    # =====================================================
    # BUILD SUMMARY INSTRUCTION
    # =====================================================

    summary_query = f"""
Generate a detailed academic summary of the following
research paper.

Paper Title:
{paper["title"]}

Authors:
{paper["author"]}

The summary should clearly explain:

1. Research problem
2. Research objective
3. Methodology
4. Dataset or participants
5. Technologies, algorithms, or models used
6. Main results
7. Key findings
8. Limitations
9. Future research directions
10. Overall conclusion

Use only information available in the provided
research-paper content.

Do not invent information.

If a requested section is not available in the paper,
state that it was not clearly specified.
"""


    # =====================================================
    # GENERATE SUMMARY
    # =====================================================

    summary = (
        LLMService.generate_answer(
            summary_query,
            summary_text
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
            "Paper summarized successfully.",

        "paper_id":
            paper_id,

        "title":
            paper["title"],

        "author":
            paper["author"],

        "total_chunks":
            len(
                paper_chunks
            ),

        "original_characters":
            original_characters,

        "characters_used":
            len(
                summary_text
            ),

        "truncated":
            truncated,

        "summary":
            summary,

        "time_taken":
            f"{time_taken} sec"

    }

