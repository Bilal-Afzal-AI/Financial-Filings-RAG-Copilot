# pathlib helps us read local folders/files
from pathlib import Path

# Import embedding model
from indexing.embedder import EmbeddingModel

# Import Qdrant indexing class
from indexing.qdrant_indexer import QdrantIndexer


# Folder where cleaned text files are stored
PROCESSED_TEXT_DIR = Path("processed text data")

# Qdrant collection name is handled in qdrant_indexer.py


def split_text_into_chunks(text: str, chunk_size: int = 1000, overlap: int = 200):
    """
    Simple chunking function for indexing.

    We use this here so the indexing step can work directly
    from cleaned text files.
    """

    chunks = []

    # Move through the text with overlap
    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk.strip())

        # Move forward but keep overlap for context
        start += chunk_size - overlap

    return chunks


def extract_metadata_from_filename(filename: str) -> dict:
    """
    Extract basic metadata from filename.

    Example filename:
    AAPL_10-K_2024-11-01_cleaned.txt
    """

    name = filename.replace("_cleaned.txt", "")
    parts = name.split("_")

    return {
        "ticker": parts[0],
        "form_type": parts[1],
        "filing_date": parts[2] if len(parts) > 2 else "unknown",
        "source_file": filename
    }


if __name__ == "__main__":

    print("Starting embedding and Qdrant indexing pipeline...")

    text_files = list(PROCESSED_TEXT_DIR.glob("*.txt"))

    if not text_files:
        print("No cleaned text files found.")
        raise SystemExit

    # Load embedding model
    embedder = EmbeddingModel()

    # Connect to Qdrant
    indexer = QdrantIndexer()

    first_collection_created = False

    for text_file in text_files:

        print("=" * 60)
        print(f"Indexing file: {text_file.name}")

        # Read cleaned text
        text = text_file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        # Split text into chunks
        chunks = split_text_into_chunks(text)

        print(f"Created {len(chunks)} chunks for indexing")

        # Generate embeddings
        embeddings = embedder.embed_texts(chunks)

        # Create Qdrant collection once using embedding size
        if not first_collection_created:
            vector_size = len(embeddings[0])

            indexer.recreate_collection(
                vector_size=vector_size
            )

            first_collection_created = True

        # Extract metadata from filename
        base_metadata = extract_metadata_from_filename(
            text_file.name
        )

        # Create metadata for every chunk
        metadata_list = []

        for chunk_index in range(len(chunks)):
            metadata = {
                **base_metadata,
                "chunk_index": chunk_index
            }

            metadata_list.append(metadata)

        # Store chunks in Qdrant
        indexer.upsert_chunks(
            chunks=chunks,
            embeddings=embeddings,
            metadata_list=metadata_list
        )

        print(f"Stored {len(chunks)} chunks in Qdrant")

    print("=" * 60)
    print("Indexing pipeline completed successfully.")