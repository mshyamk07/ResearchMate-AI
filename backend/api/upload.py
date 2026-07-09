from pathlib import Path
from backend.database.chroma_service import ChromaService
from fastapi import APIRouter, File, UploadFile

from backend.models.upload_model import UploadResponse
from backend.services.pdf_service import PDFService
from backend.services.metadata_service import MetadataService
from backend.services.chunk_service import ChunkService
from backend.services.embedding_service import EmbeddingService

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)

# Upload folder
UPLOAD_DIR = Path("backend/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post(
    "/",
    response_model=UploadResponse,
    summary="Upload a research paper",
    description="Uploads a PDF, validates it, stores it securely, extracts metadata and returns a preview."
)
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a research paper and process it.
    """

    # Validate PDF
    PDFService.validate_pdf(file)

    # Save PDF
    unique_filename, save_path = PDFService.save_pdf(file)

    # Extract document
    document = PDFService.extract_document(str(save_path))

    # -----------------------------
    # AI Pipeline
    # -----------------------------

    # Split text into chunks
    chunks = ChunkService.chunk_text(document["text"])

    # Generate embeddings
    embeddings = EmbeddingService.create_embeddings(chunks)
    paper_metadata = {
        "title": document["title"],
        "author": document["author"]
}

    try:
        ChromaService.add_document(
        paper_id=unique_filename,
        chunks=chunks,
        embeddings=embeddings,
        metadata=paper_metadata
    )

        print("✅ Stored in ChromaDB")

    except Exception as e:
        print(f"❌ ChromaDB Error: {e}")
    print("=" * 50)
    print("ResearchMate AI Pipeline")
    print("=" * 50)
    print(f"Chunks Created      : {len(chunks)}")
    print(f"Embeddings Created : {len(embeddings)}")
    print(f"Embedding Dimension: {len(embeddings[0])}")
    print("=" * 50)

    # -----------------------------
    # Metadata Extraction
    # -----------------------------

    metadata = MetadataService.extract_metadata(document)

    for method_name in (
        "extract_metadata",
        "get_metadata",
        "fetch_metadata",
        "retrieve_metadata",
        "metadata_from_document",
    ):
        if hasattr(MetadataService, method_name):
            metadata = getattr(MetadataService, method_name)(document)
            break

    if metadata is None:
        metadata = {
            "doi": None,
            "publication_date": None,
            "abstract": None
        }

    # -----------------------------
    # API Response
    # -----------------------------

    return {
        "message": "PDF uploaded successfully.",
        "original_filename": file.filename,
        "stored_filename": unique_filename,
        "saved_to": str(save_path),

        "title": document["title"],
        "author": document["author"],

        "doi": metadata.get("doi"),
        "publication_date": metadata.get("publication_date"),
        "abstract": metadata.get("abstract"),

        "pages": document["pages"],
        "characters": document["characters"],
        "preview": document["text"][:500]
    }