
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from backend.database.chroma_service import ChromaService


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/papers",
    tags=["Papers"]
)


# =========================================================
# UPLOAD DIRECTORY
# =========================================================

UPLOAD_DIR = Path("backend/uploads").resolve()


# =========================================================
# GET ALL PAPERS
# =========================================================

@router.get("/")
async def get_all_papers():
    """
    Return all uploaded research papers.
    """

    papers = ChromaService.get_all_papers()

    return {
        "total_papers": len(papers),
        "total_chunks": ChromaService.count_documents(),
        "papers": papers
    }


# =========================================================
# DATABASE STATISTICS
# IMPORTANT: Static routes must come before /{paper_id}
# =========================================================

@router.get("/stats")
async def get_paper_statistics():
    """
    Return statistics about the research database.
    """

    statistics = ChromaService.get_statistics()

    return {
        "message": "Research database statistics",
        **statistics
    }


# =========================================================
# SEARCH PAPERS BY TITLE
# IMPORTANT: Static routes must come before /{paper_id}
# =========================================================

@router.get("/search")
async def search_papers(title: str):
    """
    Search uploaded papers by title.

    Matching is:
    - Case-insensitive
    - Partial
    """

    papers = ChromaService.search_papers_by_title(
        title
    )

    return {
        "query": title,
        "results_found": len(papers),
        "papers": papers
    }


# =========================================================
# FILTER PAPERS
# IMPORTANT: Static routes must come before /{paper_id}
# =========================================================

@router.get("/filter")
async def filter_papers(
    title: str | None = None,
    author: str | None = None
):
    """
    Filter research papers by title and/or author.

    Examples:

    /papers/filter?title=EEG

    /papers/filter?author=Jun Cao

    /papers/filter?title=EEG&author=Jun Cao
    """

    papers = ChromaService.filter_papers(
        title=title,
        author=author
    )

    return {
        "filters": {
            "title": title,
            "author": author
        },
        "results_found": len(papers),
        "papers": papers
    }


# =========================================================
# GET ONE PAPER
# Dynamic routes must come after static routes
# =========================================================

@router.get("/{paper_id}")
async def get_paper(
    paper_id: str
):
    """
    Return complete metadata for one research paper.
    """

    paper = ChromaService.get_paper(
        paper_id
    )

    if paper is None:

        raise HTTPException(
            status_code=404,
            detail="Paper not found"
        )

    return paper


# =========================================================
# EXPORT PAPER REFERENCES
# =========================================================

@router.get("/{paper_id}/export")
async def export_paper_reference(paper_id: str, format: str = "bibtex"):
    paper = ChromaService.get_paper(paper_id)

    if paper is None:
        raise HTTPException(status_code=404, detail="Paper not found")

    title = paper.get("title", "Unknown")
    author = paper.get("author", "Unknown")
    year = (paper.get("publication_date") or "").strip()[:4] or "n.d."
    doi = paper.get("doi", "")

    if format.lower() == "bibtex":
        content = f"@article{{{paper_id},\n  title = {{{title}}},\n  author = {{{author}}},\n  year = {{{year}}},\n  doi = {{{doi}}}\n}}"
    elif format.lower() == "ris":
        content = f"TY  - JOUR\nTI  - {title}\nAU  - {author}\nPY  - {year}\nDO  - {doi}\nER  - "
    elif format.lower() == "apa":
        content = f"{author}. ({year}). {title}."
    elif format.lower() == "ieee":
        content = f"{author}, \"{title},\" {year}."
    else:
        raise HTTPException(status_code=400, detail="Unsupported format")

    return Response(content=content, media_type="text/plain", headers={"Content-Disposition": f"attachment; filename={paper_id}.{format.lower()}"})


# =========================================================
# GET PAPER CHUNKS
# =========================================================

@router.get("/{paper_id}/chunks")
async def get_paper_chunks(
    paper_id: str
):
    """
    Return all stored text chunks belonging to one
    research paper in their original order.
    """

    # -----------------------------------------------------
    # Check whether paper exists
    # -----------------------------------------------------

    paper = ChromaService.get_paper(
        paper_id
    )

    if paper is None:

        raise HTTPException(
            status_code=404,
            detail="Paper not found"
        )


    # -----------------------------------------------------
    # Retrieve chunks
    # -----------------------------------------------------

    chunks = ChromaService.get_paper_chunks(
        paper_id
    )


    if chunks is None:

        raise HTTPException(
            status_code=404,
            detail="No chunks found for this paper"
        )


    # -----------------------------------------------------
    # Response
    # -----------------------------------------------------

    return {
        "paper_id": paper_id,
        "title": paper.get(
            "title",
            "Unknown"
        ),
        "total_chunks": len(chunks),
        "chunks": chunks
    }


# =========================================================
# DELETE ONE PAPER
# =========================================================

@router.delete("/{paper_id}")
async def delete_paper(
    paper_id: str
):
    """
    Delete a research paper completely.

    This removes:

    1. All paper chunks from ChromaDB
    2. The physical PDF from backend/uploads
    """

    # -----------------------------------------------------
    # Check whether paper exists
    # -----------------------------------------------------

    paper = ChromaService.get_paper(
        paper_id
    )

    if paper is None:

        raise HTTPException(
            status_code=404,
            detail="Paper not found"
        )


    # -----------------------------------------------------
    # Determine stored PDF filename
    # -----------------------------------------------------

    stored_filename = (
        paper.get("stored_filename")
        or paper_id
    )


    # -----------------------------------------------------
    # Build safe file path
    # -----------------------------------------------------

    file_path = (
        UPLOAD_DIR
        / stored_filename
    ).resolve()


    # -----------------------------------------------------
    # Prevent path traversal
    # -----------------------------------------------------

    if (
        file_path.parent
        != UPLOAD_DIR
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid paper ID"
        )


    # -----------------------------------------------------
    # Delete all ChromaDB chunks
    # -----------------------------------------------------

    deleted = ChromaService.delete_paper(
        paper_id
    )

    if not deleted:

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to delete paper "
                "from ChromaDB"
            )
        )


    # -----------------------------------------------------
    # Delete physical PDF
    # -----------------------------------------------------

    file_deleted = False

    try:

        if (
            file_path.exists()
            and file_path.is_file()
        ):

            file_path.unlink()

            file_deleted = True

    except OSError as error:

        # ChromaDB deletion already succeeded.
        # Report the filesystem problem instead of pretending
        # that the physical file was deleted.

        raise HTTPException(
            status_code=500,
            detail=(
                "Paper was deleted from ChromaDB, "
                "but the PDF file could not be deleted: "
                f"{str(error)}"
            )
        )


    # -----------------------------------------------------
    # Return result
    # -----------------------------------------------------

    return {
        "message": "Paper deleted successfully",
        "paper_id": paper_id,
        "stored_filename": stored_filename,
        "file_deleted": file_deleted,
        "remaining_papers": len(
            ChromaService.get_all_papers()
        ),
        "remaining_chunks":
            ChromaService.count_documents()
    }

