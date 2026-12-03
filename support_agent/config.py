import os

from openai import OpenAI


def create_client() -> OpenAI:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError("Set OPENAI_API_KEY in .env or your shell to run the app.")
    return OpenAI(api_key=key)
