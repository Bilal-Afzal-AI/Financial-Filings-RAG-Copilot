# pathlib helps with file handling
from pathlib import Path

# LangChain text splitter for chunking large documents
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_text_file(file_path: str) -> str:
    """
    Load cleaned filing text file.
    """

    path = Path(file_path)

    return path.read_text(
        encoding="utf-8",
        errors="ignore"
    )


def create_chunks(text: str):
    """
    Split large filing text into smaller chunks.

    Why chunking?
    LLMs work better with smaller context windows.
    """

    # Recursive splitter preserves semantic structure better
    splitter = RecursiveCharacterTextSplitter(

        # Maximum chunk size
        chunk_size=1000,

        # Overlap between chunks
        # Helps preserve context continuity
        chunk_overlap=200,

        # Preferred separators
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    # Create chunks
    chunks = splitter.split_text(text)

    return chunks


def save_chunks(chunks, output_path: str):
    """
    Save chunks into a text file for inspection/debugging.
    """

    output_file = Path(output_path)

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(output_file, "w", encoding="utf-8") as file:

        for index, chunk in enumerate(chunks):

            file.write("=" * 80 + "\n")
            file.write(f"CHUNK {index + 1}\n")
            file.write("=" * 80 + "\n\n")

            file.write(chunk)
            file.write("\n\n")