# Path helps us find all downloaded HTML files
from pathlib import Path

# Import our parser functions
from ingestion.parser import parse_filing_html, save_clean_text


# Folder where downloaded SEC HTML files are stored
HTML_DATA_DIR = Path("download html data")

# Folder where cleaned text files will be saved
PROCESSED_TEXT_DIR = Path("processed text data")


if __name__ == "__main__":

    print("Starting SEC filing parser...")

    # Find all HTML files inside the download folder
    html_files = list(HTML_DATA_DIR.glob("*.html"))

    # Stop if no HTML files are found
    if not html_files:
        print("No HTML files found.")
        print("Please run ingestion first.")
        raise SystemExit

    # Parse each HTML file one by one
    for html_file in html_files:

        print("=" * 60)
        print(f"Parsing file: {html_file.name}")

        # Convert HTML into clean text
        cleaned_text = parse_filing_html(
            str(html_file)
        )

        # Create output filename
        output_file = PROCESSED_TEXT_DIR / f"{html_file.stem}_cleaned.txt"

        # Save cleaned text file
        save_clean_text(
            cleaned_text,
            str(output_file)
        )

        print(f"Saved cleaned text to: {output_file}")

    print("=" * 60)
    print("Parsing completed for all HTML files.")