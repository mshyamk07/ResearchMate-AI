
import hashlib
from pathlib import Path

from fastapi import (
    APIRouter,
    File,
    UploadFile,
    HTTPException
)

from backend.database.chroma_service import ChromaService
from backend.models.upload_model import UploadResponse
from backend.services.pdf_service import PDFService
from backend.services.grobid_service import GrobidService
from backend.services.metadata_service import MetadataService
from backend.services.chunk_service import ChunkService
from backend.services.embedding_service import EmbeddingService


router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)


# =========================================================
# UPLOAD DIRECTORY
# =========================================================

UPLOAD_DIR = Path("backend/uploads")

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# =========================================================
# CALCULATE SHA-256 FILE HASH
# =========================================================

def calculate_file_hash(
    file_path: Path
) -> str:
    """
    Calculate the SHA-256 hash of a file.

    Used for exact duplicate-file detection.
    """

    sha256_hash = hashlib.sha256()

    with open(
        file_path,
        "rb"
    ) as pdf_file:

        for block in iter(
            lambda: pdf_file.read(4096),
            b""
        ):
            sha256_hash.update(block)

    return sha256_hash.hexdigest()


# =========================================================
# SAFE METADATA VALUE
# =========================================================

def safe_metadata_value(
    value,
    default=""
):
    """
    ChromaDB metadata values cannot contain None.
    """

    if value is None:
        return default

    if isinstance(
        value,
        (str, int, float, bool)
    ):
        return value

    return str(value)


# =========================================================
# CHECK UNKNOWN VALUE
# =========================================================

def is_unknown(value):
    """
    Check whether a metadata value is missing or unknown.
    """

    if value is None:
        return True

    value = str(value).strip()

    return (
        not value
        or value.lower() == "unknown"
    )


# =========================================================
# DELETE TEMPORARY UPLOADED FILE
# =========================================================

def delete_file_if_exists(
    file_path
):
    """
    Safely delete an uploaded PDF when processing fails
    or when a duplicate paper is detected.
    """

    if file_path is None:
        return

    file_path = Path(
        file_path
    )

    if file_path.exists():
        file_path.unlink()


# =========================================================
# UPLOAD RESEARCH PAPER
# =========================================================

@router.post(
    "/",
    response_model=UploadResponse,
    summary="Upload a research paper",
    description=(
        "Uploads a research-paper PDF, validates it, "
        "checks for duplicates using SHA-256, DOI, and title, "
        "extracts scholarly metadata using GROBID with "
        "fallback metadata extraction, creates text chunks "
        "and embeddings, and stores the paper in ChromaDB."
    )
)
async def upload_pdf(
    file: UploadFile = File(...)
):
    """
    Complete ResearchMate AI upload pipeline.

    Duplicate detection priority:

    1. SHA-256 file hash
    2. DOI
    3. Normalized title

    Metadata extraction priority:

    1. GROBID
    2. MetadataService fallback
    3. Embedded PDF metadata
    """

    save_path = None

    try:

        # =================================================
        # 1. VALIDATE PDF
        # =================================================

        PDFService.validate_pdf(
            file
        )


        # =================================================
        # 2. SAVE PDF
        # =================================================

        unique_filename, save_path = (
            PDFService.save_pdf(
                file
            )
        )

        save_path = Path(
            save_path
        )


        # =================================================
        # 3. CALCULATE SHA-256 HASH
        # =================================================

        file_hash = (
            calculate_file_hash(
                save_path
            )
        )

        print(
            f"🔐 SHA-256             : "
            f"{file_hash}"
        )


        # =================================================
        # 4. EXACT FILE DUPLICATE CHECK
        # =================================================

        if ChromaService.file_hash_exists(
            file_hash
        ):

            delete_file_if_exists(
                save_path
            )

            raise HTTPException(
                status_code=409,
                detail=(
                    "This exact PDF file has already "
                    "been uploaded."
                )
            )


        # =================================================
        # 5. EXTRACT PDF DOCUMENT
        # =================================================

        document = (
            PDFService.extract_document(
                str(save_path)
            )
        )


        # =================================================
        # 6. VALIDATE EXTRACTED TEXT
        # =================================================

        document_text = (
            document.get(
                "text",
                ""
            )
            or ""
        )


        if not document_text.strip():

            delete_file_if_exists(
                save_path
            )

            raise HTTPException(
                status_code=400,
                detail=(
                    "No readable text was found "
                    "in the PDF."
                )
            )


        # =================================================
        # 7. EXTRACT FALLBACK METADATA
        # =================================================
        #
        # MetadataService is executed independently so it
        # can fill fields that GROBID fails to identify.
        #
        # =================================================

        fallback_metadata = {}


        try:

            fallback_metadata = (
                MetadataService.extract_metadata(
                    document
                )
                or {}
            )

            print(
                "✅ MetadataService fallback "
                "metadata extracted."
            )

        except Exception as metadata_error:

            print(
                "⚠️ MetadataService fallback failed: "
                f"{metadata_error}"
            )

            fallback_metadata = {}


        # =================================================
        # 8. EXTRACT STRUCTURED METADATA USING GROBID
        # =================================================

        grobid_metadata = {}

        grobid_used = False


        try:

            print(
                "🔬 Sending PDF to GROBID..."
            )

            # IMPORTANT:
            # document_text is passed so GrobidService can
            # recover exact publication dates from raw PDF
            # text when GROBID returns only a year.

            grobid_metadata = (
                GrobidService.extract_metadata(
                    str(save_path),
                    document_text=document_text
                )
                or {}
            )

            grobid_used = bool(
                grobid_metadata
            )

            print(
                "✅ GROBID metadata extraction "
                "completed."
            )

        except Exception as grobid_error:

            print(
                "⚠️ GROBID extraction failed."
            )

            print(
                f"Reason: {grobid_error}"
            )

            print(
                "↪ Continuing with "
                "MetadataService fallback."
            )

            grobid_metadata = {}

            grobid_used = False


        # =================================================
        # 9. MERGE TITLE
        # =================================================
        #
        # Priority:
        #
        # GROBID
        #   ↓
        # MetadataService
        #   ↓
        # Embedded PDF metadata
        #
        # =================================================

        grobid_title = (
            grobid_metadata.get(
                "title"
            )
        )

        fallback_title = (
            fallback_metadata.get(
                "title"
            )
        )

        embedded_title = (
            document.get(
                "title"
            )
        )


        if not is_unknown(
            grobid_title
        ):

            title = grobid_title

        elif not is_unknown(
            fallback_title
        ):

            title = fallback_title

        elif not is_unknown(
            embedded_title
        ):

            title = embedded_title

        else:

            title = "Unknown"


        # =================================================
        # 10. MERGE AUTHORS
        # =================================================

        grobid_author = (
            grobid_metadata.get(
                "author"
            )
        )

        fallback_author = (
            fallback_metadata.get(
                "author"
            )
        )

        embedded_author = (
            document.get(
                "author"
            )
        )


        if not is_unknown(
            grobid_author
        ):

            author = grobid_author

        elif not is_unknown(
            fallback_author
        ):

            author = fallback_author

        elif not is_unknown(
            embedded_author
        ):

            author = embedded_author

        else:

            author = "Unknown"


        # =================================================
        # 11. MERGE DOI
        # =================================================

        doi = (
            grobid_metadata.get(
                "doi"
            )
            or fallback_metadata.get(
                "doi"
            )
        )


        # Normalize DOI before duplicate checking and storage

        doi = (
            ChromaService.normalize_doi(
                doi
            )
            or None
        )


        # =================================================
        # 12. MERGE PUBLICATION DATE
        # =================================================

        publication_date = (
            grobid_metadata.get(
                "publication_date"
            )
            or fallback_metadata.get(
                "publication_date"
            )
        )


        # =================================================
        # 13. MERGE ABSTRACT
        # =================================================

        abstract = (
            grobid_metadata.get(
                "abstract"
            )
            or fallback_metadata.get(
                "abstract"
            )
        )


        # =================================================
        # 14. DETERMINE PUBLISHER / SOURCE
        # =================================================

        fallback_publisher = (
            fallback_metadata.get(
                "publisher"
            )
        )


        if fallback_publisher:

            publisher = (
                fallback_publisher
            )

        elif grobid_used:

            publisher = "generic"

        else:

            publisher = "generic"


        # =================================================
        # 15. FINAL NORMALIZATION
        # =================================================

        title = (
            str(title).strip()
            if title
            else "Unknown"
        )

        author = (
            str(author).strip()
            if author
            else "Unknown"
        )

        publisher = (
            str(publisher).strip()
            if publisher
            else "generic"
        )


        if not title:
            title = "Unknown"

        if not author:
            author = "Unknown"


        # =================================================
        # 16. PRINT EXTRACTED METADATA
        # =================================================

        print(
            "=" * 70
        )

        print(
            "📄 EXTRACTED RESEARCH PAPER METADATA"
        )

        print(
            "=" * 70
        )

        print(
            f"Title                : "
            f"{title}"
        )

        print(
            f"Author               : "
            f"{author}"
        )

        print(
            f"DOI                  : "
            f"{doi}"
        )

        print(
            f"Publication Date     : "
            f"{publication_date}"
        )

        print(
            f"Publisher            : "
            f"{publisher}"
        )

        print(
            f"Abstract Found       : "
            f"{abstract is not None}"
        )

        print(
            f"GROBID Used          : "
            f"{grobid_used}"
        )

        print(
            "=" * 70
        )


        # =================================================
        # 17. DOI DUPLICATE CHECK
        # =================================================
        #
        # DOI is checked before title because it is a
        # stronger scholarly identifier.
        #
        # =================================================

        if (
            doi
            and ChromaService.doi_exists(
                doi
            )
        ):

            delete_file_if_exists(
                save_path
            )

            raise HTTPException(
                status_code=409,
                detail=(
                    "A research paper with this DOI "
                    "has already been uploaded."
                )
            )


        # =================================================
        # 18. TITLE DUPLICATE CHECK
        # =================================================

        if (
            title.strip().lower()
            != "unknown"
            and ChromaService.paper_exists(
                title
            )
        ):

            delete_file_if_exists(
                save_path
            )

            raise HTTPException(
                status_code=409,
                detail=(
                    "A research paper with this title "
                    "has already been uploaded."
                )
            )

# =================================================
# 19. SPLIT DOCUMENT INTO PAGE-AWARE CHUNKS
# =================================================

        page_data = document.get("page_data")

        if not page_data:

            # Backward compatibility
            chunks = ChunkService.chunk_text(document_text)

        else:

            chunks = ChunkService.chunk_pages(page_data)


        if not chunks:

            delete_file_if_exists(save_path)

            raise HTTPException(
                status_code=400,
                detail="No readable text chunks could be created from the PDF."
            )

        print(f"✂️ Chunks created : {len(chunks)}")
                


        # =================================================
        # 20. GENERATE EMBEDDINGS
        # =================================================

        embeddings = (
            EmbeddingService
            .create_embeddings(
                chunks
            )
        )


        if (
            embeddings is None
            or len(embeddings) == 0
        ):

            delete_file_if_exists(
                save_path
            )

            raise HTTPException(
                status_code=500,
                detail=(
                    "Failed to generate embeddings "
                    "for the research paper."
                )
            )


        # =================================================
        # 21. DETERMINE METADATA EXTRACTOR
        # =================================================

        if grobid_used:

            metadata_extractor = "grobid"

        elif fallback_metadata:

            metadata_extractor = "fallback"

        else:

            metadata_extractor = (
                "embedded_pdf_metadata"
            )


        # =================================================
        # 22. PREPARE FULL CHROMADB METADATA
        # =================================================

        paper_metadata = {

            "title":
                safe_metadata_value(
                    title,
                    "Unknown"
                ),

            "author":
                safe_metadata_value(
                    author,
                    "Unknown"
                ),

            "doi":
                safe_metadata_value(
                    doi,
                    ""
                ),

            "publication_date":
                safe_metadata_value(
                    publication_date,
                    ""
                ),

            "publisher":
                safe_metadata_value(
                    publisher,
                    "generic"
                ),

            "abstract":
                safe_metadata_value(
                    abstract,
                    ""
                ),

            "metadata_extractor":
                safe_metadata_value(
                    metadata_extractor,
                    "unknown"
                ),

            "file_hash":
                safe_metadata_value(
                    file_hash,
                    ""
                ),

            "original_filename":
                safe_metadata_value(
                    file.filename,
                    ""
                ),

            "stored_filename":
                safe_metadata_value(
                    unique_filename,
                    ""
                ),

            "total_pages":
                document.get(
                    "pages",
                    0
                ),

            "pages":
                document.get(
                    "pages",
                    0
                )
        }


        # =================================================
        # 23. STORE DOCUMENT IN CHROMADB
        # =================================================

        ChromaService.add_document(

            paper_id=
                unique_filename,

            chunks=
                chunks,

            embeddings=
                embeddings,

            metadata=
                paper_metadata
        )


        print(
            "✅ Research paper stored "
            "successfully in ChromaDB."
        )


        # =================================================
        # 24. PRINT PIPELINE INFORMATION
        # =================================================

        print(
            "=" * 70
        )

        print(
            "🚀 RESEARCHMATE AI PIPELINE"
        )

        print(
            "=" * 70
        )

        print(
            f"Title                : "
            f"{title}"
        )

        print(
            f"Author               : "
            f"{author}"
        )

        print(
            f"Publisher            : "
            f"{publisher}"
        )

        print(
            f"DOI                  : "
            f"{doi}"
        )

        print(
            f"Publication Date     : "
            f"{publication_date}"
        )

        print(
            f"Metadata Extractor   : "
            f"{metadata_extractor}"
        )

        print(
            f"Pages                : "
            f"{document.get('pages', 0)}"
        )

        print(
            f"Characters           : "
            f"{document.get(
                'characters',
                len(document_text)
            )}"
        )

        print(
            f"Chunks Created       : "
            f"{len(chunks)}"
        )

        print(
            f"Embeddings Created   : "
            f"{len(embeddings)}"
        )


        if len(embeddings) > 0:

            try:

                print(
                    "Embedding Dimension  : "
                    f"{len(embeddings[0])}"
                )

            except TypeError:

                print(
                    "Embedding Dimension  : "
                    "Unknown"
                )


        print(
            f"SHA-256              : "
            f"{file_hash}"
        )

        print(
            "=" * 70
        )


        # =================================================
        # 25. API RESPONSE
        # =================================================

        return {

            "message":
                "PDF uploaded successfully.",

            "original_filename":
                file.filename,

            "stored_filename":
                unique_filename,

            "saved_to":
                str(save_path),

            "title":
                title,

            "author":
                author,

            "doi":
                doi,

            "publication_date":
                publication_date,

            "abstract":
                abstract,

            "pages":
                document.get(
                    "pages",
                    0
                ),

            "characters":
                document.get(
                    "characters",
                    len(document_text)
                ),

            "preview":
                document_text[:500]
        }


    # =========================================================
    # PRESERVE FASTAPI HTTP ERRORS
    # =========================================================

    except HTTPException:

        raise


    # =========================================================
    # HANDLE UNEXPECTED ERRORS
    # =========================================================

    except Exception as e:

        delete_file_if_exists(
            save_path
        )

        print(
            f"❌ Upload pipeline error: "
            f"{str(e)}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to process PDF: "
                f"{str(e)}"
            )
        )
