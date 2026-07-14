from fastapi import APIRouter

from backend.database.chroma_service import ChromaService

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


@router.get("/")
async def get_analytics():
    """
    Return lightweight analytics for the research database.
    """

    papers = ChromaService.get_all_papers()
    chunks = ChromaService.count_documents()

    publishers = {}
    years = {}
    authors = {}

    for paper in papers:
        publisher = (paper.get("publisher") or "Unknown").strip() or "Unknown"
        publishers[publisher] = publishers.get(publisher, 0) + 1

        year = (paper.get("publication_date") or "").strip()
        if len(year) >= 4 and year[:4].isdigit():
            year_key = year[:4]
        else:
            year_key = "Unknown"
        years[year_key] = years.get(year_key, 0) + 1

        author = (paper.get("author") or "Unknown").strip() or "Unknown"
        authors[author] = authors.get(author, 0) + 1

    return {
        "total_papers": len(papers),
        "total_chunks": chunks,
        "average_pages": round(sum(int(p.get("total_pages") or 0) for p in papers) / len(papers), 2) if papers else 0,
        "average_chunks": round(chunks / len(papers), 2) if papers else 0,
        "publishers": publishers,
        "authors": authors,
        "years": years,
    }
