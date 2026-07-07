from sentence_transformers import SentenceTransformer


class EmbeddingService:

    # Load the model only once
    model = SentenceTransformer("all-MiniLM-L6-v2")

    @classmethod
    def create_embeddings(cls, chunks):
        """
        Convert a list of text chunks into vector embeddings.
        """
        embeddings = cls.model.encode(chunks, convert_to_numpy=True)

        return embeddings