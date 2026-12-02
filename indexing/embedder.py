'''# SentenceTransformer creates vector embeddings from text
from sentence_transformers import SentenceTransformer


# We use a small, fast embedding model suitable for local development
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class EmbeddingModel:
    """
    This class loads the embedding model once
    and reuses it for all chunks.
    """

    def __init__(self):
        # Load embedding model from Hugging Face
        self.model = SentenceTransformer(MODEL_NAME)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """
        Convert a list of text chunks into vector embeddings.
        """

        # convert_to_numpy=True returns efficient numeric vectors
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=True
        )

        # Qdrant expects normal Python lists, not NumPy arrays
        return embeddings.tolist()'''

        # HashingVectorizer creates lightweight local embeddings
# It does NOT download large AI models
from sklearn.feature_extraction.text import HashingVectorizer


class EmbeddingModel:
    """
    Lightweight embedding model for development.

    This avoids large PyTorch / sentence-transformers downloads.
    Later, we can upgrade to sentence-transformers or OpenAI/Gemini embeddings.
    """

    def __init__(self):
        # n_features is the vector size stored in Qdrant
        self.vectorizer = HashingVectorizer(
            n_features=384,
            alternate_sign=False,
            norm="l2"
        )

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """
        Convert text chunks into numeric vectors.
        """

        # Transform text into sparse vectors
        vectors = self.vectorizer.transform(texts)

        # Convert sparse vectors into normal Python lists for Qdrant
        return vectors.toarray().tolist()