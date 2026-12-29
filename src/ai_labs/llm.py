import os
from functools import cache

from dotenv import load_dotenv
from openai import AsyncOpenAI, OpenAI

# Groq settings come from .env. Clients are created on first use, not on import,
# so importing this file needs no API key (tests rely on this).
load_dotenv()


@cache
def get_client() -> OpenAI:
    return OpenAI(
        base_url=os.environ["GROQ_BASE_URL"],
        api_key=os.environ["GROQ_API_KEY"],
        timeout=30.0,
    )


@cache
def get_async_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        base_url=os.environ["GROQ_BASE_URL"],
        api_key=os.environ["GROQ_API_KEY"],
        timeout=30.0,
    )


def get_model() -> str:
    return os.environ["GROQ_MODEL"]
