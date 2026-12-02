# uuid creates unique IDs for each vector point
import uuid

# Qdrant client lets Python communicate with Qdrant database
from qdrant_client import QdrantClient

# Qdrant models define vector collection settings
from qdrant_client.models import Distance, VectorParams, PointStruct


COLLECTION_NAME = "financial_filings"


class QdrantIndexer:
    """
    This class creates a Qdrant collection
    and stores document chunks with embeddings.
    """

    def __init__(self, qdrant_url: str = "http://qdrant:6333"):
        # Connect to Qdrant container using Docker service name
        self.client = QdrantClient(url=qdrant_url)

    def recreate_collection(self, vector_size: int):
        """
        Recreate collection from scratch.

        Warning:
        This deletes old indexed data.
        Good for development.
        """

        # Delete existing collection if it exists
        if self.client.collection_exists(COLLECTION_NAME):
            self.client.delete_collection(COLLECTION_NAME)

        # Create new collection with cosine similarity
        self.client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )

    def upsert_chunks(
        self,
        chunks: list[str],
        embeddings: list[list[float]],
        metadata_list: list[dict]
    ):
        """
        Store chunks, embeddings, and metadata in Qdrant.
        """

        points = []

        # Create one Qdrant point per chunk
        for chunk, embedding, metadata in zip(
            chunks,
            embeddings,
            metadata_list
        ):
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "text": chunk,
                    **metadata
                }
            )

            points.append(point)

        # Upload all points into Qdrant
        self.client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )