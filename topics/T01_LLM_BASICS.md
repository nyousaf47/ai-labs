# T01 — LLM basics and first API call

**Status:** LOCKED. Links checked 23 Dec 2026.

**Goal:** call an LLM from Python, and explain tokens, context window and temperature in an interview.

## 1. Learn (1 h)

- Groq with the OpenAI SDK: https://console.groq.com/docs/openai
- Groq text chat (messages and roles): https://console.groq.com/docs/text-chat
- Groq models (pick one chat model): https://console.groq.com/docs/models
- Groq rate limits (Free plan): https://console.groq.com/docs/rate-limits
- Tokens, in plain words: https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them
- Conversation state (why the app resends history): https://developers.openai.com/api/docs/guides/conversation-state

| JavaScript / TypeScript | Python |
|---|---|
| `dotenv` + `process.env.KEY` | `python-dotenv` + `os.environ["KEY"]` |
| `openai` npm package | `openai` Python package (same API) |
| `readline` / `prompt()` | `input()` |
| `performance.now()` | `time.perf_counter()` |

## 2. Build (2–3 h)

Lab folder: `01-llm-basics/` (stand-alone: built before the product repo).

1. `uv add openai python-dotenv`.
2. Copy `.env.example` to `.env`, add `GROQ_API_KEY`. Check `git status` does not show `.env`.
3. `chat.py`: one call through the OpenAI SDK to Groq. Print the answer, the token counts (input, output, reasoning) and the time.
4. `response_shape.py`: print the status, rate limit headers and the whole JSON reply. Name each field.
5. `temperature.py`: the same question at temperature 0 and 1, 3 times each. Save the output to `temperature-results.txt`.
6. Optional, paid: with your own OpenAI key, change only `LLM_PROVIDER` in `.env` and run `chat.py` once. Compare answer, speed and tokens. Skip it to stay at $0.
7. `chat_loop.py`: a terminal chat that keeps the message history. Watch input tokens grow, then add a sliding window and see what the model forgets.
8. `list_models.py`: list the models your Groq key can use.

Build in small pieces and explain each file out loud before committing.

## 3. Explain (30 min)

`01-llm-basics/README.md`, `LESSON.md` and `NOTES.md` (see `AGENTS.md`, "Publishing a topic"):
- what a token is, and why cost and limits are counted in tokens
- the temperature results: when you would use 0 vs higher
- why the app sends the whole history every time (the model has no memory)
- why one SDK can call two providers (OpenAI-compatible APIs)

## 4. Interview prep (45 min)

**Terms:** LLM, provider, inference, SDK, token, reasoning tokens, context window, temperature, system prompt, chat history, sliding window, rate limit, OpenAI-compatible API.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What is a token, and why does it matter for cost?
2. What is a context window? What happens when a chat is longer than it?
3. When do you set temperature to 0?
4. Does an LLM remember earlier chats? How does a chatbot "remember"?
5. How would you design an app so you can switch LLM providers easily?
6. Where do you keep API keys, and what do you do if one is committed by mistake?

## Done when

- [ ] `01-llm-basics/` pushed; no key in any commit
- [ ] `chat.py`, `temperature.py` and `chat_loop.py` run, and you can explain every line
- [ ] `README.md`, `LESSON.md` and `NOTES.md` written in `01-llm-basics/`
- [ ] 6 questions answered out loud and checked against the model answers
- [ ] Glossary and question bank rows for T01 added
