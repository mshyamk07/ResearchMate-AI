import chromadb


class ChromaService:

    # Persistent Database
    client = chromadb.PersistentClient(
        path="backend/database/chroma_db"
    )

    collection = client.get_or_create_collection(
        name="research_papers"
    )

    @classmethod
    def add_document(cls, paper_id, chunks, embeddings, metadata):
        """
        Store chunks and embeddings inside ChromaDB.
        """

        ids = []
        metadatas = []

        for i, chunk in enumerate(chunks):

            ids.append(f"{paper_id}_{i}")

            metadatas.append({
                "paper_id": paper_id,
                "chunk_number": i,
                "title": metadata.get("title", "Unknown"),
                "author": metadata.get("author", "Unknown")
            })

        cls.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print(f"✅ Stored {len(chunks)} chunks in ChromaDB")

    @classmethod
    def search(cls, query_embedding, top_k=5):
        """
        Semantic search over stored research papers.
        """

        results = cls.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        return results