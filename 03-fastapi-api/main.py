from collections.abc import AsyncIterable

from fastapi import FastAPI, HTTPException
from fastapi.sse import EventSourceResponse, ServerSentEvent
from openai import APIError
from pydantic import BaseModel, Field

from ai_labs.llm import get_async_client, get_model
from ai_labs.models import Triage
from ai_labs.triage import triage

app = FastAPI()

# Message shown when Groq is down, slow or rate limited.
SERVICE_DOWN = "The AI service is not available. Please try again later."


# Request body for /triage. Empty or very long messages get a 422.
class TriageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


# Simple check that the server is running.
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


# Triage uses the sync client, so this is a plain def: FastAPI runs it in a thread.
@app.post("/triage")
def triage_message(request: TriageRequest) -> Triage:
    try:
        return triage(request.message)
    except APIError:
        raise HTTPException(status_code=503, detail=SERVICE_DOWN)
    except RuntimeError:
        raise HTTPException(
            status_code=502, detail="The AI service returned a bad answer."
        )


# Chat prompt and request/response shapes.
CHAT_PROMPT = (
    "You are a support assistant for an online shop. Answer in 2 to 3 short sentences."
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    answer: str


# Chat uses the async client with await, so it does not block the server.
@app.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    client = get_async_client()
    try:
        response = await client.chat.completions.create(
            model=get_model(),
            messages=[
                {"role": "system", "content": CHAT_PROMPT},
                {"role": "user", "content": request.message},
            ],
            temperature=0,
        )
    except APIError:
        raise HTTPException(status_code=503, detail=SERVICE_DOWN)
    return ChatResponse(answer=response.choices[0].message.content)


# Same answer streamed as Server-Sent Events. The status is already 200
# when streaming starts, so errors are sent as an "error" event.
@app.post("/chat/stream", response_class=EventSourceResponse)
async def chat_stream(request: ChatRequest) -> AsyncIterable[ServerSentEvent]:
    client = get_async_client()
    try:
        stream = await client.chat.completions.create(
            model=get_model(),
            messages=[
                {"role": "system", "content": CHAT_PROMPT},
                {"role": "user", "content": request.message},
            ],
            temperature=0,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield ServerSentEvent(
                    data=chunk.choices[0].delta.content, event="token"
                )
    except APIError:
        yield ServerSentEvent(data=SERVICE_DOWN, event="error")
        return
    yield ServerSentEvent(raw_data="[DONE]", event="done")
