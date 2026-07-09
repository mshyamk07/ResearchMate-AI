import chromadb


class ChromaService:

    # ==========================================
    # Persistent ChromaDB
    # ==========================================

    client = chromadb.PersistentClient(
        path="backend/database/chroma_db"
    )

    collection = client.get_or_create_collection(
        name="research_papers"
    )

    # ==========================================
    # Store Paper
    # ==========================================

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

    # ==========================================
    # Semantic Search
    # ==========================================

    @classmethod
    def search(cls, query_embedding, top_k=5):
        """
        Semantic search across ALL uploaded papers.
        """

        return cls.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

    # ==========================================
    # Count Total Chunks
    # ==========================================

    @classmethod
    def count_documents(cls):
        """
        Total number of chunks stored.
        """

        return cls.collection.count()

    # ==========================================
    # List Stored Papers
    # ==========================================

    @classmethod
    def get_all_papers(cls):
        """
        Returns all unique uploaded papers.
        """

        data = cls.collection.get(
            include=["metadatas"]
        )

        papers = {}

        for meta in data["metadatas"]:

            paper_id = meta["paper_id"]

            if paper_id not in papers:

                papers[paper_id] = {
                    "paper_id": paper_id,
                    "title": meta.get("title", "Unknown"),
                    "author": meta.get("author", "Unknown")
                }

        return list(papers.values())

    # ==========================================
    # Delete One Paper
    # ==========================================

    @classmethod
    def delete_paper(cls, paper_id):
        """
        Delete one uploaded paper.
        """

        cls.collection.delete(
            where={
                "paper_id": paper_id
            }
        )

        print(f"🗑 Deleted paper: {paper_id}")