# Answer a question from the help articles: search, rerank, then ask the LLM to
# answer only from the top chunks and cite their ids. Code checks the citations.

import sys

from pydantic import BaseModel, ConfigDict, ValidationError

from ai_labs.knowledge import Chunk
from ai_labs.llm import get_client, get_model
from ai_labs.store import connect
from hybrid import HybridIndex
from pg_search import db_index
from rerank import rerank

SYSTEM_PROMPT = """You are a support assistant for an online shop called Demo Store.
Answer the customer's question using only the help article chunks below.

Rules:
- Use only facts from the chunks. Never use outside knowledge, and never guess.
- If the chunks do not contain the answer, set answerable to false and say you
  do not know, in one short sentence.
- Cite the id of every chunk you used, like "refunds-2", in sources.
- Keep the answer short: two or three sentences, in plain English.
"""


# The reply the LLM must return. No extra fields (needed for strict mode).
class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answerable: bool
    answer: str
    sources: list[str]


# Put the chunks into the user message, each one with its id.
def build_prompt(question: str, chunks: list[Chunk]) -> str:
    context = "\n\n".join(f"[{chunk.id}] {chunk.text}" for chunk in chunks)
    return f"Help article chunks:\n\n{context}\n\nCustomer question: {question}"


# Return what is wrong with the citations, or None if they are fine.
# Every source must be a chunk we sent; an answer needs at least one source;
# "I don't know" must have none.
def citation_problem(answer: Answer, chunks: list[Chunk]) -> str | None:
    sent = {chunk.id for chunk in chunks}
    unknown = [source for source in answer.sources if source not in sent]
    if unknown:
        return f"cites chunks that were not sent: {unknown}"
    if answer.answerable and not answer.sources:
        return "answers without a source"
    if not answer.answerable and answer.sources:
        return "says it does not know, but cites sources"
    return None


# Ask the LLM with a strict JSON schema, then check the reply in code.
# A bad reply is retried once; after that, fail with a clear error.
def generate(question: str, chunks: list[Chunk]) -> Answer:
    for attempt in range(2):
        response = get_client().chat.completions.create(
            model=get_model(),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_prompt(question, chunks)},
            ],
            temperature=0,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "answer",
                    "strict": True,
                    "schema": Answer.model_json_schema(),
                },
            },
        )
        try:
            answer = Answer.model_validate_json(response.choices[0].message.content)
        except ValidationError as error:
            print(f"Attempt {attempt + 1}: bad reply: {error}")
            continue
        problem = citation_problem(answer, chunks)
        if problem is None:
            return answer
        print(f"Attempt {attempt + 1}: {problem}")
    raise RuntimeError("Answer failed after 2 attempts.")


# The full RAG flow: hybrid top 10 -> rerank to top 3 -> LLM answer.
def ask(question: str, index: HybridIndex) -> tuple[Answer, list[Chunk]]:
    top = rerank(question, index.search(question, 10), k=3)
    chunks = [chunk for chunk, _ in top]
    return generate(question, chunks), chunks


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "How long until I get my money back?"
    answer, chunks = ask(question, db_index(connect()))
    print(f"Q: {question}")
    print(f"Sent: {', '.join(chunk.id for chunk in chunks)}")
    print(f"A: {answer.answer}")
    print(f"Sources: {', '.join(answer.sources) or 'none'}")
