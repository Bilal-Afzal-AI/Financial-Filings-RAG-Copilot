# QdrantClient allows us to search vectors stored in Qdrant
from qdrant_client import QdrantClient

# Import our embedding model so we can embed user questions
from indexing.embedder import EmbeddingModel


# This must match the collection name used during indexing
COLLECTION_NAME = "financial_filings"


class FilingRetriever:
    """
    Retrieves relevant SEC filing chunks from Qdrant
    based on a user question.
    """

    def __init__(self, qdrant_url: str = "http://qdrant:6333"):
        # Connect to Qdrant running inside Docker
        self.client = QdrantClient(url=qdrant_url)

        # Load the same embedding model used during indexing
        self.embedder = EmbeddingModel()

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Search Qdrant for the most relevant chunks.
        """

        # Convert user question into vector embedding
        query_embedding = self.embedder.embed_texts([query])[0]

        # New Qdrant client uses query_points instead of search
        results = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_embedding,
            limit=top_k,
            with_payload=True
        )

        retrieved_chunks = []

        # query_points returns points inside results.points
        for point in results.points:
            retrieved_chunks.append({
                "score": point.score,
                "text": point.payload.get("text"),
                "ticker": point.payload.get("ticker"),
                "form_type": point.payload.get("form_type"),
                "filing_date": point.payload.get("filing_date"),
                "chunk_index": point.payload.get("chunk_index"),
                "source_file": point.payload.get("source_file"),
            })

        return retrieved_chunks