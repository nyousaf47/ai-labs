# T01 — LLM basics: notes

Revision notes for this topic. To learn it, read [LESSON.md](LESSON.md) first. The topic overview is in [README.md](README.md).

## Big ideas

- **A model is a function with learned numbers.** Its weights are learned in training and fixed after; an API call is inference and never changes them. An LLM predicts the next token, one at a time.
- **An LLM call is an API call.** Our code sends a key, a model and messages; the provider's servers run the model and send back the answer and token counts.
- **Tokens are the unit of everything:** cost, rate limits and the context window. Counts include hidden formatting (input) and hidden reasoning (output), so read them from `response.usage`.
- **Temperature controls randomness, not quality.** 0 for the same answer every time (support, extraction); higher for ideas.
- **The model has no memory.** The app keeps the `messages` list and resends it every call. Input tokens grow each turn, so trim (sliding window) or summarise.
- **The provider is a setting, not code.** Groq has an OpenAI-compatible API, so one SDK calls both. `LLM_PROVIDER` in `.env` picks the URL, key and model.
- **Models get retired.** Keep the model name in config and check the provider's model list.

## How a call flows

```
uv run python 01-llm-basics/chat.py
        │
        ▼
load_dotenv() ── .env: LLM_PROVIDER=groq → GROQ_BASE_URL, GROQ_API_KEY, GROQ_MODEL
        │
        ▼
OpenAI(base_url, api_key) ──► chat.completions.create(model, messages) ──► Groq servers
                                                                              │
        ◄──────────── choices[0].message.content + usage (tokens) ◄───────────┘

chat_loop.py: messages = [system] → append user → (trim) → call → append assistant → repeat
```

## Key code

```python
provider = os.environ["LLM_PROVIDER"].upper()          # "groq" → "GROQ"
client = OpenAI(
    base_url=os.environ[f"{provider}_BASE_URL"],
    api_key=os.environ[f"{provider}_API_KEY"],
)

response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "Answer in 2 short sentences."},
        {"role": "user", "content": question},
    ],
    temperature=0,                                     # optional
)
answer = response.choices[0].message.content           # choices has 1 item
usage = response.usage                                 # prompt_tokens, completion_tokens

details = usage.completion_tokens_details              # can be None on some providers
reasoning = details.reasoning_tokens if details else "not reported"

finish = response.choices[0].finish_reason            # "stop" ok; "length" = cut off

raw = client.chat.completions.with_raw_response.create(...)  # status + headers too
raw.status_code, raw.headers.get("x-ratelimit-remaining-tokens"), raw.parse()

if len(messages) > MAX_HISTORY + 1:                    # sliding window
    messages = [messages[0]] + messages[-MAX_HISTORY:]
```

## The reply, in short

```
HTTP 200 + headers (x-ratelimit-...)
{ id, object, created, model,
  choices: [ { index, message: { role, content, reasoning }, logprobs, finish_reason } ],
  usage: { prompt_tokens, completion_tokens, total_tokens, completion_tokens_details },
  system_fingerprint, x_groq }
not 200 → SDK raises: 400 BadRequest · 401 Authentication · 404 NotFound · 429 RateLimit · 5xx InternalServer
```

## Numbers to remember

| What | Value |
|---|---|
| 1 token | About 4 characters, or ¾ of a word |
| `gpt-oss-20b` context window (Groq) | 131,072 tokens; max output 65,536 |
| Same question, input tokens | Groq 97, OpenAI 33 (hidden formatting) |
| Output tokens (reasoning) | Groq 110 (46), OpenAI 71 (25) |
| Temperature 0, 3 runs | Bean & Bliss ×3 |
| Temperature 1, 3 runs | BeanVista, Bean & Bloom, Bean & Bloom |
| Chat loop input tokens | 93 → 120 → 145 → 196 |
| Over a rate limit | `429 Too Many Requests` + `retry-after` |

## Common traps

- The `messages` list goes **before** the loop. Inside it, the history resets every turn.
- Append the model's answer as an `assistant` message, or the next call does not know what it said.
- Trimming must keep `messages[0]`, the system message, or the model loses its rules.
- An answer with `finish_reason` `"length"` was cut off. Check it, not only `content`.
- `completion_tokens_details` can be `None`. Check it before reading `reasoning_tokens`.
- Temperature 0 is close to fixed, not guaranteed. Groq turns 0 into `1e-8`.
- "OpenAI-compatible" means mostly: Groq rejects some fields, like `logprobs`, with a `400`.
- A hard-coded model name breaks when the model is retired. Keep it in `.env`.
- Deleting a commit does not remove a leaked key from git history. Revoke it first.

## Terms

Model, weights, parameters, training, open-weight model, LLM, provider, inference, SDK, finish_reason, usage, API key, python-dotenv, token, input/output tokens, reasoning tokens, context window, temperature, system prompt, chat history, stateless, sliding window, rate limit, OpenAI-compatible API, revoke. Meanings: [glossary](../docs/GLOSSARY.md).

## Model answers

Try each question first: say or write the answer without looking, then compare. The questions alone are in the [README](README.md#interview-questions).

Each answer is general: it answers the question, and nothing more. Under "More detail" are the follow-up questions, and **My example**: use it when someone asks "Have you done this?"

**1. What is a token, and why does it matter for cost?**

A token is a small piece of text that the model reads and writes. In English, it's about three quarters of a word. It matters because providers charge per token, for input and for output, and output usually costs more. Limits are counted in tokens too. So a shorter prompt and a shorter answer cost less.

*Remember: about ¾ of a word. Pay for input and output.*

<details>
<summary>More detail</summary>

- *Are there tokens I don't see?* Yes. Providers add hidden formatting, and reasoning models use hidden thinking tokens. I pay for those too.
- *How do you know the real number?* I read it from the `usage` field in the API response. I don't guess from the text.
- *My example:* I sent the same question to two providers. One counted 97 input tokens, the other 33. The difference was hidden formatting.
</details>

**2. What is a context window? What happens when a chat is longer than it?**

A context window is the most tokens a model can handle in one request. It includes the system prompt, the chat history, the new question and the answer. If a chat gets too long, the API returns an error. So the app must make it shorter: keep only the last few messages, or summarise the old ones.

*Remember: the limit of one request. Too long → trim or summarise.*

<details>
<summary>More detail</summary>

- *Why does a chat keep growing?* The model has no memory, so the app sends the whole chat every time.
- *What is a sliding window?* Always keep the system prompt, plus only the last few messages.
- *What is the trade-off?* The model loses older details. A summary keeps the important ones, but needs one more call.
- *My example:* I built a chat with a sliding window. It kept the cost under control, but it forgot the user's name after two turns.
</details>

**3. When do you set temperature to 0?**

Temperature controls how random the answer is. I set it to 0 when I want the same answer for the same input, for example for support answers, classifying messages, or pulling data out of text. I use a higher value when I want different ideas, like names or marketing text. Even at 0, small differences can still happen.

*Remember: 0 for the same answer, higher for ideas.*

<details>
<summary>More detail</summary>

- *What happens at 0?* The model picks the most likely words.
- *Does 0 make the answer true?* No. It makes the answer more stable, not more correct.
- *My example:* I asked for a coffee shop name 3 times at 0, and got the same name every time. At 1, I got different names.
</details>

**4. Does an LLM remember earlier chats? How does a chatbot "remember"?**

No. Each API call is separate, and the model sees only what is in that request. A chatbot "remembers" because the app saves the messages and sends the whole list again with every new message. So the list grows, and the cost grows too. When it gets too long, I trim it or summarise it.

*Remember: the app remembers, not the model.*

<details>
<summary>More detail</summary>

- *What is in the list?* The system prompt, then every user message and every answer.
- *What happens if it gets too long?* It goes over the context window, and the API returns an error.
- *My example:* without history, I told the model a name, and on the next message it did not know it. With the history, it did.
</details>

**5. How would you design an app so you can switch LLM providers easily?**

I keep the provider out of the code, as a setting. The URL, the key and the model name are in the configuration. Many providers accept the same API format, so I change the setting and the code stays the same. For a provider with a different format, I put all LLM calls behind one function, so only one place changes.

*Remember: provider in settings, calls behind one function.*

<details>
<summary>More detail</summary>

- *Why does it matter?* Prices change, providers go down, and models are retired.
- *Is it enough to change the setting?* No. Another model can answer differently, so I run my test messages again.
- *My example:* I switch between two providers with one word in `.env`. Once, a model I used was removed, and I fixed it by changing one name there. I have not built the one-function version for a different format yet.
</details>

**6. Where do you keep API keys, and what do you do if one is committed by mistake?**

I never put keys in the code. Locally, they are in a `.env` file that git ignores. If a key is committed by mistake, I revoke it first, right away, so nobody can use it. Then I make a new key. Deleting the commit is not enough, because the key is still in the git history. After that, I check the usage for calls I did not make.

*Remember: revoke first → new key → check the usage.*

<details>
<summary>More detail</summary>

- *How do others know which keys they need?* I commit a `.env.example` file with the names, but no real keys.
- *How do you prevent it?* Tools can scan for secrets before a commit, and GitHub can block a push that has a known key.
- *Why so fast?* If the repo is public, I assume that someone has already copied the key.
</details>

## Practice questions

Answer each one out loud, then open the answer.

<details>
<summary><b>1. Walk through what happens when <code>chat.py</code> runs, from <code>load_dotenv()</code> to the printed answer.</b></summary>

`load_dotenv()` reads `.env` into environment variables. `LLM_PROVIDER` is read and upper-cased, so `groq` becomes `GROQ`, and the code reads `GROQ_MODEL`, `GROQ_BASE_URL` and `GROQ_API_KEY`. `OpenAI(base_url=..., api_key=...)` makes a client pointed at Groq. `input()` reads the question. `chat.completions.create()` sends the model name and the messages (system + user) over HTTPS. Groq runs the model and returns a reply object: the text is in `choices[0].message.content`, the counts in `usage`. `time.perf_counter()` before and after gives the time in seconds.
</details>

<details>
<summary><b>2. What are the three message roles, and who writes each one?</b></summary>

`system`: the developer writes it; rules like tone and length; the user does not see it. `user`: the user's question. `assistant`: the model's earlier answers, which we send back as part of the history so the model knows what it said. The order of the list is the order of the chat.
</details>

<details>
<summary><b>3. The same question used 97 input tokens on Groq and 33 on OpenAI. Why, and what does it teach?</b></summary>

Each provider wraps our messages in its own hidden format before the model reads them, and different models split text into tokens differently. So token counts are not the same across providers, even for the same text. Never guess cost from the text: read `response.usage`. Output has hidden tokens too: a reasoning model's thinking counts as output and is charged.
</details>

<details>
<summary><b>4. In <code>chat_loop.py</code>, what goes wrong if <code>messages = [...]</code> is moved inside the <code>while</code> loop?</b></summary>

The list is made again on every turn, so it holds only the system message and the new question. The history is lost, and the model forgets everything after each answer, as if there were no history at all. Input tokens would stay flat instead of growing.
</details>

<details>
<summary><b>5. Explain <code>messages = [messages[0]] + messages[-MAX_HISTORY:]</code>. What is the trade-off?</b></summary>

`messages[0]` is the system message, put in a new list so it is always kept. `messages[-MAX_HISTORY:]` is the last 4 messages; negative slices count from the end. `+` joins the two lists, like `[a, ...rest]`. The `if len(messages) > MAX_HISTORY + 1` check only trims when there are more than 5. The trade-off: tokens and cost stay small and the context window is never reached, but older details are forgotten. Summarising old messages keeps more.
</details>

<details>
<summary><b>6. Why does <code>chat.py</code> check <code>if details</code> before reading <code>reasoning_tokens</code>?</b></summary>

`usage.completion_tokens_details` is optional in the reply shape. Some providers or models send it, others send `None`. Reading `.reasoning_tokens` on `None` raises an `AttributeError`. `a if c else b` reads it only when it is there, and shows "not reported" otherwise. Code that talks to several providers must not assume every optional field is sent.
</details>

<details>
<summary><b>7. The API returns <code>429</code>. What does it mean, and what should the code do?</b></summary>

`429 Too Many Requests`: we went over a rate limit, counted per minute or per day, in requests or tokens (RPM, RPD, TPM, TPD). Wait for the time in the `retry-after` header, then try again, a limited number of times. Long histories fill tokens per minute fast, so trimming also helps. The `x-ratelimit-...` headers on every reply show what is left.
</details>

<details>
<summary><b>8. Interview: a support bot must give the same answer to the same question. Which settings do you choose, and why is that not enough?</b></summary>

Temperature 0 (or close to it), a clear system prompt with the rules, and a fixed model name in config, so a provider change is a decision, not an accident. It is not enough because temperature 0 is close to fixed, not guaranteed, and the model can still be wrong with confidence. The answer must come from the store's real facts, not the model's memory: that is RAG, in T05. We also test answers against saved examples after every change, from T02.
</details>
