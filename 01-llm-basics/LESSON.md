# T01 — LLM basics and first API call: lesson

This lesson teaches what happens when our code calls a large language model, in plain words, with examples from the code in this folder. Every section ends with **Read more** links to the official docs. You can learn the topic from this page alone; the links are there if you want more depth.

**Before you start:** you have done [T00](../00-python-basics/LESSON.md). You know uv, functions, dicts and lists. You do not need any AI experience.

**After this lesson you can:** call an LLM from Python, read the token counts in the reply, choose a temperature, keep a chat history, and switch provider without changing code.

## Contents

1. [What an LLM call is](#1-what-an-llm-call-is)
2. [API keys and .env](#2-api-keys-and-env)
3. [The OpenAI SDK and OpenAI-compatible APIs](#3-the-openai-sdk-and-openai-compatible-apis)
4. [Messages and roles](#4-messages-and-roles)
5. [Reading the reply](#5-reading-the-reply)
6. [Tokens](#6-tokens)
7. [Context window](#7-context-window)
8. [Temperature](#8-temperature)
9. [The model has no memory](#9-the-model-has-no-memory)
10. [Trimming the history: sliding window](#10-trimming-the-history-sliding-window)
11. [Rate limits](#11-rate-limits)
12. [Models change](#12-models-change)
13. [New Python in this topic](#13-new-python-in-this-topic)

---

## 1. What an LLM call is

### What a model is

A **model** is a program that makes a prediction from an input. We do not write its rules by hand. It learns them from examples.

Think of it as one big function:

```python
def model(input_numbers):
    # billions of multiply-and-add steps, using numbers called weights
    return output_numbers
```

A model only works with numbers. Text is turned into numbers on the way in (tokens, section 6), and the numbers that come out are turned back into text.

### What weights are

**Weights** are the numbers inside a model. At each step, the model multiplies its input by weights and adds the results. Change the weights and the same input gives a different output.

An example from normal code: a function that guesses a house price.

```python
def price(size_m2: float, rooms: int) -> float:
    return 1500 * size_m2 + 8000 * rooms + 20000
```

`1500`, `8000` and `20000` decide every answer. Here we chose them. In a model, nobody chooses them: the model learns them from data. Those learned numbers are the weights. (The added number, `20000`, is called a **bias**. Weights and biases together are the model's **parameters**. People often say "weights" for both.)

An LLM is the same idea at a huge size. Our model, `gpt-oss-20b`, has about 21 billion parameters. No person can read them or set them by hand.

### Training and inference

A model has two stages:

| Stage | What happens | Who does it | Cost |
|---|---|---|---|
| **Training** | The model reads a huge number of examples. After each one, its weights are nudged a little so its next guess is better. At the end, the weights are fixed | The model maker, like OpenAI or Meta | Huge: done once, before the model is released |
| **Inference** | The trained model runs with its fixed weights to answer a new input. The weights do not change | The provider who runs it, like Groq | A fraction of a second per call |

We only do inference. Our API calls never change the weights. This is why the model does not learn from our chats (section 9).

### What an LLM is

An **LLM** (large language model) is a model trained on a huge amount of text. Its one job is to predict the next token. For an input, it gives every possible next token a chance, for example:

```
"The customer wants a" →  refund 40%  ·  new 15%  ·  discount 10%  ·  ...   (made-up numbers)
```

One token is picked, added to the text, and the model runs again with the longer text. It repeats this, one token at a time, until the answer is done. How the token is picked from those chances is what temperature controls (section 8).

**Open-weight model.** Some makers publish the weights, so anyone can download and run the model. `gpt-oss-20b` is an open-weight model from OpenAI. That is why Groq can run it on its own servers. Other models, like OpenAI's GPT models, keep their weights private: only their maker runs them.

### The call

We do not run the model on our computer. A **provider** runs it on its servers and sells access through an API. Our code sends a request over HTTPS, and the provider sends back the answer. So an LLM call is an API call, like any `fetch` to a REST API.

```
our code ── request: key + model + messages ──► provider's servers (run the model)
         ◄── reply: answer + token counts ──────┘
```

Running a trained model to get an answer is called **inference**. Every API call is one inference.

In this course the provider is **Groq**, on its Free plan, so every call costs $0. Groq hosts open models made by others. Our model is `openai/gpt-oss-20b`: an open-weight model made by OpenAI and run by Groq.

**Read more:** [Google ML glossary: model, weight, parameter, training, inference](https://developers.google.com/machine-learning/glossary) · [Google ML crash course: large language models](https://developers.google.com/machine-learning/crash-course/llm) · [gpt-oss-20b model card](https://huggingface.co/openai/gpt-oss-20b) · [Groq: text chat](https://console.groq.com/docs/text-chat) · [Groq: models](https://console.groq.com/docs/models)

## 2. API keys and .env

An **API key** is the password that tells the provider who is calling. Anyone with our key can spend our limits, so it never goes in the code and never goes to GitHub.

We keep keys in a file named `.env` in the repo root:

```bash
LLM_PROVIDER=groq
GROQ_API_KEY=...                                # the real key, only in .env
GROQ_BASE_URL=https://api.groq.com/openai/v1
GROQ_MODEL=openai/gpt-oss-20b
```

- `.env` is listed in `.gitignore`, so git never commits it. Check with `git status`: `.env` must not show.
- `.env.example` is committed. It has the same names with empty keys, so a new reader knows what to fill in. `cp .env.example .env` starts a new setup.

**python-dotenv** reads `.env` into environment variables, like the `dotenv` npm package. Then `os.environ` reads them, like `process.env`:

```python
from dotenv import load_dotenv
import os

load_dotenv()                            # read .env into the environment
key = os.environ["GROQ_API_KEY"]         # a missing name raises KeyError: we find out at once
```

`.env` is for our own computer. In production, the server sets real environment variables, and `load_dotenv()` finds no file and changes nothing.

**If a key is committed by mistake:** revoke it first, in the provider's dashboard. **Revoke** means turn it off, so nobody can use it. Then make a new key and put it in `.env`. Deleting the commit is not enough: the key stays in the git history, and on a public repo we assume someone has copied it. GitHub also scans public repos for known key formats and can block a push that has one.

**Read more:** [python-dotenv](https://pypi.org/project/python-dotenv/) · [os.environ](https://docs.python.org/3/library/os.html#os.environ) · [GitHub: secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning)

## 3. The OpenAI SDK and OpenAI-compatible APIs

An **SDK** is a ready-made package that makes the API calls for us. We call a Python function; the SDK builds the HTTP request, sends it and turns the JSON reply into objects. We use the `openai` package.

Groq has an **OpenAI-compatible API**: it accepts the same requests and sends back the same reply shape as OpenAI. So the OpenAI SDK can call Groq. We only point it to a different URL:

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",   # Groq, not OpenAI
    api_key=os.environ["GROQ_API_KEY"],
)
```

**The provider becomes a setting.** In [`chat.py`](chat.py), the code builds the variable names from `LLM_PROVIDER`:

```python
provider = os.environ["LLM_PROVIDER"].upper()             # "groq" → "GROQ"
model = os.environ[f"{provider}_MODEL"]                   # reads GROQ_MODEL

client = OpenAI(
    base_url=os.environ[f"{provider}_BASE_URL"],          # reads GROQ_BASE_URL
    api_key=os.environ[f"{provider}_API_KEY"],            # reads GROQ_API_KEY
)
```

To call OpenAI instead, we change one word in `.env`: `LLM_PROVIDER=openai`. The code does not change. This matters for a real company: prices change, providers go down and models get retired. A switch should be a config change, not a rewrite.

**Mostly compatible, not fully.** Groq's docs list fields it does not support yet, like `logprobs` and `logit_bias`; sending them gives a `400` error. Anthropic also has an OpenAI-compatible endpoint, but its docs say it is mainly for testing and comparing models, not for production. For a provider with no compatible API, we would put every LLM call behind one function of our own, so a switch changes one place.

**Read more:** [Groq: OpenAI compatibility](https://console.groq.com/docs/openai) · [OpenAI Python SDK](https://github.com/openai/openai-python) · [Anthropic: OpenAI SDK compatibility](https://platform.claude.com/docs/en/api/openai-sdk)

## 4. Messages and roles

We send the model a list of **messages**. Each message is a dict with a `role` and its `content`:

| Role | Who writes it | What it is for |
|---|---|---|
| `system` | The developer | Rules for the model: tone, length, what to do. The user does not see it |
| `user` | The user | The question or request |
| `assistant` | The model | Its earlier answers, when we send a chat history |

```python
response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "You are a helpful assistant. Answer in 2 short sentences."},
        {"role": "user", "content": question},
    ],
)
```

The **system prompt** is how we shape every answer. "Answer in 2 short sentences" is a rule the user never typed, but the model follows it. T02 goes much deeper into prompts.

**Read more:** [Groq: text chat](https://console.groq.com/docs/text-chat) · [OpenAI: create chat completion](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)

## 5. Reading the reply

An API call gives back an HTTP response, like any REST call: a **status code**, **headers** and a **JSON body**. The SDK reads all three. If the status is 200, it turns the JSON body into a Python object and gives it to us. If not, it raises an error (see "When the call fails" below).

### The whole JSON body

This is the shape of a chat completion reply from Groq, from `gpt-oss-20b`. It follows Groq's API reference; `reasoning` is added because our model sends it. Values are shortened.

```jsonc
{
  "id": "chatcmpl-f51b2cd2-...",            // unique id of this reply
  "object": "chat.completion",              // what kind of object this is
  "created": 1730241104,                    // when, in Unix seconds
  "model": "openai/gpt-oss-20b",            // the model that answered
  "choices": [                              // the answers: one for us
    {
      "index": 0,
      "message": {
        "role": "assistant",                // always assistant in a reply
        "content": "A token is a small piece of text...",   // the answer
        "reasoning": "The user asks what a token is..."     // the hidden thinking (Groq, reasoning models)
      },
      "logprobs": null,                     // token chances; not supported on Groq
      "finish_reason": "stop"               // why the model stopped
    }
  ],
  "usage": {                                // the token counts: cost and limits
    "prompt_tokens": 97,                    // input
    "completion_tokens": 110,               // output, reasoning included
    "total_tokens": 207,                    // input + output
    "completion_tokens_details": { "reasoning_tokens": 46 },  // optional
    "queue_time": 0.037,                    // Groq: seconds waiting in line
    "prompt_time": 0.0007,                  // Groq: seconds reading the input
    "completion_time": 0.46,                // Groq: seconds writing the output
    "total_time": 0.46                      // Groq: prompt_time + completion_time
  },
  "system_fingerprint": "fp_179b0f92c9",   // the server setup that ran the model
  "x_groq": { "id": "req_01jbd6g2..." }     // Groq's own request id, for support
}
```

(Real JSON has no `//` comments; they are here to explain each field.)

The fields fall into three groups:

| Group | Fields | Do we use it? |
|---|---|---|
| **The answer** | `choices[0].message.content`, `choices[0].finish_reason` | Always |
| **The cost** | `usage.prompt_tokens`, `usage.completion_tokens`, `usage.total_tokens`, `usage.completion_tokens_details` | Always: log it for cost and limits |
| **Tracking** | `id`, `created`, `model`, `system_fingerprint`, `x_groq.id`, Groq's `*_time` fields | Log it, to trace a call or report a problem |

The `x_groq` field and the `*_time` fields are Groq's own additions. OpenAI does not send them, and sends a few others of its own, like `message.refusal` and `usage.prompt_tokens_details`. The core fields, `choices`, `message`, `content`, `finish_reason` and `usage`, are the same on both. That is what "OpenAI-compatible" gives us.

### Reading it in Python

The SDK gives us an object, so we use dots, not `["keys"]`:

```python
answer = response.choices[0].message.content    # the text the model wrote
reason = response.choices[0].finish_reason      # "stop", "length", ...
usage = response.usage                          # the token counts
print(usage.prompt_tokens, usage.completion_tokens)
```

- `choices` is a list because the API can return several answers for one request. We ask for one, so we read item `0`. Groq only allows one.
- The reply object is a Pydantic model (T00). `response.model_dump_json(indent=2)` prints the whole body as JSON.

Some providers send `usage.completion_tokens_details`, with the hidden reasoning tokens. Others send `None`. So we check before we read:

```python
details = usage.completion_tokens_details
reasoning = details.reasoning_tokens if details else "not reported"
```

### finish_reason: why the model stopped

Always check it. An answer can look fine and still be cut off.

| Value | Means | What we do |
|---|---|---|
| `stop` | The model finished on its own | Use the answer |
| `length` | It hit the token limit (`max_tokens` or the context window) and was cut off | The answer is incomplete: allow more tokens or shorten the input |
| `tool_calls` | It wants our code to run a tool | Comes in T06 |
| `content_filter` | Part of the answer was removed by a safety filter | Do not show it as a full answer |

### Status and headers

`create()` gives us only the body. To see the HTTP layer too, add `.with_raw_response`:

```python
raw = client.chat.completions.with_raw_response.create(model=model, messages=messages)
print(raw.status_code)                                  # 200
print(raw.headers.get("x-ratelimit-remaining-requests"))   # requests left today
response = raw.parse()                                  # the same object create() returns
```

The headers that matter most are the `x-ratelimit-...` headers: how many requests and tokens we have left (section 11).

### When the call fails

If the status is not 200, there is no body to read. The SDK raises an error instead, one class per status:

| Status | SDK error | Usual cause |
|---|---|---|
| 400 | `openai.BadRequestError` | A wrong field, like `logprobs` on Groq |
| 401 | `openai.AuthenticationError` | A missing, wrong or revoked key |
| 404 | `openai.NotFoundError` | A wrong or retired model name (section 12) |
| 429 | `openai.RateLimitError` | Over a rate limit (section 11) |
| 500 and above | `openai.InternalServerError` | A problem on the provider's side |
| No status | `openai.APIConnectionError` | No network, or a timeout |

The SDK already retries some failures, like timeouts, twice by default. After that, the error reaches our code. For now our scripts let it stop the program with a clear message; later topics catch it and answer the customer politely.

### Timing the call

`time.perf_counter()` gives a clock in seconds for measuring. We read it before and after the call, and the difference is the time the API took:

```python
start = time.perf_counter()
response = client.chat.completions.create(...)
seconds = time.perf_counter() - start
print(f"Time: {seconds:.2f} seconds")            # 2 decimal places
```

**In our code:** [`response_shape.py`](response_shape.py) makes one call and prints the status, the rate limit headers and the whole JSON body. Run it to see a real reply. [`chat.py`](chat.py) reads only what it needs: the answer, the token counts and the time.

**Read more:** [Groq: API reference, chat completions](https://console.groq.com/docs/api-reference) · [OpenAI: chat completion object and finish_reason](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create) · [Groq: reasoning field](https://console.groq.com/docs/reasoning) · [OpenAI Python SDK: errors and raw responses](https://github.com/openai/openai-python) · [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)

## 6. Tokens

A **token** is a small piece of text. The model reads and writes tokens, not words or letters. Short common words are often one token. Long words are split into pieces.

Rough sizes for English text:

- 1 token is about 4 characters.
- 1 token is about ¾ of a word.
- 100 tokens are about 75 words.

These are estimates. Other languages and code can split into more tokens.

**Why tokens matter:** everything is counted in tokens.

| Counted in tokens | Why it matters |
|---|---|
| Cost | Providers charge per million input tokens and per million output tokens. Output usually costs more |
| Rate limits | Tokens per minute and per day (section 11) |
| Context window | The most tokens one request can hold (section 7) |

For example, Groq's model page for `gpt-oss-20b` lists $0.17 per million input tokens and $0.36 per million output tokens for paid use (checked 23 Dec 2026). On the Free plan we pay nothing, but the same counts fill our limits.

**Input and output tokens.** Input is everything we send: system prompt, history and question. Output is everything the model writes.

**Hidden tokens.** The counts are bigger than the text we see, for two reasons:

- **Formatting.** The provider wraps our messages in its own hidden format before the model reads them. The same question gave 97 input tokens on Groq and 33 on OpenAI.
- **Reasoning tokens.** A reasoning model, like `gpt-oss-20b`, thinks before it answers. We do not see that thinking, but it counts as output, so we pay for it and it fills our limits. On Groq, 46 of the 110 output tokens were reasoning.

So we never guess token counts from the text. We read them from `response.usage`.

**Read more:** [OpenAI: what are tokens](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them) · [Groq: reasoning](https://console.groq.com/docs/reasoning) · [Groq: gpt-oss-20b](https://console.groq.com/docs/model/openai/gpt-oss-20b)

## 7. Context window

The **context window** is the most tokens a model can handle in one request. It holds everything together: the system prompt, the whole chat history, the new question and the answer the model writes.

For `gpt-oss-20b` on Groq, the context window is 131,072 tokens, and one answer can be at most 65,536 tokens.

When a request is bigger than the context window, the API returns an error. A long chat gets there in the end, because the history grows every turn (section 9). Before that, a long history already costs more on every call.

**Read more:** [Groq: gpt-oss-20b limits](https://console.groq.com/docs/model/openai/gpt-oss-20b)

## 8. Temperature

**Temperature** controls how random the answer is. At every step, the model has a list of possible next tokens, each with a chance:

- **Low temperature (0):** the model almost always picks the most likely token. The same input gives the same answer.
- **Higher temperature (0.7–1 or more):** the model takes more chances on less likely tokens. Answers vary more.

We asked the same question 6 times: *"Suggest one name for a new coffee shop. Reply with the name only."*

| Temperature | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| 0 | Bean & Bliss | Bean & Bliss | Bean & Bliss |
| 1 | BeanVista | Bean & Bloom | Bean & Bloom |

| Use | When | Examples |
|---|---|---|
| 0, or close to it | The same input should give the same output | Support answers, facts, pulling data out of text, classifying messages |
| 0.7–1 | We want different ideas | Names, marketing text, brainstorming |

Two things to know:

- **0 is not 100% the same every time.** Small differences can still happen. Groq even changes a temperature of 0 to a tiny number above 0 (`1e-8`). Groq accepts values above 0 up to 2.
- **Temperature is randomness, not quality.** A higher value does not make the model smarter or more relevant.

**In our code:** [`temperature.py`](temperature.py) runs the test above. Its output is in [`temperature-results.txt`](temperature-results.txt).

**Read more:** [Groq: OpenAI compatibility, temperature](https://console.groq.com/docs/openai) · [Groq: text chat](https://console.groq.com/docs/text-chat)

## 9. The model has no memory

An LLM does not remember earlier calls. Each request is independent: the model only sees what is in that request. This is called **stateless**.

So how does a chatbot remember? **The app keeps the history.** We keep a list of messages, and we send the whole list on every call:

```python
messages = [                                          # made once, before the loop
    {"role": "system", "content": "You are a helpful assistant. Keep answers short."},
]

while True:
    question = input("\nYou: ").strip()
    if question == "exit":
        break
    if not question:                                  # empty input: no API call wasted
        continue

    messages.append({"role": "user", "content": question})
    response = client.chat.completions.create(model=model, messages=messages)

    answer = response.choices[0].message.content
    messages.append({"role": "assistant", "content": answer})   # saved for the next call
    print("AI:", answer)
```

- The list is made **before** the loop. Inside the loop, it would reset every turn and the memory would be lost.
- After every answer, we append it as an `assistant` message, so the next call includes it.

What we saw in [`chat_loop.py`](chat_loop.py):

1. **Without history:** we sent only the new question. We told the model a name, and on the next message it did not know it.
2. **With history:** it remembered.
3. **Input tokens grow**, because each call resends everything before it:

| Turn | Messages sent | Input tokens |
|---|---|---|
| 1 | 2 | 93 |
| 2 | 4 | 120 |
| 3 | 6 | 145 |
| 4 | 8 | 196 |

A long chat costs more on every turn, and in the end it is bigger than the context window.

**Read more:** [OpenAI: conversation state](https://developers.openai.com/api/docs/guides/conversation-state)

## 10. Trimming the history: sliding window

The simplest fix is a **sliding window**: always keep the system message, plus only the last few messages.

```python
MAX_HISTORY = 4      # recent messages to keep, not counting the system message

if len(messages) > MAX_HISTORY + 1:
    messages = [messages[0]] + messages[-MAX_HISTORY:]
```

- `messages[0]` is the system message. We always keep it, or the model loses its rules.
- `messages[-MAX_HISTORY:]` is the last 4 messages (negative slices count from the end).
- `[a] + list` joins two lists, like `[a, ...rest]` in JavaScript.

**The trade-off:** tokens and cost stay under control, and we never reach the context window. But the model forgets older messages. In our test, with `MAX_HISTORY = 4`, it forgot the name by the third question, because the first message was trimmed off.

Other ways, for later topics: **summarise** old messages into one short message, so important details stay, or save key facts (like the customer's name) and put them in the system prompt.

**In our code:** [`chat_loop.py`](chat_loop.py) has the sliding window and prints the history length and input tokens after each answer.

**Read more:** [OpenAI: conversation state, managing the context window](https://developers.openai.com/api/docs/guides/conversation-state)

## 11. Rate limits

A **rate limit** is how much the provider lets us use in a period of time. Groq counts four things:

| Short name | Means |
|---|---|
| RPM | Requests per minute |
| RPD | Requests per day |
| TPM | Tokens per minute |
| TPD | Tokens per day |

For `openai/gpt-oss-20b` on the Free plan, Groq lists 10 requests per minute, 100 per day, 8K tokens per minute and 200K tokens per day (checked 23 Dec 2026). Limits change, so check the page.

When we go over a limit, the API returns **`429 Too Many Requests`**, with a `retry-after` header that says how long to wait. Every reply also carries `x-ratelimit-...` headers that show what is left. This is one more reason the sliding window matters: a long history fills the tokens-per-minute limit fast.

**Read more:** [Groq: rate limits](https://console.groq.com/docs/rate-limits)

## 12. Models change

Providers add models and retire old ones. A model we picked can stop working: an older model, `llama-3.1-8b-instant`, returned a `404` when we called it. The fix was to change one name in `.env`, because the model name lives in config, not in the code.

[`list_models.py`](list_models.py) asks the Groq API which models our key can use:

```python
models = client.models.list()
for model in models.data:
    print(model.id)
```

**Read more:** [Groq: models](https://console.groq.com/docs/models)

## 13. New Python in this topic

| TypeScript | Python |
|---|---|
| `process.env.KEY` | `os.environ["KEY"]` |
| `` `${p}_MODEL` `` | `f"{p}_MODEL"` |
| `s.toUpperCase()` | `s.upper()` |
| `s.trim()` | `s.strip()` |
| `prompt("You: ")` | `input("You: ")` |
| `while (true) {}` | `while True:` |
| `break` / `continue` | `break` / `continue` |
| `if (!text)` | `if not text:` (an empty string is false) |
| `c ? a : b` | `a if c else b` |
| `arr.push(x)` | `items.append(x)` |
| `arr.slice(-4)` | `items[-4:]` |
| `[a, ...rest]` | `[a] + rest` |
| `n.toFixed(2)` | `f"{n:.2f}"` |
| `performance.now()` (ms) | `time.perf_counter()` (seconds) |
| `const MAX = 4` | `MAX = 4` (capitals mean "do not change") |

**Read more:** [input()](https://docs.python.org/3/builtins/functions.html#input) · [Conditional expressions](https://docs.python.org/3/reference/expressions.html#conditional-expressions) · [Format spec](https://docs.python.org/3/library/string.html#format-specification-mini-language)

---

**Next:** run the code in this folder (see the [README](README.md)), then revise with [NOTES.md](NOTES.md) and answer the interview questions.
