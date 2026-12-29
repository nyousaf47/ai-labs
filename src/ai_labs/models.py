from typing import Literal

from pydantic import BaseModel, ConfigDict


# The triage shape the LLM must return.
# Fixed choices, all fields required, no extra fields (needed for strict mode).
class Triage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: Literal["billing", "shipping", "technical", "account", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str
