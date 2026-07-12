from sentence_transformers import SentenceTransformer


class EmbeddingService:

    # =====================================================
    # LOAD EMBEDDING MODEL ONCE
    # =====================================================

    model = SentenceTransformer(
        "all-MiniLM-L6-v2"
    )

    # =====================================================
    # CREATE EMBEDDINGS
    # =====================================================

    @classmethod
    def create_embeddings(
        cls,
        chunks
    ):
        """
        Convert research-paper chunks into vector embeddings.

        Supports:

        1. Page-aware chunk dictionaries:
           {
               "chunk_number": 0,
               "page_number": 1,
               "content": "..."
           }

        2. Legacy plain-string chunks.
        """

        if not chunks:
            return None

        texts = []

        for chunk in chunks:

            # New page-aware chunk format
            if isinstance(
                chunk,
                dict
            ):

                content = chunk.get(
                    "content",
                    ""
                )

            # Legacy string format
            else:

                content = str(
                    chunk
                )

            content = content.strip()

            if content:
                texts.append(
                    content
                )

        if not texts:
            return None

        # Generate embeddings
        embeddings = cls.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        print(
            f"✅ Created {len(embeddings)} embeddings"
        )

        if len(embeddings) > 0:

            print(
                "📐 Embedding dimension:",
                len(embeddings[0])
            )

        return embeddings