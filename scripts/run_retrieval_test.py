# Import retriever class
from retrieval.retriever import FilingRetriever


if __name__ == "__main__":

    print("Starting retrieval test...")

    # Create retriever object
    retriever = FilingRetriever()

    # Test question
    question = "What are Apple's main business risks?"

    print(f"Question: {question}")

    # Search top 5 chunks
    results = retriever.search(
        query=question,
        top_k=5
    )

    print("=" * 80)

    # Display retrieved chunks
    for index, result in enumerate(results, start=1):

        print(f"RESULT {index}")
        print(f"Score: {result['score']}")
        print(f"Ticker: {result['ticker']}")
        print(f"Form Type: {result['form_type']}")
        print(f"Filing Date: {result['filing_date']}")
        print(f"Chunk Index: {result['chunk_index']}")
        print(f"Source File: {result['source_file']}")
        print("-" * 80)

        # Show only first 1000 characters for readability
        print(result["text"][:1000])

        print("=" * 80)