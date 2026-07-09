import re


class ChunkService:

    CHUNK_SIZE = 1000
    OVERLAP = 200

    @classmethod
    def remove_references(cls, text: str):
        """
        Remove everything from References/Bibliography onwards.
        Works for most IEEE papers.
        """

        patterns = [

            # REFERENCES
            r"\n\s*references\s*\n",
            r"\n\s*[IVX]+\.\s*references\s*\n",
            r"\n\s*\d+\.\s*references\s*\n",

            # BIBLIOGRAPHY
            r"\n\s*bibliography\s*\n",

            # ACKNOWLEDGMENT
            r"\n\s*acknowledg(e)?ments?\s*\n",
            r"\n\s*[IVX]+\.\s*acknowledg(e)?ments?\s*\n",

            # FUNDING
            r"\n\s*funding\s*\n",

            # APPENDIX
            r"\n\s*appendix\s*\n",
            r"\n\s*[IVX]+\.\s*appendix\s*\n",

            # CONFLICT OF INTEREST
            r"\n\s*conflict(s)? of interest\s*\n"
        ]

        lower = text.lower()

        cut = len(text)

        for pattern in patterns:

            match = re.search(pattern, lower, flags=re.MULTILINE)

            if match:
                cut = min(cut, match.start())

        cleaned = text[:cut]

        return cleaned.strip()

    @classmethod
    def chunk_text(cls, text: str):
        """
        Clean paper and split into overlapping chunks.
        """

        # Remove unwanted ending sections
        text = cls.remove_references(text)

        print("=" * 60)
        print("DOCUMENT LENGTH AFTER CLEANING:", len(text))
        print("=" * 60)

        chunks = []

        start = 0

        while start < len(text):

            end = start + cls.CHUNK_SIZE

            chunks.append(text[start:end])

            start += cls.CHUNK_SIZE - cls.OVERLAP

        print(f"✅ Total Chunks: {len(chunks)}")

        return chunks