# T01 — LLM basics and first API call

**Goal:** call an LLM from Python, and explain tokens, context window and temperature in an interview.

## 1. Learn (1 h)

- Groq with the OpenAI SDK: https://console.groq.com/docs/openai
- Groq models (pick one chat model): https://console.groq.com/docs/models
- Groq rate limits (Free plan): https://console.groq.com/docs/rate-limits
- Python project tool (uv): https://docs.astral.sh/uv/getting-started/installation/

## 2. Build (2–3 h)

Lab folder: `01-llm-basics/` (stand-alone: built before the product repo).

1. `.env` with `GROQ_API_KEY` (and `OPENAI_API_KEY` for step 4). Check `git status` does not show `.env`.
2. `chat.py`: one call through the OpenAI SDK to Groq. Print the answer and the token counts (input, output).
3. Same question at temperature 0 and 1, 3 times each. Save the outputs.
4. Change only `base_url`, key and model to call OpenAI once. Compare answer, speed and tokens.
5. `chat_loop.py`: a simple chat that keeps the message history. Show what happens when the history gets long.

Build in small pieces and explain each file out loud before committing.

## 3. Explain (30 min)

`01-llm-basics/README.md`:
- what a token is, and why cost and limits are counted in tokens
- the temperature results: when you would use 0 vs higher
- why the app sends the whole history every time (the model has no memory)
- why one SDK can call two providers (OpenAI-compatible APIs)

## 4. Interview prep (45 min)

**Terms:** LLM, token, context window, temperature, system prompt, chat history, inference, rate limit, OpenAI-compatible API.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What is a token, and why does it matter for cost?
2. What is a context window? What happens when a chat is longer than it?
3. When do you set temperature to 0?
4. Does an LLM remember earlier chats? How does a chatbot "remember"?
5. How would you design an app so you can switch LLM providers easily?
6. Where do you keep API keys, and what do you do if one is committed by mistake?

## Done when

- [ ] `01-llm-basics/` pushed; no key in any commit
- [ ] Both scripts run, and you can explain every line
- [ ] Folder README written
- [ ] 6 questions answered out loud and checked against the model answers
- [ ] Notes for T01 written (`notes/T01_LLM_BASICS.md`)
