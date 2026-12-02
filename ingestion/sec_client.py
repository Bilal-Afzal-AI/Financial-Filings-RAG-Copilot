# We use requests to call the official SEC EDGAR API
import requests

# SEC requires a clear User-Agent so they can identify automated tools.
# Keep only ONE User-Agent header.
HEADERS = {
    "User-Agent": "Financial-Filings-RAG-Copilot/0.1 contact: bilal.mafzal7894@gmail.com",
    "Accept-Encoding": "gzip, deflate",
}


def get_company_submissions(cik: str) -> dict:
    """
    Fetch company filing metadata from the SEC submissions endpoint.

    Example:
    AAPL CIK = 0000320193
    URL = https://data.sec.gov/submissions/CIK0000320193.json
    """

    # SEC submissions endpoint requires a 10-digit padded CIK
    padded_cik = str(cik).zfill(10)

    # Build the SEC API URL
    url = f"https://data.sec.gov/submissions/CIK{padded_cik}.json"

    # Send GET request to SEC
    response = requests.get(url, headers=HEADERS, timeout=30)

    # Raise an error if SEC returns 403, 404, 500, etc.
    response.raise_for_status()

    # Convert JSON response into Python dictionary
    return response.json()