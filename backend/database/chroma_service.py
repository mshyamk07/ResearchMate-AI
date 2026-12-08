
import chromadb


class ChromaService:

    # =========================================================
    # PERSISTENT CHROMADB
    # =========================================================

    client = chromadb.PersistentClient(
        path="backend/database/chroma_db"
    )

    collection = client.get_or_create_collection(
        name="research_papers"
    )


    # =========================================================
    # SAFE METADATA VALUE
    # =========================================================

    @staticmethod
    def safe_value(value, default=""):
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
    # NORMALIZE DOI
    # =========================================================

    @staticmethod
    def normalize_doi(doi):
        """
        Normalize DOI for reliable duplicate checking.
        """

        if not doi:
            return ""

        doi = str(doi).strip().lower()

        prefixes = [
            "https://doi.org/",
            "http://doi.org/",
            "https://dx.doi.org/",
            "http://dx.doi.org/",
            "doi:"
        ]

        for prefix in prefixes:

            if doi.startswith(prefix):
                doi = doi[len(prefix):].strip()

        return doi.rstrip(".,; ")


    @staticmethod
    def resolve_total_pages(metadata, default=""):
        """
        Support both legacy `pages` metadata and newer
        `total_pages` metadata for backward compatibility.
        """

        value = metadata.get("total_pages")

        if value in (None, ""):
            value = metadata.get("pages")

        return ChromaService.safe_value(value, default)

    # =========================================================
    # STORE PAPER
    # =========================================================

    @classmethod
    def add_document(
        cls,
        paper_id,
        chunks,
        embeddings,
        metadata,
    ):
        """
        Store paper chunks, embeddings, and metadata
        inside ChromaDB.

        Supports both:

        1. Page-aware chunks (dict)
        2. Legacy string chunks
        """

        ids = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):

            # -----------------------------------------
            # Support both new and legacy chunk format
            # -----------------------------------------

            if isinstance(chunk, dict):

                chunk_number = chunk.get(
                    "chunk_number",
                    i
                )

                page_number = chunk.get(
                    "page_number",
                    0
                )

                content = chunk.get(
                    "content",
                    ""
                )

            else:

                chunk_number = i
                page_number = 0
                content = str(chunk)

            ids.append(
                f"{paper_id}_{i}"
            )

            documents.append(
                content
            )

            chunk_metadata = {

                "paper_id":
                    cls.safe_value(
                        paper_id
                    ),

                "chunk_number":
                    chunk_number,

                "page_number":
                    page_number,

                "chunk_length":
                    len(content),

                "title":
                    cls.safe_value(
                        metadata.get(
                            "title"
                        ),
                        "Unknown"
                    ),

                "author":
                    cls.safe_value(
                        metadata.get(
                            "author"
                        ),
                        "Unknown"
                    ),

                "doi":
                    cls.safe_value(
                        cls.normalize_doi(
                            metadata.get(
                                "doi"
                            )
                        )
                    ),

                "publication_date":
                    cls.safe_value(
                        metadata.get(
                            "publication_date"
                        )
                    ),

                "year":
                    cls.safe_value(
                        metadata.get(
                            "year"
                        )
                    ),

                "publisher":
                    cls.safe_value(
                        metadata.get(
                            "publisher"
                        ),
                        "generic"
                    ),
                "total_pages":
                    cls.resolve_total_pages(
                        metadata
                    ),

                "pages":
                    cls.resolve_total_pages(
                        metadata
                    ),

                "language":
                    cls.safe_value(
                        metadata.get(
                            "language",
                            "English"
                        )
                    ),

                "metadata_extractor":
                    cls.safe_value(
                        metadata.get(
                            "metadata_extractor"
                        ),
                        "unknown"
                    ),

                "file_hash":
                    cls.safe_value(
                        metadata.get(
                            "file_hash"
                        )
                    ),

                "original_filename":
                    cls.safe_value(
                        metadata.get(
                            "original_filename"
                        )
                    ),

                "stored_filename":
                    cls.safe_value(
                        metadata.get(
                            "stored_filename"
                        )
                    ),

                "is_primary_chunk":
                    i == 0
            }

            # Store abstract only once
            if i == 0:

                chunk_metadata["abstract"] = (
                    cls.safe_value(
                        metadata.get(
                            "abstract"
                        )
                    )
                )

            else:

                chunk_metadata["abstract"] = ""

            metadatas.append(
                chunk_metadata
            )

        # -----------------------------------------
        # Store into ChromaDB
        # -----------------------------------------

        cls.collection.add(

            ids=ids,

            documents=documents,

            embeddings=(
                embeddings.tolist()
                if hasattr(
                    embeddings,
                    "tolist"
                )
                else embeddings
            ),

            metadatas=metadatas
        )

        print(
            f"✅ Stored {len(chunks)} chunks in ChromaDB"
        )


    # =========================================================
    # CHECK DUPLICATE PAPER BY TITLE
    # =========================================================

    @classmethod
    def paper_exists(cls, title):
        """
        Check whether a paper with the same normalized
        title already exists.
        """

        if not title:
            return False

        normalized_title = (
            str(title)
            .strip()
            .lower()
        )

        if (
            not normalized_title
            or normalized_title == "unknown"
        ):
            return False


        papers = cls.get_all_papers()


        for paper in papers:

            existing_title = (
                str(
                    paper.get(
                        "title",
                        ""
                    )
                )
                .strip()
                .lower()
            )

            if (
                existing_title
                and existing_title != "unknown"
                and existing_title
                == normalized_title
            ):
                return True


        return False


    # =========================================================
    # CHECK DUPLICATE PAPER BY DOI
    # =========================================================

    @classmethod
    def doi_exists(cls, doi):
        """
        Check whether a research paper with the same DOI
        already exists.

        DOI is a stronger duplicate identifier than title.
        """

        normalized_doi = (
            cls.normalize_doi(
                doi
            )
        )

        if not normalized_doi:
            return False


        data = cls.collection.get(

            where={
                "$and": [
                    {
                        "doi":
                            normalized_doi
                    },
                    {
                        "is_primary_chunk":
                            True
                    }
                ]
            },

            include=[
                "metadatas"
            ]
        )


        metadatas = data.get(
            "metadatas",
            []
        )


        return len(metadatas) > 0


    # =========================================================
    # CHECK DUPLICATE PAPER BY FILE HASH
    # =========================================================

    @classmethod
    def file_hash_exists(
        cls,
        file_hash
    ):
        """
        Check whether an identical PDF file already exists
        using its SHA-256 hash.
        """

        if not file_hash:
            return False

        data = cls.collection.get(

            where={
                "$and": [
                    {
                        "file_hash":
                            file_hash
                    },
                    {
                        "is_primary_chunk":
                            True
                    }
                ]
            },

            include=[
                "metadatas"
            ]
        )

        metadatas = data.get(
            "metadatas",
            []
        )

        return len(metadatas) > 0

    # =========================================================
    # SEMANTIC SEARCH ACROSS ALL PAPERS
    # =========================================================

    @classmethod
    def search(
        cls,
        query_embedding,
        top_k=5,
        where=None
    ):
        """
        Semantic search across all uploaded papers.
        """

        embedding = (
            query_embedding.tolist()
            if hasattr(
                query_embedding,
                "tolist"
            )
            else query_embedding
        )


        query_kwargs = {
            "query_embeddings": [embedding],
            "n_results": min(top_k, cls.collection.count()),
            "include": ["documents", "metadatas", "distances"],
        }

        if where:
            query_kwargs["where"] = where

        return cls.collection.query(**query_kwargs)


    # =========================================================
    # COUNT TOTAL CHUNKS
    # =========================================================

    @classmethod
    def count_documents(cls):
        """
        Return total number of chunks stored.
        """

        return cls.collection.count()


    # =========================================================
    # DATABASE STATISTICS
    # =========================================================

    @classmethod
    def get_statistics(cls):
        """
        Return statistics about the research database.
        """

        papers = cls.get_all_papers()

        total_papers = len(
            papers
        )

        total_chunks = (
            cls.count_documents()
        )


        if total_papers > 0:

            average_chunks_per_paper = round(
                total_chunks
                / total_papers,
                2
            )

        else:

            average_chunks_per_paper = 0


        largest_paper = None


        if papers:

            largest_paper = max(
                papers,
                key=lambda paper:
                    paper["chunks"]
            )


        return {

            "total_papers":
                total_papers,

            "total_chunks":
                total_chunks,

            "average_chunks_per_paper":
                average_chunks_per_paper,

            "largest_paper":
                largest_paper,

            "embedding_model":
                "all-MiniLM-L6-v2"
                ,
            "database":
                "ChromaDB",
     }


    # =========================================================
    # LIST ALL UNIQUE STORED PAPERS
    # =========================================================

    @classmethod
    def get_all_papers(cls):
        """
        Return all unique uploaded papers with their
        bibliographic metadata and chunk counts.
        """

        data = cls.collection.get(

            include=[
                "metadatas"
            ]
        )


        metadatas = data.get(
            "metadatas",
            []
        )


        papers = {}


        for metadata in metadatas:

            paper_id = metadata.get(
                "paper_id"
            )


            if not paper_id:
                continue


            if paper_id not in papers:

                papers[paper_id] = {

                    "paper_id":
                        paper_id,

                    "title":
                        metadata.get(
                            "title",
                            "Unknown"
                        ),

                    "author":
                        metadata.get(
                            "author",
                            "Unknown"
                        ),

                    "doi":
                        metadata.get(
                            "doi",
                            ""
                        ),

                    "publication_date":
                        metadata.get(
                            "publication_date",
                            ""
                        ),

                    "publisher":
                        metadata.get(
                            "publisher",
                            "generic"
                        ),
                    "total_pages":
                        cls.resolve_total_pages(metadata),

                    "pages":
                        cls.resolve_total_pages(metadata),
                    "abstract":
                        "",

                    "metadata_extractor":
                        metadata.get(
                            "metadata_extractor",
                            "unknown"
                        ),

                    "original_filename":
                        metadata.get(
                            "original_filename",
                            ""
                        ),

                    "stored_filename":
                        metadata.get(
                            "stored_filename",
                            ""
                        ),

                    "chunks":
                        0
                }


            papers[
                paper_id
            ]["chunks"] += 1


            # Abstract exists only on primary chunk
            if metadata.get(
                "abstract"
            ):

                papers[
                    paper_id
                ]["abstract"] = (
                    metadata.get(
                        "abstract"
                    )
                )


        return list(
            papers.values()
        )


    # =========================================================
    # GET ONE PAPER
    # =========================================================

    @classmethod
    def get_paper(
        cls,
        paper_id
    ):
        """
        Return complete metadata about one paper.
        """

        data = cls.collection.get(

            where={
                "paper_id":
                    paper_id
            },

            include=[
                "metadatas"
            ]
        )


        metadatas = data.get(
            "metadatas",
            []
        )


        if not metadatas:
            return None


        primary_metadata = None


        for metadata in metadatas:

            if metadata.get(
                "is_primary_chunk"
            ):

                primary_metadata = (
                    metadata
                )

                break


        if primary_metadata is None:

            primary_metadata = (
                metadatas[0]
            )


        total_pages = cls.resolve_total_pages(
            primary_metadata
        )

        return {

            "paper_id":
                paper_id,

            "title":
                primary_metadata.get(
                    "title",
                    "Unknown"
                ),

            "author":
                primary_metadata.get(
                    "author",
                    "Unknown"
                ),

            "doi":
                primary_metadata.get(
                    "doi",
                    ""
                ),

            "publication_date":
                primary_metadata.get(
                    "publication_date",
                    ""
                ),

            "publisher":
                primary_metadata.get(
                    "publisher",
                    "generic"
                ),

            "abstract":
                primary_metadata.get(
                    "abstract",
                    ""
                ),

            "metadata_extractor":
                primary_metadata.get(
                    "metadata_extractor",
                    "unknown"
                ),

            "original_filename":
                primary_metadata.get(
                    "original_filename",
                    ""
                ),

            "stored_filename":
                primary_metadata.get(
                    "stored_filename",
                    ""
                ),

            "chunks":
                len(
                    metadatas
                ),
            "total_pages":
                total_pages,
            "pages":
                total_pages,
        }


    # =========================================================
    # DELETE ONE PAPER
    # =========================================================

    @classmethod
    def delete_paper(
        cls,
        paper_id
    ):
        """
        Delete all chunks belonging to one paper.
        """

        paper = cls.get_paper(
            paper_id
        )


        if paper is None:
            return False


        cls.collection.delete(

            where={
                "paper_id":
                    paper_id
            }
        )


        print(
            f"🗑 Deleted paper: {paper_id}"
        )


        return True


    # =========================================================
    # SEARCH PAPERS BY TITLE
    # =========================================================

    @classmethod
    def search_papers_by_title(
        cls,
        title
    ):
        """
        Search uploaded papers by title.
        Case-insensitive partial matching.
        """

        if not title:
            return []


        query = (
            title
            .strip()
            .lower()
        )


        papers = (
            cls.get_all_papers()
        )


        matched_papers = []


        for paper in papers:

            paper_title = (
                paper.get(
                    "title",
                    ""
                )
                .strip()
                .lower()
            )


            if query in paper_title:

                matched_papers.append(
                    paper
                )


        return matched_papers


    # =========================================================
    # SEMANTIC SEARCH WITHIN ONE PAPER
    # =========================================================

    @classmethod
    def search_within_paper(
        cls,
        paper_id,
        query_embedding,
        top_k=5,
        where=None
    ):
        """
        Semantic search restricted to one research paper.
        """

        if (
            cls.get_paper(
                paper_id
            )
            is None
        ):
            return None


        embedding = (
            query_embedding.tolist()
            if hasattr(
                query_embedding,
                "tolist"
            )
            else query_embedding
        )


        query_kwargs = {
            "query_embeddings": [embedding],
            "n_results": min(top_k, 20),
            "include": ["documents", "metadatas", "distances"],
            "where": {
                "paper_id": paper_id
            },
        }

        if where:
            query_kwargs["where"] = {
                "$and": [
                    {"paper_id": paper_id},
                    where,
                ]
            }

        results = cls.collection.query(**query_kwargs)


        return results


    # =========================================================
    # GET PAPER CHUNKS
    # =========================================================

    @classmethod
    def get_paper_chunks(
        cls,
        paper_id
    ):
        """
        Return all text chunks belonging to a paper
        in their original order.
        """

        data = cls.collection.get(

            where={
                "paper_id":
                    paper_id
            },

            include=[
                "documents",
                "metadatas"
            ]
        )


        documents = data.get(
            "documents",
            []
        )

        metadatas = data.get(
            "metadatas",
            []
        )


        if not documents:
            return None


        chunks = []


        for (
            document,
            metadata
        ) in zip(
            documents,
            metadatas
        ):

            chunks.append({

                "chunk_number":
                    metadata.get(
                        "chunk_number",
                        0
                    ),

                "content":
                    document
            })


        chunks.sort(
            key=lambda chunk:
                chunk["chunk_number"]
        )


        return chunks


    # =========================================================
    # FILTER PAPERS
    # =========================================================

    @classmethod
    def filter_papers(
        cls,
        title=None,
        author=None
    ):
        """
        Filter uploaded papers by title and/or author.

        Matching is case-insensitive and supports
        partial text.
        """

        papers = (
            cls.get_all_papers()
        )


        filtered_papers = []


        for paper in papers:

            paper_title = (
                paper.get(
                    "title",
                    ""
                )
                .strip()
                .lower()
            )


            paper_author = (
                paper.get(
                    "author",
                    ""
                )
                .strip()
                .lower()
            )


            # Filter by title
            if title:

                title_query = (
                    title
                    .strip()
                    .lower()
                )


                if (
                    title_query
                    not in paper_title
                ):
                    continue


            # Filter by author
            if author:

                author_query = (
                    author
                    .strip()
                    .lower()
                )


                if (
                    author_query
                    not in paper_author
                ):
                    continue


            filtered_papers.append(
                paper
            )


        return filtered_papers
