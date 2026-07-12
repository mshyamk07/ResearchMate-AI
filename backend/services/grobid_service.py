
import re
from datetime import datetime

import requests
from lxml import etree


class GrobidService:

    # =========================================================
    # GROBID CONFIGURATION
    # =========================================================

    GROBID_BASE_URL = "http://localhost:8070"

    GROBID_URL = (
        f"{GROBID_BASE_URL}/api/processFulltextDocument"
    )

    HEALTH_URL = (
        f"{GROBID_BASE_URL}/api/isalive"
    )

    REQUEST_TIMEOUT = 180


    # =========================================================
    # CHECK WHETHER GROBID IS RUNNING
    # =========================================================

    @staticmethod
    def is_available():
        """
        Check whether the local GROBID Docker service
        is currently available.
        """

        try:

            response = requests.get(
                GrobidService.HEALTH_URL,
                timeout=5
            )

            return (
                response.status_code == 200
                and response.text.strip().lower() == "true"
            )

        except requests.RequestException:

            return False


    # =========================================================
    # EXTRACT STRUCTURED METADATA
    # =========================================================

    @staticmethod
    def extract_metadata(
        pdf_path: str,
        document_text: str = ""
    ):
        """
        Send a research-paper PDF to GROBID and extract
        structured scholarly metadata from the returned
        TEI XML.

        Returns:
            {
                "title": str,
                "author": str,
                "doi": str | None,
                "publication_date": str | None,
                "abstract": str | None
            }
        """

        # -----------------------------------------------------
        # 1. CHECK GROBID AVAILABILITY
        # -----------------------------------------------------

        if not GrobidService.is_available():

            raise ConnectionError(
                "GROBID service is not available at "
                f"{GrobidService.GROBID_BASE_URL}. "
                "Make sure the Docker container is running."
            )


        # -----------------------------------------------------
        # 2. SEND PDF TO GROBID
        # -----------------------------------------------------

        try:

            with open(
                pdf_path,
                "rb"
            ) as pdf_file:

                response = requests.post(
                    GrobidService.GROBID_URL,

                    files={
                        "input": (
                            "paper.pdf",
                            pdf_file,
                            "application/pdf"
                        )
                    },

                    data={
                        "consolidateHeader": "1",
                        "consolidateCitations": "0",
                        "includeRawCitations": "0",
                        "includeRawAffiliations": "0"
                    },

                    timeout=(
                        10,
                        GrobidService.REQUEST_TIMEOUT
                    )
                )

        except FileNotFoundError as error:

            raise FileNotFoundError(
                f"PDF file not found: {pdf_path}"
            ) from error

        except requests.Timeout as error:

            raise TimeoutError(
                "GROBID metadata extraction timed out."
            ) from error

        except requests.RequestException as error:

            raise ConnectionError(
                "Failed to communicate with GROBID."
            ) from error


        # -----------------------------------------------------
        # 3. VALIDATE GROBID RESPONSE
        # -----------------------------------------------------

        if response.status_code != 200:

            raise RuntimeError(
                "GROBID returned HTTP "
                f"{response.status_code}: "
                f"{response.text[:300]}"
            )

        if not response.content:

            raise RuntimeError(
                "GROBID returned an empty response."
            )


        # -----------------------------------------------------
        # 4. PARSE TEI XML
        # -----------------------------------------------------

        try:

            root = etree.fromstring(
                response.content
            )

        except etree.XMLSyntaxError as error:

            raise ValueError(
                "GROBID returned invalid TEI XML."
            ) from error


        namespaces = {
            "tei":
                "http://www.tei-c.org/ns/1.0"
        }


        # =====================================================
        # TITLE
        # =====================================================

        title_nodes = root.xpath(
            "//tei:teiHeader"
            "//tei:titleStmt"
            "/tei:title[@type='main']"
            "//text()",
            namespaces=namespaces
        )

        title = GrobidService.clean_join(
            title_nodes
        )


        # =====================================================
        # AUTHORS
        # =====================================================

        authors = []

        author_nodes = root.xpath(
            "//tei:teiHeader"
            "//tei:sourceDesc"
            "//tei:author",
            namespaces=namespaces
        )

        for author_node in author_nodes:

            forenames = author_node.xpath(
                ".//tei:forename/text()",
                namespaces=namespaces
            )

            surnames = author_node.xpath(
                ".//tei:surname/text()",
                namespaces=namespaces
            )

            full_name = GrobidService.clean_join(
                forenames + surnames
            )

            if (
                full_name
                and full_name not in authors
            ):
                authors.append(
                    full_name
                )

        author = (
            ", ".join(authors)
            if authors
            else "Unknown"
        )


        # =====================================================
        # DOI
        # =====================================================

        doi_nodes = root.xpath(
            "//tei:teiHeader"
            "//tei:idno"
            "[@type='DOI']/text()",
            namespaces=namespaces
        )

        doi = None

        if doi_nodes:

            doi = GrobidService.normalize_doi(
                doi_nodes[0]
            )


        # =====================================================
        # PUBLICATION DATE FROM GROBID
        # =====================================================

        publication_date = (
            GrobidService.extract_grobid_date(
                root,
                namespaces
            )
        )


        # =====================================================
        # PUBLICATION DATE FALLBACK FROM RAW PDF TEXT
        # =====================================================

        exact_date = (
            GrobidService
            .extract_exact_publication_date(
                document_text
            )
        )

        # Prefer raw-text date when:
        #
        # 1. GROBID found no date
        # 2. GROBID returned only a year
        #
        # Example:
        # GROBID: 2024
        # PDF text: 27 December 2024
        #
        # Result:
        # 2024-12-27

        if exact_date:

            publication_date = exact_date


        # =====================================================
        # ABSTRACT
        # =====================================================

        abstract_nodes = root.xpath(
            "//tei:teiHeader"
            "//tei:profileDesc"
            "/tei:abstract"
            "//text()",
            namespaces=namespaces
        )

        abstract = GrobidService.clean_join(
            abstract_nodes
        )

        if not abstract:
            abstract = None


        # =====================================================
        # RETURN NORMALIZED METADATA
        # =====================================================

        return {

            "title":
                title or "Unknown",

            "author":
                author,

            "doi":
                doi,

            "publication_date":
                publication_date,

            "abstract":
                abstract
        }


    # =========================================================
    # EXTRACT DATE FROM GROBID TEI XML
    # =========================================================

    @staticmethod
    def extract_grobid_date(
        root,
        namespaces
    ):
        """
        Try multiple TEI locations because publication
        dates can appear differently across publishers.
        """

        date_xpaths = [

            # Standard publication statement
            (
                "//tei:teiHeader"
                "//tei:publicationStmt"
                "//tei:date/@when"
            ),

            # Source description
            (
                "//tei:teiHeader"
                "//tei:sourceDesc"
                "//tei:date/@when"
            ),

            # Profile description
            (
                "//tei:teiHeader"
                "//tei:profileDesc"
                "//tei:creation"
                "//tei:date/@when"
            )
        ]

        for xpath in date_xpaths:

            date_nodes = root.xpath(
                xpath,
                namespaces=namespaces
            )

            for date_value in date_nodes:

                normalized_date = (
                    GrobidService
                    .normalize_date(
                        date_value
                    )
                )

                if normalized_date:
                    return normalized_date

        return None


    # =========================================================
    # EXACT PUBLICATION DATE FROM RAW PDF TEXT
    # =========================================================

    @staticmethod
    def extract_exact_publication_date(
        text: str
    ):
        """
        Extract an exact publication date from the
        beginning of a research paper.

        Useful when GROBID returns only a year.

        Examples supported:

        IEEE:
            date of publication 27 December 2024

        MDPI:
            Published: 25 August 2024

        Other publishers:
            Published online: 22 August 2024
            Publication Date: 22 August 2024
            Published: August 22, 2024
        """

        if not text:
            return None

        # Publication metadata normally appears near
        # the beginning of the paper.
        first_text = text[:30000]


        patterns = [

            # -------------------------------------------------
            # IEEE
            # date of publication 27 December 2024
            # -------------------------------------------------

            (
                r"date\s+of\s+publication\s+"
                r"(\d{1,2}\s+"
                r"[A-Za-z]+\s+"
                r"\d{4})"
            ),


            # -------------------------------------------------
            # MDPI and similar publishers
            # Published: 25 August 2024
            # -------------------------------------------------

            (
                r"\bPublished\s*:\s*"
                r"(\d{1,2}\s+"
                r"[A-Za-z]+\s+"
                r"\d{4})"
            ),


            # -------------------------------------------------
            # Published online: 22 August 2024
            # -------------------------------------------------

            (
                r"\bPublished\s+online\s*:?\s*"
                r"(\d{1,2}\s+"
                r"[A-Za-z]+\s+"
                r"\d{4})"
            ),


            # -------------------------------------------------
            # Publication Date: 22 August 2024
            # -------------------------------------------------

            (
                r"\bPublication\s+Date\s*:?\s*"
                r"(\d{1,2}\s+"
                r"[A-Za-z]+\s+"
                r"\d{4})"
            ),


            # -------------------------------------------------
            # Published: August 22, 2024
            # -------------------------------------------------

            (
                r"\bPublished\s*:?\s*"
                r"([A-Za-z]+\s+"
                r"\d{1,2},\s+"
                r"\d{4})"
            )
        ]


        for pattern in patterns:

            match = re.search(
                pattern,
                first_text,
                re.IGNORECASE
            )

            if match:

                normalized_date = (
                    GrobidService
                    .normalize_date(
                        match.group(1)
                    )
                )

                if normalized_date:
                    return normalized_date

        return None


    # =========================================================
    # NORMALIZE DOI
    # =========================================================

    @staticmethod
    def normalize_doi(
        doi
    ):
        """
        Normalize DOI values.

        Examples:

        https://doi.org/10.1109/ACCESS.2024.123
        doi:10.1109/ACCESS.2024.123

        become:

        10.1109/access.2024.123
        """

        if not doi:
            return None

        doi = str(
            doi
        ).strip()

        doi = re.sub(
            r"^https?://(?:dx\.)?doi\.org/",
            "",
            doi,
            flags=re.IGNORECASE
        )

        doi = re.sub(
            r"^doi\s*:\s*",
            "",
            doi,
            flags=re.IGNORECASE
        )

        doi = doi.strip()

        # Remove common trailing punctuation
        doi = doi.rstrip(
            ".,; "
        )

        if not doi:
            return None

        return doi.lower()


    # =========================================================
    # NORMALIZE DATE
    # =========================================================

    @staticmethod
    def normalize_date(
        date_value
    ):
        """
        Normalize publication dates to ISO format when possible.

        Examples:

        27 December 2024 -> 2024-12-27
        December 27, 2024 -> 2024-12-27
        2024-12-27 -> 2024-12-27
        2024 -> 2024
        """

        if not date_value:
            return None

        date_value = str(
            date_value
        ).strip()

        if not date_value:
            return None


        # Already ISO date
        if re.fullmatch(
            r"\d{4}-\d{2}-\d{2}",
            date_value
        ):
            return date_value


        # Year and month
        if re.fullmatch(
            r"\d{4}-\d{2}",
            date_value
        ):
            return date_value


        # Year only
        if re.fullmatch(
            r"\d{4}",
            date_value
        ):
            return date_value


        date_formats = [

            "%d %B %Y",
            "%d %b %Y",

            "%B %d, %Y",
            "%b %d, %Y",

            "%Y/%m/%d",
            "%d/%m/%Y"
        ]


        for date_format in date_formats:

            try:

                parsed_date = datetime.strptime(
                    date_value,
                    date_format
                )

                return parsed_date.strftime(
                    "%Y-%m-%d"
                )

            except ValueError:

                continue


        # Keep original value if it cannot be normalized
        return date_value


    # =========================================================
    # CLEAN AND JOIN TEXT
    # =========================================================

    @staticmethod
    def clean_join(
        values
    ):
        """
        Join XML text fragments and normalize whitespace.
        """

        if not values:
            return ""

        text = " ".join(
            str(value).strip()
            for value in values
            if value is not None
            and str(value).strip()
        )

        return re.sub(
            r"\s+",
            " ",
            text
        ).strip()

