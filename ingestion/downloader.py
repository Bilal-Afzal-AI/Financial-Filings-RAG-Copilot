from pathlib import Path
import requests

from ingestion.sec_client import HEADERS, get_company_submissions

# Folder where downloaded SEC HTML files will be saved
RAW_DATA_DIR = Path("download html data")

def download_latest_filing(ticker: str, cik: str, form_type: str = "10-K") -> str:
    submissions = get_company_submissions(cik)
    recent_filings = submissions["filings"]["recent"]

    forms = recent_filings["form"]
    accession_numbers = recent_filings["accessionNumber"]
    filing_dates = recent_filings["filingDate"]
    primary_documents = recent_filings["primaryDocument"]

    for index, form in enumerate(forms):
        if form == form_type:
            accession_number = accession_numbers[index]
            accession_no_dashes = accession_number.replace("-", "")
            filing_date = filing_dates[index]
            primary_document = primary_documents[index]

            cik_no_leading_zeros = str(int(cik))

            filing_url = (
                f"https://www.sec.gov/Archives/edgar/data/"
                f"{cik_no_leading_zeros}/"
                f"{accession_no_dashes}/"
                f"{primary_document}"
            )

            RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

            file_path = RAW_DATA_DIR / f"{ticker}_{form_type}_{filing_date}.html"

            response = requests.get(filing_url, headers=HEADERS, timeout=60)
            response.raise_for_status()

            file_path.write_text(response.text, encoding="utf-8")

            return str(file_path)

    raise ValueError(f"No {form_type} filing found for {ticker}")