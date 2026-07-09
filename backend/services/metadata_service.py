import re


class MetadataService:

    @staticmethod
    def extract_metadata(document):

        text = document["text"]

        metadata = {
            "title": "Unknown",
            "author": "Unknown",
            "doi": None,
            "publication_date": None,
            "abstract": None
        }

        # ===================================================
        # TITLE
        # ===================================================

        lines = [line.strip() for line in text.split("\n") if line.strip()]

        for i, line in enumerate(lines):

            # Skip header lines
            if (
                "Received" in line
                or "Digital Object Identifier" in line
                or "RESEARCH ARTICLE" in line.upper()
            ):
                continue

            if (
                len(line) > 25
                and len(line) < 220
                and not line.startswith("http")
            ):
                metadata["title"] = line

            # -------------------------
            # AUTHORS
            # -------------------------

            author_lines = []

            for j in range(i + 1, min(i + 6, len(lines))):

                line = lines[j]

                # stop once affiliations start
                if line.startswith("1") or line.startswith("School") or line.startswith("College"):
                    break

                author_lines.append(line)

            author_text = " ".join(author_lines)

            author_text = re.sub(r"\d+", "", author_text)
            author_text = re.sub(r"\([^)]*\)", "", author_text)
            author_text = author_text.replace("*", "")
            author_text = author_text.replace("AND", ",")
            author_text = re.sub(r"\s+", " ", author_text)

            metadata["author"] = author_text.strip(" ,")

        # ===================================================
        # DOI
        # ===================================================

        doi = re.search(
            r"10\.\d{4,9}/[-._;()/:A-Z0-9]+",
            text,
            re.IGNORECASE,
        )

        if doi:
            metadata["doi"] = doi.group(0)

        # ===================================================
        # PUBLICATION DATE
        # ===================================================

        date = re.search(
            r"Received\s+\d+\s+\w+\s+\d{4}",
            text,
            re.IGNORECASE,
        )

        if date:
            metadata["publication_date"] = date.group(0)

        # ===================================================
        # ABSTRACT
        # ===================================================

        abstract = re.search(
            r"ABSTRACT(.*?)(INDEX TERMS|KEYWORDS)",
            text,
            re.IGNORECASE | re.DOTALL,
        )

        if abstract:

            abs_text = abstract.group(1)

            abs_text = re.sub(r"\s+", " ", abs_text).strip()

            metadata["abstract"] = abs_text

        return metadata