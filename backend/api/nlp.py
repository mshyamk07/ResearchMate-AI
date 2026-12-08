
from fastapi import APIRouter, HTTPException, Query

from backend.database.chroma_service import ChromaService
from backend.services.nlp_service import NLPService


router = APIRouter(
    prefix="/nlp",
    tags=["NLP"]
)


@router.get("/keywords/{paper_id}")
async def extract_paper_keywords(
    paper_id: str,
    top_n: int = Query(default=15, ge=1, le=50)
):
    """
    Extract important keywords from an uploaded research paper
    using TF-IDF.
    """

    paper = ChromaService.get_paper(paper_id)

    if not paper:
        raise HTTPException(
            status_code=404,
            detail="Paper not found."
        )

    chunks = ChromaService.get_paper_chunks(paper_id)

    if not chunks:
        raise HTTPException(
            status_code=404,
            detail="No text chunks found for this paper."
        )

    keywords = NLPService.extract_keywords(
        chunks,
        top_n=top_n
    )

    if not keywords:
        raise HTTPException(
            status_code=422,
            detail="Unable to extract keywords from this paper."
        )

    return {
        "paper_id": paper_id,
        "title": paper.get("title"),
        "total_chunks": len(chunks),
        "algorithm": "TF-IDF",
        "keywords": keywords
    }
