"""Ask an LLM one question and print the answer, token usage and response time.

The provider, model and key come from .env (LLM_PROVIDER), so the same code
calls any OpenAI-compatible API, such as Groq or OpenAI.
"""

import os
import time

from dotenv import load_dotenv
from openai import OpenAI

# Read the chosen provider's settings from .env.
load_dotenv()

provider = os.environ["LLM_PROVIDER"].upper()
model = os.environ[f"{provider}_MODEL"]

client = OpenAI(
    base_url=os.environ[f"{provider}_BASE_URL"],
    api_key=os.environ[f"{provider}_API_KEY"],
)

question = input("Your question: ")

# Time only the API call.
start = time.perf_counter()

response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "system",
            "content": "You are a helpful assistant. Answer in 2 short sentences.",
        },
        {"role": "user", "content": question},
    ],
)

seconds = time.perf_counter() - start

answer = response.choices[0].message.content
print(f"\n[{provider} | {model}]")
print(answer)

# Token usage. Some providers do not send reasoning token details.
usage = response.usage
details = usage.completion_tokens_details
reasoning = details.reasoning_tokens if details else "not reported"

print("---")
print("Input tokens:", usage.prompt_tokens)
print("Output tokens:", usage.completion_tokens)
print("  of which reasoning:", reasoning)
print("Total tokens:", usage.total_tokens)
print(f"Time: {seconds:.2f} seconds")
