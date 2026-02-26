import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

def get_llm(model_name: str = "llama-3.1-8b-instant"):
    """
    Creates and returns a Groq LLM instance.
    Simple and direct initialization.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("Oops! GROQ_API_KEY is missing in your .env file.")

    return ChatGroq(
        api_key=api_key,
        model=model_name,
        temperature=0.7,
        streaming=True
    )
