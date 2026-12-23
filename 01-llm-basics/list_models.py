"""List the model IDs that the Groq API key can use."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
)

models = client.models.list()

for model in models.data:
    print(model.id)
