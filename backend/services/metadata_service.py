
import re


class MetadataService:

    # =========================================================
    # MAIN METADATA EXTRACTION
    # =========================================================

    @staticmethod
    def extract_metadata(document):
        """
        Extract metadata from research-paper PDF text.

        Supported publisher/layout families:
        - IEEE
        - MDPI
        - Frontiers
        - Springer / Nature
        - Elsevier
        - Wiley
        - ACM
        - Taylor & Francis
        - Generic fallback
        """

        text = document.get("text", "") or ""

        lines = [
            MetadataService.clean_text(line)
            for line in text.splitlines()
            if MetadataService.clean_text(line)
        ]

        doi = MetadataService.extract_doi(text)
        publisher = MetadataService.detect_publisher(
            text=text,
            doi=doi
        )

        title = "Unknown"
        author = "Unknown"

        # -----------------------------------------------------
        # Publisher-specific extraction
        # -----------------------------------------------------

        if publisher == "ieee":
            title, author = (
                MetadataService.extract_ieee_title_and_authors(
                    text,
                    lines
                )
            )

        elif publisher == "mdpi":
            title, author = (
                MetadataService.extract_mdpi_title_and_authors(
                    text,
                    lines
                )
            )

        elif publisher == "frontiers":
            title, author = (
                MetadataService.extract_frontiers_title_and_authors(
                    text,
                    lines
                )
            )

        elif publisher == "springer_nature":
            title, author = (
                MetadataService.extract_springer_title_and_authors(
                    text,
                    lines
                )
            )

        elif publisher == "elsevier":
            title, author = (
                MetadataService.extract_elsevier_title_and_authors(
                    text,
                    lines
                )
            )

        elif publisher == "wiley":
            title, author = (
                MetadataService.extract_wiley_title_and_authors(
                    text,
                    lines
                )
            )

        elif publisher == "acm":
            title, author = (
                MetadataService.extract_acm_title_and_authors(
                    text,
                    lines
                )
            )

        elif publisher == "taylor_francis":
            title, author = (
                MetadataService.extract_taylor_francis_title_and_authors(
                    text,
                    lines
                )
            )

        # -----------------------------------------------------
        # Generic fallback
        # -----------------------------------------------------

        if (
            not MetadataService.is_valid_title(title)
            or not MetadataService.is_valid_author_text(author)
        ):
            generic_title, generic_author = (
                MetadataService.extract_generic_title_and_authors(
                    text,
                    lines
                )
            )

            if not MetadataService.is_valid_title(title):
                title = generic_title

            if not MetadataService.is_valid_author_text(author):
                author = generic_author

        # -----------------------------------------------------
        # Embedded PDF metadata fallback
        # -----------------------------------------------------

        embedded_title = MetadataService.clean_text(
            document.get("title", "") or ""
        )

        embedded_author = MetadataService.clean_text(
            document.get("author", "") or ""
        )

        if (
            not MetadataService.is_valid_title(title)
            and MetadataService.is_valid_title(embedded_title)
        ):
            title = embedded_title

        if (
            not MetadataService.is_valid_author_text(author)
            and MetadataService.is_valid_author_text(
                embedded_author
            )
        ):
            author = embedded_author

        # -----------------------------------------------------
        # Final cleaning
        # -----------------------------------------------------

        if not MetadataService.is_valid_title(title):
            title = "Unknown"
        else:
            title = MetadataService.clean_title(title)

        if not MetadataService.is_valid_author_text(author):
            author = "Unknown"
        else:
            author = MetadataService.clean_authors(author)

        return {
            "title": title,
            "author": author,
            "doi": doi,
            "publication_date":
                MetadataService.extract_publication_date(text),
            "abstract":
                MetadataService.extract_abstract(text),
            "publisher": publisher
        }

    # =========================================================
    # TEXT CLEANING
    # =========================================================

    @staticmethod
    def clean_text(text):

        if not text:
            return ""

        text = text.replace("\u00ad", "")
        text = text.replace("\u200b", "")

        return re.sub(
            r"\s+",
            " ",
            text
        ).strip()

    @staticmethod
    def clean_title(title):

        if not title:
            return "Unknown"

        title = MetadataService.clean_text(title)

        # Remove common prefixes accidentally captured
        title = re.sub(
            r"^Digital Object Identifier\s+"
            r"10\.\d{4,9}/\S+\s*",
            "",
            title,
            flags=re.IGNORECASE
        )

        title = re.sub(
            r"^(?:Research Article|"
            r"Original Research|"
            r"Review Article|"
            r"Systematic Review)\s*[:\-]?\s*",
            "",
            title,
            flags=re.IGNORECASE
        )

        return title.strip(" .,:;-")

    # =========================================================
    # DOI
    # =========================================================

    @staticmethod
    def extract_doi(text):

        if not text:
            return None

        # Join DOI line breaks where possible
        searchable_text = re.sub(
            r"(10\.\d{4,9}/)\s+",
            r"\1",
            text
        )

        match = re.search(
            r"\b10\.\d{4,9}/"
            r"[-._;()/:A-Z0-9]+",
            searchable_text,
            re.IGNORECASE
        )

        if not match:
            return None

        doi = match.group(0)

        return doi.rstrip(
            ".,;:)]}"
        )

    # =========================================================
    # PUBLISHER DETECTION
    # =========================================================

    @staticmethod
    def detect_publisher(text, doi=None):

        doi_lower = (doi or "").lower()
        first_text = text[:15000].lower()

        if (
            doi_lower.startswith("10.1109/")
            or "ieee transactions on" in first_text
            or "ieee access" in first_text
            or "digital object identifier" in first_text
        ):
            return "ieee"

        if (
            doi_lower.startswith("10.3390/")
            or "mdpi.com" in first_text
            or "licensee mdpi" in first_text
        ):
            return "mdpi"

        if (
            doi_lower.startswith("10.3389/")
            or "frontiers in " in first_text
        ):
            return "frontiers"

        if (
            doi_lower.startswith("10.1007/")
            or doi_lower.startswith("10.1038/")
            or "springer nature" in first_text
            or "springerlink" in first_text
        ):
            return "springer_nature"

        if (
            doi_lower.startswith("10.1016/")
            or "elsevier" in first_text
            or "sciencedirect" in first_text
        ):
            return "elsevier"

        if (
            doi_lower.startswith("10.1002/")
            or doi_lower.startswith("10.1111/")
            or "wiley" in first_text
        ):
            return "wiley"

        if (
            doi_lower.startswith("10.1145/")
            or "association for computing machinery"
            in first_text
            or "acm.org" in first_text
        ):
            return "acm"

        if (
            doi_lower.startswith("10.1080/")
            or "taylor & francis" in first_text
            or "tandfonline" in first_text
        ):
            return "taylor_francis"

        return "generic"

    # =========================================================
    # PUBLICATION DATE
    # =========================================================

    @staticmethod
    def extract_publication_date(text):

        patterns = [

            # IEEE
            r"date of publication\s+"
            r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})",

            # Published: 15 February 2025
            r"\bPublished\s*:\s*"
            r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})",

            # Published online: 15 February 2025
            r"\bPublished\s+online\s*:?\s*"
            r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})",

            # Online publication date
            r"\bOnline\s+publication\s*:?\s*"
            r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})",

            # First published
            r"\bFirst\s+published\s*:?\s*"
            r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})",

            # YYYY-MM-DD
            r"\bPublished\s*:?\s*"
            r"(\d{4}-\d{2}-\d{2})",

            # Month DD, YYYY
            r"\bPublished\s*:?\s*"
            r"([A-Za-z]+\s+\d{1,2},\s+\d{4})"
        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                text[:30000],
                re.IGNORECASE
            )

            if match:
                return MetadataService.clean_text(
                    match.group(1)
                )

        return None

    # =========================================================
    # ABSTRACT
    # =========================================================

    @staticmethod
    def extract_abstract(text):

        if not text:
            return None

        patterns = [

            # IEEE
            r"\bAbstract\s*[—\-:]\s*"
            r"(.*?)"
            r"\bIndex Terms\s*[—\-:]",

            # Abstract -> Keywords
            r"\bAbstract\s*:?\s*"
            r"(.*?)"
            r"\bKeywords?\s*[:—\-]",

            # Abstract -> numbered introduction
            r"\bAbstract\s*:?\s*"
            r"(.*?)"
            r"\b(?:1\.?\s+|I\.?\s+)"
            r"Introduction\b",

            # Abstract -> Introduction
            r"\bAbstract\s*:?\s*"
            r"(.*?)"
            r"\bIntroduction\b"
        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                text,
                re.IGNORECASE | re.DOTALL
            )

            if not match:
                continue

            abstract = MetadataService.clean_text(
                match.group(1)
            )

            abstract = re.sub(
                r"^[\s:;.\-—]+",
                "",
                abstract
            )

            if 100 <= len(abstract) <= 15000:
                return abstract

        return None

    # =========================================================
    # IEEE
    # =========================================================
    @staticmethod
    def extract_ieee_title_and_authors(
        text,
        lines
):

        first_lines = lines[:120]

        # Find start after DOI
        start_index = 0

        for i, line in enumerate(first_lines):

            if re.search(
                r"Digital Object Identifier",
                line,
                re.IGNORECASE
            ):
                start_index = i + 1
                break


        # Stop before Abstract
        abstract_index = len(first_lines)

        for i, line in enumerate(first_lines):

            if re.match(
                r"^Abstract\b",
                line,
                re.IGNORECASE
            ):
                abstract_index = i
                break


        block = first_lines[
            start_index:abstract_index
        ]


        if not block:
            return "Unknown", "Unknown"


        # -----------------------------------------------------
        # Find author start
        # IEEE authors usually appear after title
        # -----------------------------------------------------

        author_start = None

        for i, line in enumerate(block):

            cleaned = MetadataService.clean_text(line)


            # remove pure affiliation numbers
            if re.fullmatch(
                r"\d+[, ]*",
                cleaned
            ):
                continue


            # IEEE author indicators
            if (
                MetadataService.is_name_like(
                    cleaned
                )
                or re.search(
                    r"\bAND\b",
                    cleaned,
                    re.IGNORECASE
                )
            ):

                # Avoid title sentences
                if len(cleaned.split()) <= 8:
                    author_start = i
                    break



        if author_start is None:
            return (
                MetadataService.extract_generic_title_and_authors(
                    text,
                    lines
                )
            )


        # -----------------------------------------------------
        # Title
        # -----------------------------------------------------

        title_lines = block[:author_start]


        title_lines = [
            x for x in title_lines
            if not MetadataService.is_metadata_line(x)
        ]


        title = MetadataService.clean_title(
            " ".join(title_lines)
        )


        # -----------------------------------------------------
        # Authors
        # -----------------------------------------------------

        author_parts = []


        for line in block[author_start:]:

            cleaned = MetadataService.clean_text(
                line
            )


            # remove standalone affiliation numbers
            if re.fullmatch(
                r"\d+",
                cleaned
            ):
                continue


            # stop at university section
            if MetadataService.is_affiliation_line(
                cleaned
            ):
                break


            author_parts.append(
                cleaned
            )


        author_raw = " ".join(
            author_parts
        )


        # Fix IEEE extraction:

        # Remove numbers attached to names
        author_raw = re.sub(
            r"([A-Za-z])\d+",
            r"\1",
            author_raw
        )


        # Remove leading numbers
        author_raw = re.sub(
            r"\b\d+\s*,\s*",
            "",
            author_raw
        )


        author_raw = re.sub(
            r"\s+\bAND\b\s+",
            ", ",
            author_raw,
            flags=re.IGNORECASE
        )


        author = MetadataService.clean_authors(
            author_raw
        )


        return (
            title,
            author
        )
        
    
    # =========================================================
    # MDPI
    # =========================================================

    @staticmethod
    def extract_mdpi_title_and_authors(
        text,
        lines
    ):

        first_text = text[:30000]

        # Citation block is often highly reliable
        citation_match = re.search(
            r"\bCitation\s*:\s*"
            r"(.*?)"
            r"(?:Copyright\s*:|"
            r"Academic Editor|"
            r"Abstract\s*:)",
            first_text,
            re.IGNORECASE | re.DOTALL
        )

        if citation_match:

            citation = MetadataService.clean_text(
                citation_match.group(1)
            )

            title = (
                MetadataService
                .extract_title_from_citation(
                    citation
                )
            )

            authors = (
                MetadataService
                .extract_authors_from_citation(
                    citation
                )
            )

            if MetadataService.is_valid_title(title):
                return title, authors

        return (
            MetadataService
            .extract_generic_title_and_authors(
                text,
                lines,
                extra_skip=[
                    r"^Academic Editors?:",
                    r"^Disclaimer",
                    r"^Copyright:",
                    r"^Citation:"
                ]
            )
        )

    # =========================================================
    # FRONTIERS
    # =========================================================

    @staticmethod
    def extract_frontiers_title_and_authors(
        text,
        lines
    ):

        first_lines = lines[:250]

        # Frontiers commonly places the title after
        # citation/editorial information.

        skip_until = 0

        for i, line in enumerate(first_lines):

            if re.match(
                r"^Citation\s*:",
                line,
                re.IGNORECASE
            ):
                skip_until = i + 1

        # Try title before Abstract
        abstract_index = None

        for i, line in enumerate(first_lines):

            if re.match(
                r"^Abstract\b",
                line,
                re.IGNORECASE
            ):
                abstract_index = i
                break

        if abstract_index is not None:

            block_start = max(
                skip_until,
                abstract_index - 30
            )

            block = first_lines[
                block_start:abstract_index
            ]

            title, author = (
                MetadataService
                .extract_title_author_from_block(
                    block,
                    publisher="frontiers"
                )
            )

            if MetadataService.is_valid_title(title):
                return title, author

        return (
            MetadataService
            .extract_generic_title_and_authors(
                text,
                lines
            )
        )

    # =========================================================
    # SPRINGER / NATURE
    # =========================================================

    @staticmethod
    def extract_springer_title_and_authors(
        text,
        lines
    ):

        first_lines = lines[:180]

        # Prefer region before Abstract
        abstract_index = None

        for i, line in enumerate(first_lines):

            if re.match(
                r"^Abstract\b",
                line,
                re.IGNORECASE
            ):
                abstract_index = i
                break

        if abstract_index is not None:

            block = first_lines[
                max(0, abstract_index - 35):
                abstract_index
            ]

            result = (
                MetadataService
                .extract_title_author_from_block(
                    block,
                    publisher="springer"
                )
            )

            if MetadataService.is_valid_title(
                result[0]
            ):
                return result

        return (
            MetadataService
            .extract_generic_title_and_authors(
                text,
                lines
            )
        )

    # =========================================================
    # ELSEVIER
    # =========================================================

    @staticmethod
    def extract_elsevier_title_and_authors(
        text,
        lines
    ):

        return (
            MetadataService
            .extract_generic_title_and_authors(
                text,
                lines,
                extra_skip=[
                    r"^Contents lists available",
                    r"^ScienceDirect$",
                    r"^journal homepage",
                    r"^Elsevier"
                ]
            )
        )

    # =========================================================
    # WILEY
    # =========================================================

    @staticmethod
    def extract_wiley_title_and_authors(
        text,
        lines
    ):

        return (
            MetadataService
            .extract_generic_title_and_authors(
                text,
                lines,
                extra_skip=[
                    r"^Wiley$",
                    r"^Received:",
                    r"^Revised:",
                    r"^Accepted:"
                ]
            )
        )

    # =========================================================
    # ACM
    # =========================================================

    @staticmethod
    def extract_acm_title_and_authors(
        text,
        lines
    ):

        return (
            MetadataService
            .extract_generic_title_and_authors(
                text,
                lines,
                extra_skip=[
                    r"^ACM Reference Format",
                    r"^CCS Concepts",
                    r"^Permission to make"
                ]
            )
        )

    # =========================================================
    # TAYLOR & FRANCIS
    # =========================================================

    @staticmethod
    def extract_taylor_francis_title_and_authors(
        text,
        lines
    ):

        return (
            MetadataService
            .extract_generic_title_and_authors(
                text,
                lines,
                extra_skip=[
                    r"^Taylor & Francis",
                    r"^ARTICLE HISTORY",
                    r"^Received",
                    r"^Accepted"
                ]
            )
        )

    # =========================================================
    # GENERIC EXTRACTION
    # =========================================================

    @staticmethod
    def extract_generic_title_and_authors(
        text,
        lines,
        extra_skip=None
    ):

        first_lines = lines[:220]

        skip_patterns = [
            r"^ORIGINAL RESEARCH$",
            r"^RESEARCH ARTICLE$",
            r"^ORIGINAL ARTICLE$",
            r"^REVIEW$",
            r"^REVIEW ARTICLE$",
            r"^SYSTEMATIC REVIEW$",
            r"^OPEN ACCESS$",
            r"^Academic Editors?:",
            r"^Published:",
            r"^Received:",
            r"^Revised:",
            r"^Accepted:",
            r"^doi:",
            r"^Digital Object Identifier",
            r"^Citation:",
            r"^Edited by:",
            r"^Reviewed by:",
            r"^\*?Correspondence:",
            r"^Copyright:",
            r"^Frontiers in",
            r"^www\.",
            r"^https?://",
            r"^Volume\s+\d+",
            r"^Article\s+\d+",
            r"^ISSN",
            r"^Publisher"
        ]

        if extra_skip:
            skip_patterns.extend(extra_skip)

        # -----------------------------------------------------
        # Locate Abstract
        # -----------------------------------------------------

        abstract_index = None

        for i, line in enumerate(first_lines):

            if re.match(
                r"^Abstract\b",
                line,
                re.IGNORECASE
            ):
                abstract_index = i
                break

        search_end = (
            abstract_index
            if abstract_index is not None
            else min(120, len(first_lines))
        )

        # -----------------------------------------------------
        # Find title candidate
        # -----------------------------------------------------

        title_index = None

        for i in range(search_end):

            line = first_lines[i]

            if MetadataService.should_skip_line(
                line,
                skip_patterns
            ):
                continue

            if not MetadataService.is_valid_title(
                line
            ):
                continue

            # Avoid selecting obvious author lines
            if MetadataService.is_strong_author_line(
                line
            ):
                continue

            title_index = i
            break

        if title_index is None:
            return "Unknown", "Unknown"

        # -----------------------------------------------------
        # Build multiline title
        # -----------------------------------------------------

        title_parts = [
            first_lines[title_index]
        ]

        current = title_index + 1

        while (
            current < search_end
            and len(title_parts) < 5
        ):

            line = first_lines[current]

            if MetadataService.should_skip_line(
                line,
                skip_patterns
            ):
                break

            if MetadataService.is_strong_author_line(
                line
            ):
                break

            if MetadataService.is_affiliation_line(
                line
            ):
                break

            if MetadataService.is_section_heading(
                line
            ):
                break

            # Short continuation lines are common
            if 3 <= len(line) <= 250:
                title_parts.append(line)
                current += 1
            else:
                break

        title = MetadataService.clean_title(
            " ".join(title_parts)
        )

        # -----------------------------------------------------
        # Extract author block
        # -----------------------------------------------------

        author_lines = []

        for i in range(
            current,
            min(
                current + 15,
                search_end
            )
        ):

            line = first_lines[i]

            if MetadataService.is_affiliation_line(
                line
            ):
                break

            if MetadataService.is_section_heading(
                line
            ):
                break

            if MetadataService.is_metadata_line(
                line
            ):
                break

            if "@" in line:
                break

            if (
                MetadataService.is_strong_author_line(
                    line
                )
                or MetadataService
                .is_possible_author_continuation(
                    line
                )
            ):
                author_lines.append(line)
            else:
                break

        author = "Unknown"

        if author_lines:
            candidate = MetadataService.clean_authors(
                " ".join(author_lines)
            )

            if MetadataService.is_valid_author_text(
                candidate
            ):
                author = candidate

        return title, author

    # =========================================================
    # TITLE/AUTHOR EXTRACTION FROM A CLEAN BLOCK
    # =========================================================

    @staticmethod
    def extract_title_author_from_block(
        lines,
        publisher=None
    ):

        if not lines:
            return "Unknown", "Unknown"

        # Remove obvious metadata and affiliation lines
        usable = []

        for line in lines:

            if MetadataService.is_metadata_line(line):
                continue

            if MetadataService.is_affiliation_line(line):
                break

            usable.append(line)

        if not usable:
            return "Unknown", "Unknown"

        # Find first strong author line
        author_index = None

        for i, line in enumerate(usable):

            if MetadataService.is_strong_author_line(
                line
            ):
                author_index = i
                break

        if author_index is None:
            return "Unknown", "Unknown"

        title_lines = usable[:author_index]

        # Remove remaining header noise
        title_lines = [
            line
            for line in title_lines
            if MetadataService.is_valid_title(line)
        ]

        if not title_lines:
            return "Unknown", "Unknown"

        # Usually use the last few lines before authors
        title = MetadataService.clean_title(
            " ".join(title_lines[-5:])
        )

        author_lines = []

        for line in usable[
            author_index:
            author_index + 10
        ]:

            if MetadataService.is_affiliation_line(
                line
            ):
                break

            if MetadataService.is_section_heading(
                line
            ):
                break

            if (
                MetadataService.is_strong_author_line(
                    line
                )
                or MetadataService
                .is_possible_author_continuation(
                    line
                )
            ):
                author_lines.append(line)
            else:
                break

        author = MetadataService.clean_authors(
            " ".join(author_lines)
        )

        if not MetadataService.is_valid_author_text(
            author
        ):
            author = "Unknown"

        return title, author

    # =========================================================
    # CITATION HELPERS
    # =========================================================

    @staticmethod
    def extract_title_from_citation(citation):

        if not citation:
            return "Unknown"

        # Remove citation-style author entries:
        # Surname, A.; Surname, B.;
        cleaned = re.sub(
            r"^(?:"
            r"[A-ZÀ-ÖØ-Ý]"
            r"[A-Za-zÀ-ÖØ-öø-ÿ'’\-]+"
            r",\s*"
            r"(?:[A-Z]\.)+"
            r"\s*;?\s*"
            r")+",
            "",
            citation
        ).strip()

        # Remove journal/year suffix where possible
        cleaned = re.split(
            r"\.\s+"
            r"(?:[A-Z][A-Za-z.& ]{1,40})"
            r"\s+\d{4}\s*,",
            cleaned,
            maxsplit=1
        )[0]

        return MetadataService.clean_title(
            cleaned
        )

    @staticmethod
    def extract_authors_from_citation(citation):

        if not citation:
            return "Unknown"

        matches = re.findall(
            r"([A-ZÀ-ÖØ-Ý]"
            r"[A-Za-zÀ-ÖØ-öø-ÿ'’\-]+"
            r",\s*"
            r"(?:[A-Z]\.)+)",
            citation
        )

        if not matches:
            return "Unknown"

        return ", ".join(matches)

    # =========================================================
    # AUTHOR DETECTION
    # =========================================================

    @staticmethod
    def is_strong_author_line(line):
        """
        Conservative author detection.

        Unlike the previous implementation,
        a comma alone does NOT make a line
        an author line.
        """

        if not line:
            return False

        if len(line) > 500:
            return False

        if MetadataService.is_metadata_line(line):
            return False

        if MetadataService.is_affiliation_line(line):
            return False

        # IEEE membership markers
        if re.search(
            r"\b(?:Graduate Student Member|"
            r"Student Member|Senior Member|"
            r"Fellow|Member),?\s*IEEE\b",
            line,
            re.IGNORECASE
        ):
            return True

        # Multiple names separated by commas / AND
        if re.search(
            r"\bAND\b",
            line,
            re.IGNORECASE
        ):
            return True

        # Author superscript markers
        if re.search(
            r"[A-Za-zÀ-ÖØ-öø-ÿ]"
            r"\s*[,*†‡]\s*"
            r"(?:[A-ZÀ-ÖØ-Ý]|$)",
            line
        ):
            return True

        # Several comma-separated short name-like segments
        parts = [
            part.strip()
            for part in line.split(",")
            if part.strip()
        ]

        if len(parts) >= 2:

            name_like = sum(
                1
                for part in parts
                if MetadataService.is_name_like(part)
            )

            if name_like >= 2:
                return True

        # A single normal full name
        if MetadataService.is_name_like(line):
            return True

        return False

    @staticmethod
    def is_possible_author_continuation(line):

        if not line:
            return False

        if len(line) > 300:
            return False

        if MetadataService.is_affiliation_line(line):
            return False

        if MetadataService.is_metadata_line(line):
            return False

        if MetadataService.is_section_heading(line):
            return False

        return MetadataService.is_name_like(line)

    @staticmethod
    def is_name_like(text):

        text = MetadataService.clean_text(text)

        # Remove common author decorations
        text = re.sub(
            r"\([^)]*IEEE[^)]*\)",
            "",
            text,
            flags=re.IGNORECASE
        )

        text = re.sub(
            r"[*†‡\d]+",
            " ",
            text
        )

        text = MetadataService.clean_text(text)

        words = re.findall(
            r"[A-Za-zÀ-ÖØ-öø-ÿ]"
            r"[A-Za-zÀ-ÖØ-öø-ÿ'’\-]*",
            text
        )

        if not (2 <= len(words) <= 20):
            return False

        # Reject sentence-like language
        sentence_words = {
            "the",
            "this",
            "that",
            "these",
            "those",
            "can",
            "could",
            "may",
            "might",
            "using",
            "used",
            "study",
            "results",
            "method",
            "methods",
            "research",
            "task",
            "model",
            "data",
            "proposed",
            "approach",
            "performance",
            "learning",
            "system"
        }

        lower_words = {
            word.lower()
            for word in words
        }

        if len(
            lower_words.intersection(
                sentence_words
            )
        ) >= 2:
            return False

        return True

    # =========================================================
    # AFFILIATION / METADATA / SECTION DETECTION
    # =========================================================

    @staticmethod
    def is_affiliation_line(line):

        if not line:
            return False

        return bool(
            re.search(
                r"^(?:\d+[,\d]*\s*)?"
                r"(?:School|Department|Faculty|"
                r"Institute|University|College|"
                r"Laboratory|Lab\b|Centre|Center|"
                r"Key Laboratory|Research Center|"
                r"Research Centre|Hospital|"
                r"Academy|Division)\b",
                line,
                re.IGNORECASE
            )
        )

    @staticmethod
    def is_metadata_line(line):

        if not line:
            return False

        patterns = [
            r"^Received\b",
            r"^Revised\b",
            r"^Accepted\b",
            r"^Published\b",
            r"^Citation\b",
            r"^Copyright\b",
            r"^Academic Editors?\b",
            r"^Edited by\b",
            r"^Reviewed by\b",
            r"^\*?Correspondence\b",
            r"^Digital Object Identifier\b",
            r"^doi\s*:",
            r"^https?://",
            r"^www\.",
            r"^ISSN\b",
            r"^Volume\b",
            r"^Article\b"
        ]

        return any(
            re.search(
                pattern,
                line,
                re.IGNORECASE
            )
            for pattern in patterns
        )

    @staticmethod
    def is_section_heading(line):

        normalized = (
            MetadataService.clean_text(line)
            .upper()
        )

        headings = {
            "ABSTRACT",
            "INTRODUCTION",
            "I. INTRODUCTION",
            "1. INTRODUCTION",
            "KEYWORDS",
            "KEY WORDS",
            "INDEX TERMS",
            "BACKGROUND",
            "METHODS",
            "MATERIALS AND METHODS"
        }

        return normalized in headings

    @staticmethod
    def should_skip_line(
        line,
        skip_patterns
    ):

        if not line:
            return True

        if any(
            re.search(
                pattern,
                line,
                re.IGNORECASE
            )
            for pattern in skip_patterns
        ):
            return True

        if (
            "@" in line
            or line.lower().startswith("http")
            or "www." in line.lower()
        ):
            return True

        # Page-number-only lines
        if re.fullmatch(
            r"\d+",
            line
        ):
            return True

        return False

    # =========================================================
    # VALIDATION
    # =========================================================

    @staticmethod
    def is_valid_title(title):

        if not title:
            return False

        title = MetadataService.clean_text(title)

        if title.lower() == "unknown":
            return False

        if not (15 <= len(title) <= 600):
            return False

        if MetadataService.is_metadata_line(title):
            return False

        if MetadataService.is_affiliation_line(title):
            return False

        if "@" in title:
            return False

        letter_count = len(
            re.findall(
                r"[A-Za-zÀ-ÖØ-öø-ÿ]",
                title
            )
        )

        return letter_count >= 12

    @staticmethod
    def is_valid_author_text(author):

        if not author:
            return False

        author = MetadataService.clean_text(
            author
        )

        if author.lower() == "unknown":
            return False

        if not (3 <= len(author) <= 1000):
            return False

        if MetadataService.is_affiliation_line(
            author
        ):
            return False

        # Reject obvious prose
        prose_patterns = [
            r"\bthe task\b",
            r"\bthe study\b",
            r"\bthis study\b",
            r"\bthe results\b",
            r"\bthe proposed\b",
            r"\bcan lead to\b",
            r"\bwe propose\b",
            r"\bin this paper\b"
        ]

        if any(
            re.search(
                pattern,
                author,
                re.IGNORECASE
            )
            for pattern in prose_patterns
        ):
            return False

        return True

    # =========================================================
    # CLEAN AUTHORS
    # =========================================================

    @staticmethod
    def clean_authors(author_text):

        if not author_text:
            return "Unknown"

        author_text = MetadataService.clean_text(
            author_text
        )

        # Remove IEEE membership labels
        author_text = re.sub(
            r",?\s*\("
            r"[^)]*IEEE[^)]*"
            r"\)",
            "",
            author_text,
            flags=re.IGNORECASE
        )

        # Remove common standalone IEEE labels
        author_text = re.sub(
            r",?\s*"
            r"(?:Graduate Student Member|"
            r"Student Member|Senior Member|"
            r"Member|Fellow),?\s*IEEE",
            "",
            author_text,
            flags=re.IGNORECASE
        )

        # Remove affiliation superscripts/numbers
        author_text = re.sub(
            r"(?<=[A-Za-zÀ-ÖØ-öø-ÿ])"
            r"\d+(?:,\d+)*",
            "",
            author_text
        )

        # Remove symbols
        author_text = re.sub(
            r"[*†‡]+",
            "",
            author_text
        )

        # Replace AND with comma
        author_text = re.sub(
            r"\s+\bAND\b\s+",
            ", ",
            author_text,
            flags=re.IGNORECASE
        )

        # Normalize commas
        author_text = re.sub(
            r"\s*,\s*",
            ", ",
            author_text
        )

        author_text = re.sub(
            r"(?:,\s*){2,}",
            ", ",
            author_text
        )

        author_text = MetadataService.clean_text(
            author_text
        )

        return author_text.strip(
            " ,;"
        )

