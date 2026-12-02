# Import Gemini client
from generation.gemini_client import GeminiClient


class AnswerGenerator:
    """
    Uses retrieved filing chunks as evidence
    and asks Gemini to generate a grounded answer.
    """

    def __init__(self):
        # Create Gemini client object
        self.gemini = GeminiClient()

    def build_prompt(self, question: str, retrieved_chunks: list[dict]) -> str:
        """
        Build a strict RAG prompt using retrieved evidence only.
        """

        evidence_blocks = []

        # Convert retrieved chunks into readable evidence blocks
        for index, chunk in enumerate(retrieved_chunks, start=1):
            evidence_blocks.append(
                f"""
[EVIDENCE {index}]
Ticker: {chunk.get("ticker")}
Form Type: {chunk.get("form_type")}
Filing Date: {chunk.get("filing_date")}
Source File: {chunk.get("source_file")}
Chunk Index: {chunk.get("chunk_index")}

Text:
{chunk.get("text")}
"""
            )

        evidence_text = "\n".join(evidence_blocks)

        prompt = f"""
You are Financial Filings RAG Copilot.

Your job:
Answer the user's question using ONLY the provided SEC filing evidence.

Rules:
1. Do not use outside knowledge.
2. If the evidence is not enough, say:
   "I do not have enough evidence in the retrieved filings to answer this."
3. Include citations using evidence numbers like [EVIDENCE 1].
4. Be clear, professional, and concise.
5. Do not provide investment advice.

User Question:
{question}

Retrieved SEC Filing Evidence:
{evidence_text}

Final Answer:
"""

        return prompt

    def generate_answer(self, question: str, retrieved_chunks: list[dict]) -> str:
        """
        Generate final answer from Gemini using retrieved evidence.
        """

        # Build grounded prompt
        prompt = self.build_prompt(
            question=question,
            retrieved_chunks=retrieved_chunks
        )

        # Send prompt to Gemini
        answer = self.gemini.generate(prompt)

        return answer