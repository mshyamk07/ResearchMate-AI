import re


class ChunkService:

    CHUNK_SIZE = 1000
    OVERLAP = 200

    # =====================================================
    # DETECT END SECTIONS
    # =====================================================

    @classmethod
    def is_end_section(cls, text: str):
        """
        Detect sections after which the main research-paper
        content should no longer be chunked.
        """

        if not text:
            return False

        normalized = re.sub(
            r"\s+",
            " ",
            text
        ).strip().lower()

        patterns = [
            r"^references$",
            r"^[ivxlcdm]+\.\s*references$",
            r"^\d+\.?\s*references$",

            r"^bibliography$",
            r"^[ivxlcdm]+\.\s*bibliography$",

            r"^acknowledg(e)?ments?$",
            r"^[ivxlcdm]+\.\s*acknowledg(e)?ments?$",

            r"^appendix$",
            r"^[ivxlcdm]+\.\s*appendix$",

            r"^funding$",

            r"^conflicts?\s+of\s+interest$"
        ]

        return any(
            re.fullmatch(
                pattern,
                normalized,
                flags=re.IGNORECASE
            )
            for pattern in patterns
        )

    # =====================================================
    # CLEAN PAGE TEXT
    # =====================================================

    @classmethod
    def clean_text(cls, text: str):
        """
        Clean extracted PDF text while preserving
        paragraph and section boundaries.
        """

        if not text:
            return ""

        # Normalize Windows line endings
        text = text.replace(
            "\r\n",
            "\n"
        )

        text = text.replace(
            "\r",
            "\n"
        )

        # Remove excessive spaces and tabs
        text = re.sub(
            r"[ \t]+",
            " ",
            text
        )

        # Remove spaces before newlines
        text = re.sub(
            r" +\n",
            "\n",
            text
        )

        # Limit excessive blank lines
        text = re.sub(
            r"\n{3,}",
            "\n\n",
            text
        )

        return text.strip()

    # =====================================================
    # REMOVE REFERENCES FROM PAGE-AWARE DATA
    # =====================================================

    @classmethod
    def remove_end_sections(
        cls,
        page_data
    ):
        """
        Keep page information while removing references
        and other unwanted ending sections.
        """

        cleaned_pages = []

        stop_processing = False

        for page in page_data:

            if stop_processing:
                break

            page_number = page.get(
                "page_number",
                0
            )

            text = cls.clean_text(
                page.get(
                    "text",
                    ""
                )
            )

            if not text:
                continue

            lines = text.split("\n")

            kept_lines = []

            for line in lines:

                line = line.strip()

                if not line:
                    kept_lines.append("")
                    continue

                if cls.is_end_section(line):

                    stop_processing = True
                    break

                kept_lines.append(
                    line
                )

            cleaned_text = "\n".join(
                kept_lines
            ).strip()

            if cleaned_text:

                cleaned_pages.append({
                    "page_number":
                        page_number,

                    "text":
                        cleaned_text
                })

        return cleaned_pages

    # =====================================================
    # SPLIT TEXT INTO CHUNKS
    # =====================================================

    @classmethod
    def split_page_text(
        cls,
        text: str
    ):
        """
        Split one page into overlapping chunks.

        Attempts to avoid cutting directly in the
        middle of a word where possible.
        """

        chunks = []

        start = 0

        text_length = len(text)

        while start < text_length:

            end = min(
                start + cls.CHUNK_SIZE,
                text_length
            )

            # Try to end at a natural boundary
            if end < text_length:

                search_start = max(
                    start,
                    end - 200
                )

                boundary_text = text[
                    search_start:end
                ]

                possible_boundaries = [
                    boundary_text.rfind(
                        "\n\n"
                    ),
                    boundary_text.rfind(
                        ". "
                    ),
                    boundary_text.rfind(
                        "\n"
                    ),
                    boundary_text.rfind(
                        " "
                    )
                ]

                best_boundary = max(
                    possible_boundaries
                )

                if best_boundary != -1:

                    end = (
                        search_start
                        + best_boundary
                        + 1
                    )

            chunk = text[
                start:end
            ].strip()

            if chunk:

                chunks.append(
                    chunk
                )

            if end >= text_length:
                break

            next_start = (
                end - cls.OVERLAP
            )

            # Prevent infinite loops
            if next_start <= start:

                next_start = end

            start = next_start

        return chunks

    # =====================================================
    # CREATE PAGE-AWARE CHUNKS
    # =====================================================

    @classmethod
    def chunk_pages(
        cls,
        page_data
    ):
        """
        Create page-aware chunks.

        Each chunk contains:
        - chunk_number
        - page_number
        - content
        """

        cleaned_pages = (
            cls.remove_end_sections(
                page_data
            )
        )

        chunks = []

        chunk_number = 0

        total_characters = 0

        for page in cleaned_pages:

            page_number = page[
                "page_number"
            ]

            page_text = page[
                "text"
            ]

            total_characters += len(
                page_text
            )

            page_chunks = (
                cls.split_page_text(
                    page_text
                )
            )

            for content in page_chunks:

                chunks.append({

                    "chunk_number":
                        chunk_number,

                    "page_number":
                        page_number,

                    "content":
                        content
                })

                chunk_number += 1

        print("=" * 60)

        print(
            "DOCUMENT LENGTH AFTER CLEANING:",
            total_characters
        )

        print(
            "PAGES USED:",
            len(cleaned_pages)
        )

        print(
            "TOTAL CHUNKS:",
            len(chunks)
        )

        print("=" * 60)

        return chunks

    # =====================================================
    # LEGACY TEXT CHUNKING
    # =====================================================

    @classmethod
    def chunk_text(
        cls,
        text: str
    ):
        """
        Legacy fallback for code that still provides
        one complete text string.

        Returns plain strings for backward compatibility.
        """

        text = cls.clean_text(
            text
        )

        chunks = cls.split_page_text(
            text
        )

        print(
            f"✅ Total Chunks: {len(chunks)}"
        )

        return chunks