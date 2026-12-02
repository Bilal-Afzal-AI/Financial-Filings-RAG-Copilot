# Import ticker lookup function
from ingestion.ticker_lookup import get_cik_from_ticker

# Import filing downloader function
from ingestion.downloader import download_latest_filing


if __name__ == "__main__":

    # List of companies we want to download SEC filings for
    # You can keep adding more companies later
    tickers = [

        # Technology Companies
        "AAPL",    # Apple
        "MSFT",    # Microsoft
        "GOOGL",   # Alphabet / Google
        "AMZN",    # Amazon
        "NVDA",    # Nvidia
        "META",    # Meta
        "TSLA",    # Tesla

        # Financial / Banking Companies
        "JPM",     # JPMorgan Chase
        "BAC",     # Bank of America
        "GS",      # Goldman Sachs
        "MS"       # Morgan Stanley
    ]

    # Filing type to download
    # 10-K = Annual Report
    # 10-Q = Quarterly Report
    form_type = "10-K"

    # Loop through every company ticker
    for ticker in tickers:

        print("=" * 60)
        print(f"Starting download for: {ticker}")

        try:
            # Convert ticker into SEC CIK
            cik = get_cik_from_ticker(ticker)

            print(f"Ticker: {ticker}")
            print(f"CIK: {cik}")

            # Download latest SEC filing
            file_path = download_latest_filing(
                ticker=ticker,
                cik=cik,
                form_type=form_type
            )

            print(f"Downloaded filing to: {file_path}")

        except Exception as error:

            # If one company fails,
            # continue downloading the remaining companies
            print(f"Failed to download {ticker}")
            print(f"Error: {error}")

    print("=" * 60)
    print("SEC ingestion pipeline completed.")