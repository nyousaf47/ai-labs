# 01 — LLM basics and first API call

**Goal:** call an LLM from Python, and explain tokens, context window and temperature in an interview.

**Read in this order:** the [plan](../topics/T01_LLM_BASICS.md), [LESSON.md](LESSON.md) to learn, the code in this folder to practise, then [NOTES.md](NOTES.md) to revise.

## What you learn

1. **An LLM call is an API call:** a key, a model and messages go out; an answer and token counts come back.
2. **The reply:** status, headers and the JSON body, and which fields we use: `content`, `finish_reason`, `usage`.
3. **Keys in `.env`:** python-dotenv, `.env.example`, and what to do if a key leaks.
4. **One SDK, many providers:** the OpenAI SDK calls Groq through an OpenAI-compatible API.
5. **Tokens, context window, temperature:** what they are and how they change cost, limits and answers.
6. **Chat history:** the model has no memory, so the app resends the history and trims it with a sliding window.

## Files

| File | What it is |
|---|---|
| [`LESSON.md`](LESSON.md) | The lesson: every idea in this topic, explained with examples and links to the official docs |
| [`NOTES.md`](NOTES.md) | Revision: the key code, common traps, and model answers to the interview questions |
| [`chat.py`](chat.py) | Asks one question, prints the answer, token counts and time. The provider comes from `.env` |
| [`response_shape.py`](response_shape.py) | Makes one call and prints everything that comes back: status, rate limit headers and the whole JSON body |
| [`temperature.py`](temperature.py) | Asks the same question 3 times at temperature 0 and 3 times at 1 |
| [`temperature-results.txt`](temperature-results.txt) | The saved output of `temperature.py` |
| [`chat_loop.py`](chat_loop.py) | A terminal chat that keeps the history, with a sliding window |
| [`list_models.py`](list_models.py) | Lists the models our Groq key can use |
| `.env.example` (repo root) | The environment variable names, with no keys. Copy it to `.env` |

## How to run

From the repo root:

```bash
cp .env.example .env                             # then add your Groq key in .env
uv sync                                          # install packages from uv.lock
uv run python 01-llm-basics/chat.py              # ask one question
uv run python 01-llm-basics/response_shape.py    # the whole reply: status, headers, JSON
uv run python 01-llm-basics/temperature.py       # temperature 0 vs 1
uv run python 01-llm-basics/chat_loop.py         # chat; type exit to stop
uv run python 01-llm-basics/list_models.py       # models our key can use
```

`LLM_PROVIDER` in `.env` picks the provider for `chat.py` and `chat_loop.py`: `groq` (Free plan, the default) or `openai` (paid, with your own key). `.env` is in `.gitignore`; only `.env.example` is committed.

## Results

**Tokens and speed:** the same question on two providers, one run each.

| Provider and model | Input tokens | Output tokens | Of which reasoning | Time |
|---|---|---|---|---|
| Groq, `openai/gpt-oss-20b` | 97 | 110 | 46 | 1.03 s |
| OpenAI, `gpt-6-luna` | 33 | 71 | 25 | 3.49 s |

Input differs because each provider wraps the messages in its own hidden format. One run is not proof of speed: the network and server load change it. A fair test averages several runs.

**Temperature:** *"Suggest one name for a new coffee shop."*

| Temperature | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| 0 | Bean & Bliss | Bean & Bliss | Bean & Bliss |
| 1 | BeanVista | Bean & Bloom | Bean & Bloom |

**Chat history:** input tokens grew every turn: 93 → 120 → 145 → 196. With `MAX_HISTORY = 4`, the model forgot the user's name by the third question.

## What surprised us

- The model has no memory at all. A chatbot only "remembers" because the app resends the whole history.
- Token counts are bigger than the text: hidden formatting and hidden reasoning both count, and both are charged.
- Temperature 0 is not exactly 0 on Groq: Groq changes it to `1e-8`. Answers at 0 are close to fixed, not guaranteed.

## Interview questions

Answer each one out loud, then compare with the model answers in [NOTES.md](NOTES.md#model-answers).

1. What is a token, and why does it matter for cost?
2. What is a context window? What happens when a chat is longer than it?
3. When do you set temperature to 0?
4. Does an LLM remember earlier chats? How does a chatbot "remember"?
5. How would you design an app so you can switch LLM providers easily?
6. Where do you keep API keys, and what do you do if one is committed by mistake?

**Terms to explain:** LLM, provider, inference, SDK, token, reasoning tokens, context window, temperature, system prompt, chat history, sliding window, rate limit, OpenAI-compatible API. Meanings are in the [glossary](../docs/GLOSSARY.md).
