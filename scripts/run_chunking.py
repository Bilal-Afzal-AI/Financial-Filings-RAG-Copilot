# pathlib helps us find files
from pathlib import Path

# Import chunking functions
from indexing.chunker import (
    load_text_file,
    create_chunks,
    save_chunks
)

# Folder containing cleaned text files
PROCESSED_TEXT_DIR = Path("processed text data")

# Folder to store chunked output
CHUNK_OUTPUT_DIR = Path("chunked data")


if __name__ == "__main__":

    print("Starting chunking pipeline...")

    # Find all cleaned text files
    text_files = list(PROCESSED_TEXT_DIR.glob("*.txt"))

    # Stop if no files exist
    if not text_files:
        print("No cleaned text files found.")
        raise SystemExit

    # Process each filing
    for text_file in text_files:

        print("=" * 60)
        print(f"Chunking file: {text_file.name}")

        # Load cleaned filing text
        text = load_text_file(
            str(text_file)
        )

        # Create chunks
        chunks = create_chunks(text)

        print(f"Created {len(chunks)} chunks")

        # Output chunk file
        output_file = (
            CHUNK_OUTPUT_DIR /
            f"{text_file.stem}_chunks.txt"
        )

        # Save chunks
        save_chunks(
            chunks,
            str(output_file)
        )

        print(f"Saved chunks to: {output_file}")

    print("=" * 60)
    print("Chunking pipeline completed.")