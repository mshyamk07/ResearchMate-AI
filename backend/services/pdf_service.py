import fitz
import shutil
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile


class PDFService:

    UPLOAD_DIR = Path("backend/uploads")
    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # =====================================================
    # VALIDATE PDF
    # =====================================================

    @staticmethod
    def validate_pdf(file: UploadFile):

        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

    # =====================================================
    # SAVE PDF
    # =====================================================

    @staticmethod
    def save_pdf(file: UploadFile):

        unique_filename = (
            f"{uuid.uuid4()}.pdf"
        )

        save_path = (
            PDFService.UPLOAD_DIR
            / unique_filename
        )

        with open(
            save_path,
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        return (
            unique_filename,
            save_path
        )

    # =====================================================
    # EXTRACT DOCUMENT
    # =====================================================

    @staticmethod
    def extract_document(
        pdf_path: str
    ):

        document = fitz.open(
            pdf_path
        )

        try:

            # =============================================
            # EXTRACT PAGE-AWARE TEXT
            # =============================================

            pages = []

            full_text_parts = []

            for page_index, page in enumerate(
                document
            ):

                page_text = (
                    page.get_text(
                        "text"
                    )
                    or ""
                )

                # Keep page information even when a page
                # contains little or no extractable text.
                page_data = {
                    "page_number":
                        page_index + 1,

                    "text":
                        page_text,

                    "characters":
                        len(page_text)
                }

                pages.append(
                    page_data
                )

                if page_text:

                    full_text_parts.append(
                        page_text
                    )

            # Preserve the complete document text
            # for GROBID fallback processing and preview.
            text = "\n".join(
                full_text_parts
            )

            # =============================================
            # EMBEDDED PDF METADATA
            # =============================================

            metadata = (
                document.metadata
                or {}
            )

            # =============================================
            # FINAL RESULT
            # =============================================

            result = {

                "title":
                    metadata.get(
                        "title"
                    )
                    or "Unknown",

                "author":
                    metadata.get(
                        "author"
                    )
                    or "Unknown",

                "subject":
                    metadata.get(
                        "subject"
                    )
                    or "Unknown",

                "keywords":
                    metadata.get(
                        "keywords"
                    )
                    or "Unknown",

                # Total PDF pages
                "pages":
                    len(document),

                # Total extracted characters
                "characters":
                    len(text),

                # Complete document text
                "text":
                    text,

                # Page-aware representation
                "page_data":
                    pages
            }

            return result

        finally:

            document.close()