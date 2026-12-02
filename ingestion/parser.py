# BeautifulSoup is used to read and clean HTML files
from bs4 import BeautifulSoup

# Path helps us work with folders/files safely
from pathlib import Path


def parse_filing_html(html_file_path: str) -> str:
    """
    Convert SEC filing HTML into clean readable text.
    """

    # Convert the file path string into a Path object
    html_path = Path(html_file_path)

    # Read the HTML file content
    html_content = html_path.read_text(
        encoding="utf-8",
        errors="ignore"
    )

    # Parse HTML using lxml
    soup = BeautifulSoup(html_content, "lxml")

    # Remove JavaScript and CSS because they are not useful for RAG
    for tag in soup(["script", "style"]):
        tag.decompose()

    # Extract visible text from the HTML
    raw_text = soup.get_text(separator="\n")

    # Clean extra spaces and empty lines
    cleaned_lines = []

    for line in raw_text.splitlines():
        line = line.strip()

        # Keep only non-empty lines
        if line:
            cleaned_lines.append(line)

    # Join cleaned lines into one final text string
    cleaned_text = "\n".join(cleaned_lines)

    return cleaned_text


def save_clean_text(text: str, output_path: str):
    """
    Save cleaned text into a .txt file.
    """

    # Convert output path string into Path object
    output_file = Path(output_path)

    # Create output folder if it does not exist
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save cleaned text
    output_file.write_text(
        text,
        encoding="utf-8"
    )