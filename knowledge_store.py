"""
SupportNex Knowledge Store
Handles loading documentation and semantic search using ChromaDB.
"""

import json
import os
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions


class KnowledgeStore:
    """Manages the vector store for knowledge base retrieval."""

    def __init__(self, collection_name: str = "support_docs"):
        # Use persistent storage in the project directory
        db_path = str(Path(__file__).parent / "chroma_db")
        self.client = chromadb.PersistentClient(path=db_path)

        # Use OpenAI embeddings for best quality
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            self.embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
                api_key=openai_key,
                model_name="text-embedding-3-small"
            )
        else:
            # Fallback to default embeddings if no API key (for testing)
            self.embedding_fn = embedding_functions.DefaultEmbeddingFunction()

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )

    def load_knowledge_base(self, docs_path: str = None):
        """Load documents from JSON file into vector store."""
        if docs_path is None:
            docs_path = str(Path(__file__).parent / "knowledge_base" / "docs.json")

        with open(docs_path, "r") as f:
            docs = json.load(f)

        # Check if already loaded
        if self.collection.count() >= len(docs):
            return f"Knowledge base already loaded ({self.collection.count()} documents)"

        # Prepare documents for insertion
        ids = [doc["id"] for doc in docs]
        documents = [f"{doc['title']}\n\n{doc['content']}" for doc in docs]
        metadatas = [{"title": doc["title"], "category": doc["category"]} for doc in docs]

        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )

        return f"Loaded {len(docs)} documents into knowledge base"

    def search(self, query: str, n_results: int = 3, category_filter: str = None) -> list[dict]:
        """Search knowledge base for relevant documents."""
        where_filter = None
        if category_filter:
            where_filter = {"category": category_filter}

        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )

        # Format results
        formatted = []
        for i in range(len(results["ids"][0])):
            formatted.append({
                "id": results["ids"][0][i],
                "title": results["metadatas"][0][i]["title"],
                "category": results["metadatas"][0][i]["category"],
                "content": results["documents"][0][i],
                "relevance_score": 1 - results["distances"][0][i],  # Convert distance to similarity
            })

        return formatted


if __name__ == "__main__":
    # Quick test
    from dotenv import load_dotenv
    load_dotenv()

    store = KnowledgeStore()
    print(store.load_knowledge_base())
    results = store.search("I can't log into my account")
    for r in results:
        print(f"\n[{r['relevance_score']:.3f}] {r['title']}")
        print(f"  {r['content'][:100]}...")
