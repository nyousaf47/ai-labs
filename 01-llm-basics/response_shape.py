"""Make one call and print everything that comes back: status, headers and JSON body.

Shows the full shape of a chat completion reply, so we know which fields we can use.
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

provider = os.environ["LLM_PROVIDER"].upper()
model = os.environ[f"{provider}_MODEL"]

client = OpenAI(
    base_url=os.environ[f"{provider}_BASE_URL"],
    api_key=os.environ[f"{provider}_API_KEY"],
)

# with_raw_response keeps the HTTP layer (status and headers) as well as the body.
raw = client.chat.completions.with_raw_response.create(
    model=model,
    messages=[
        {"role": "system", "content": "Answer in 1 short sentence."},
        {"role": "user", "content": "What is a token?"},
    ],
)

print("HTTP status:", raw.status_code)

print("\nRate limit headers:")
for name, value in raw.headers.items():
    if name.startswith("x-ratelimit"):
        print(f"  {name}: {value}")

# parse() turns the body into the same object that create() returns.
response = raw.parse()

print("\nJSON body:")
print(response.model_dump_json(indent=2))
