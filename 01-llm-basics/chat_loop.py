"""A terminal chat that keeps the message history, with a sliding window.

The model has no memory, so the full history is sent on every call.
Only the system message and the last MAX_HISTORY messages are kept.
Type 'exit' to stop.
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

# How many recent messages to keep, not counting the system message.
MAX_HISTORY = 4

# Load the provider, model and key from .env, so switching provider needs no code change.
load_dotenv()

provider = os.environ["LLM_PROVIDER"].upper()
model = os.environ[f"{provider}_MODEL"]

client = OpenAI(
    base_url=os.environ[f"{provider}_BASE_URL"],
    api_key=os.environ[f"{provider}_API_KEY"],
)

# The chat history. The model has no memory, so we resend this list on every call.
messages = [
    {"role": "system", "content": "You are a helpful assistant. Keep answers short."},
]

print(f"Chat with {provider} | {model}. Type 'exit' to stop.")

while True:
    # Read the user's message. Skip empty input, so no API call is wasted.
    question = input("\nYou: ").strip()

    if question == "exit":
        break

    if not question:
        continue

    messages.append({"role": "user", "content": question})

    # Sliding window: keep the system message plus the last MAX_HISTORY messages.
    if len(messages) > MAX_HISTORY + 1:
        messages = [messages[0]] + messages[-MAX_HISTORY:]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
    )

    # Save the answer to the history, so the next call includes it.
    answer = response.choices[0].message.content
    messages.append({"role": "assistant", "content": answer})

    print("AI:", answer)
    print(
        f"[history: {len(messages)} messages | input tokens: {response.usage.prompt_tokens}]"
    )
