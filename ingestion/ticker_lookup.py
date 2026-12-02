import requests

SEC_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"

HEADERS = {
    "User-Agent": "Financial-Filings-RAG-Copilot/0.1 contact: bilal.mafzal7894@gmail.com",
    "Accept-Encoding": "gzip, deflate",
}


def get_cik_from_ticker(ticker: str) -> str:
    ticker = ticker.upper().strip()

    response = requests.get(SEC_TICKERS_URL, headers=HEADERS, timeout=30)
    response.raise_for_status()

    companies = response.json()

    for company in companies.values():
        if company["ticker"].upper() == ticker:
            return str(company["cik_str"]).zfill(10)

    raise ValueError(f"Ticker not found: {ticker}")