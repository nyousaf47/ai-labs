import json
import os

from dotenv import load_dotenv
from openai import OpenAI

# Groq client and model, read from .env.
load_dotenv()
client = OpenAI(
    base_url=os.environ["GROQ_BASE_URL"],
    api_key=os.environ["GROQ_API_KEY"],
)
MODEL = os.environ["GROQ_MODEL"]

MESSAGE = (
    "I was charged twice for my order #4521 and nobody answers my emails. Fix this now!"
)

# Vague prompt: no system prompt, no role, rules or format.
vague = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": f"Look at this message: {MESSAGE}"}],
    temperature=0,
)
print("=== VAGUE PROMPT ===")
print(vague.choices[0].message.content)

# Clear prompt: role, rules, output format and one example (one-shot).
SYSTEM_PROMPT = """You are a support triage assistant for an online shop.
Your job is to sort customer messages. You never reply to the customer.

Rules:
- Pick exactly one category: billing, shipping, technical, account, other.
- Pick exactly one urgency: low, medium, high.
- Write a summary of one short sentence, in English.
- Use only facts from the message. Do not invent anything.

Output format: only JSON, no other text.

Example:
Message: "My package says delivered but it is not here."
Output: {"category": "shipping", "urgency": "medium", "summary": "Package marked delivered but not received."}
"""

clear = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": MESSAGE},
    ],
    temperature=0,
)
print("\n=== CLEAR PROMPT ===")
print(clear.choices[0].message.content)

# Parse the clear answer. This works here, but nothing forces valid JSON yet.
data = json.loads(clear.choices[0].message.content)
print("\n=== PARSED ===")
print("Category:", data["category"])
print("Urgency:", data["urgency"])
