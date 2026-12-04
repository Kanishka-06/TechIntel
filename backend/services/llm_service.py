
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# Load .env from the main project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

_client = None


def get_groq_client():
    global _client

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. Check your project's .env file."
        )

    if _client is None:
        _client = Groq(api_key=GROQ_API_KEY)

    return _client


def generate_text(prompt, context="", system_instruction=None):
    client = get_groq_client()

    messages = [
        {
            "role": "system",
            "content": system_instruction or (
                "You are TechIntel, an academic document analysis assistant. "
                "Use the supplied document evidence carefully. "
                "Do not invent facts or citations. "
                "If information is missing, clearly say so."
            )
        },
        {
            "role": "user",
            "content": (
                f"Context:\n{context}\n\n"
                f"Task:\n{prompt}"
            )
        }
    ]

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.2,
        max_completion_tokens=2000
    )

    return response.choices[0].message.content.strip()
