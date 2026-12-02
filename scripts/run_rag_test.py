# Import retriever
from retrieval.retriever import FilingRetriever

# Import answer generator
from generation.answer_generator import AnswerGenerator


if __name__ == "__main__":

    print("Starting full RAG test...")

    # User question
    question = "What are Apple's main business risks?"

    print(f"Question: {question}")

    # Step 1: Retrieve relevant chunks from Qdrant
    retriever = FilingRetriever()

    retrieved_chunks = retriever.search(
        query=question,
        top_k=5
    )

    print(f"Retrieved {len(retrieved_chunks)} chunks.")

    # Step 2: Generate grounded answer using Gemini
    generator = AnswerGenerator()

    answer = generator.generate_answer(
        question=question,
        retrieved_chunks=retrieved_chunks
    )

    print("=" * 80)
    print("FINAL ANSWER")
    print("=" * 80)
    print(answer)