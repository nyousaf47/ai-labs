"""Ask the same question at temperature 0 and 1, three times each, on Groq.

Shows that 0 gives the same answer each time and 1 gives varied answers.
Save the output with:
    uv run 01-llm-basics/temperature.py > 01-llm-basics/temperature-results.txt
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

MODEL = "openai/gpt-oss-20b"
QUESTION = "Suggest one name for a new coffee shop. Reply with the name only."

load_dotenv()

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
)

for temp in [0, 1]:
    print(f"=== Temperature {temp} ===")
    for run in range(3):
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": QUESTION}],
            temperature=temp,
        )
        print(f"Run {run + 1}:", response.choices[0].message.content)
