"""
Build the search corpus used by the web app (web/data/chunks.json).

Reads the cleaned 10-K text files, drops XBRL / table-of-contents junk,
splits the text into overlapping passages and writes a compact JSON file.
No API key or database is needed.

Run from the project root:
    python scripts/build_web_index.py
"""
import json
import re
from pathlib import Path

SRC = Path("processed text data")
OUT = Path("web/data/chunks.json")

CHUNK_SIZE = 900
OVERLAP = 150
MIN_WORDS = 30
MIN_ALPHA_RATIO = 0.65

JUNK_LINE = re.compile(
    r"^(https?://\S+|iso4217:\S+|xbrli:\S+|[a-z0-9\-]+:[A-Za-z0-9]+|"
    r"\d{10}|\d{4}-\d{2}-\d{2}|P\d+[YMD]|true|false|FY|Q\d)$"
)


def clean_lines(text: str) -> str:
    """Drop XBRL tokens, glue short table-cell lines into readable text."""
    parts = []
    for raw in text.splitlines():
        line = re.sub(r"(?<=[A-Za-z])�(?=(s|t|re|ve|ll)\b)", "'", raw)
        line = line.replace("�", " ").strip()
        if not line or JUNK_LINE.match(line):
            continue
        parts.append(line)
    # short lines are usually table cells / headings: join them with spaces
    out = []
    for line in parts:
        if out and (len(line) < 60 or len(out[-1]) < 60):
            out[-1] += " " + line
        else:
            out.append(line)
    return "\n".join(out)


def split(text: str):
    start, n = 0, len(text)
    while start < n:
        end = min(start + CHUNK_SIZE, n)
        if end < n:
            # prefer to cut at a sentence/paragraph boundary
            cut = max(text.rfind(". ", start, end), text.rfind("\n", start, end))
            if cut > start + CHUNK_SIZE // 2:
                end = cut + 1
        yield text[start:end].strip()
        if end >= n:
            break
        start = max(end - OVERLAP, start + 1)
        # begin the next passage at a word boundary, not mid-word
        space = text.find(" ", start, start + 40)
        if space != -1:
            start = space + 1


def good(chunk: str) -> bool:
    if len(chunk.split()) < MIN_WORDS:
        return False
    letters = sum(c.isalpha() or c.isspace() for c in chunk)
    return letters / len(chunk) >= MIN_ALPHA_RATIO


def main():
    docs, seen = [], set()
    for path in sorted(SRC.glob("*_cleaned.txt")):
        ticker, form, date = path.name.replace("_cleaned.txt", "").split("_")[:3]
        text = clean_lines(path.read_text(encoding="utf-8", errors="ignore"))
        kept = 0
        for i, chunk in enumerate(split(text)):
            if not good(chunk):
                continue
            key = (ticker, chunk[:120])
            if key in seen:
                continue
            seen.add(key)
            docs.append({"id": len(docs), "t": ticker, "d": date, "f": form, "i": i, "x": chunk})
            kept += 1
        print(f"{ticker}: {kept} passages")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(docs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {len(docs)} passages -> {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
