from pydantic import ValidationError

from ai_labs.llm import get_client, get_model
from ai_labs.models import Triage

# Role and rules only. The schema carries the choices and the format.
SYSTEM_PROMPT = """You are a support triage assistant for an online shop.
Your job is to sort customer messages. You never reply to the customer.

Rules:
- Pick the category that fits the message best.
- Urgency:
  - high: money lost, the customer cannot use the service, or a safety issue.
  - medium: a problem that needs action, but nothing is lost yet.
  - low: a question or request with no problem.
- Write a summary of one short sentence, in English.
- Use only facts from the message. Do not invent anything.
"""


# Send the message with a strict JSON schema, then validate with Pydantic.
# A bad reply is retried once; after that, fail with a clear error.
def triage(message: str) -> Triage:
    client = get_client()
    for attempt in range(2):
        response = client.chat.completions.create(
            model=get_model(),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ],
            temperature=0,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "triage",
                    "strict": True,
                    "schema": Triage.model_json_schema(),
                },
            },
        )
        content = response.choices[0].message.content
        try:
            return Triage.model_validate_json(content)
        except ValidationError as error:
            print(f"Attempt {attempt + 1} failed: {error}")

    raise RuntimeError("Triage failed after 2 attempts.")
