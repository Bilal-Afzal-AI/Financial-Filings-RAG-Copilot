# os helps us read environment variables from .env
import os

# dotenv loads values from the .env file
from dotenv import load_dotenv

# Gemini SDK from Google
import google.generativeai as genai


# Load environment variables from .env
load_dotenv()


class GeminiClient:
    """
    Small wrapper class for Gemini API calls.
    """

    def __init__(self):
        # Read Gemini API key from .env
        api_key = os.getenv("GEMINI_API_KEY")

        # Stop clearly if API key is missing
        if not api_key or api_key == "your_real_gemini_api_key_here":
            raise ValueError("GEMINI_API_KEY is missing or not set correctly in .env")

        # Configure Gemini SDK
        genai.configure(api_key=api_key)

        # Use Gemini model for answer generation
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def generate(self, prompt: str) -> str:
        """
        Send prompt to Gemini and return generated answer.
        """

        # Generate content from Gemini
        response = self.model.generate_content(prompt)

        # Return clean answer text
        return response.text