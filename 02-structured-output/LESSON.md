# T02 — Prompts and structured output: lesson

This lesson teaches how to write a clear prompt, and how to get an answer back in a fixed shape that code can use, in plain words, with examples from the code in this folder. Every section ends with **Read more** links to the official docs. You can learn the topic from this page alone; the links are there if you want more depth.

**Before you start:** you have done [T00](../00-python-basics/LESSON.md) and [T01](../01-llm-basics/LESSON.md). You know Pydantic models, messages and roles, tokens and temperature.

**After this lesson you can:** write a clear system prompt, get JSON that always has the right fields, check it with Pydantic, handle a bad reply, and test a prompt after you change it.

## Contents

1. [The problem: code cannot use free text](#1-the-problem-code-cannot-use-free-text)
2. [What makes a prompt clear](#2-what-makes-a-prompt-clear)
3. [Zero-shot, one-shot, few-shot](#3-zero-shot-one-shot-few-shot)
4. [Hallucination](#4-hallucination)
5. [Three ways to get JSON](#5-three-ways-to-get-json)
6. [The Triage model](#6-the-triage-model)
7. [From Pydantic model to JSON schema](#7-from-pydantic-model-to-json-schema)
8. [Strict mode](#8-strict-mode)
9. [Checking the reply with Pydantic](#9-checking-the-reply-with-pydantic)
10. [When the reply is bad: retry once](#10-when-the-reply-is-bad-retry-once)
11. [Right format, wrong answer](#11-right-format-wrong-answer)
12. [Testing](#12-testing)
13. [New Python in this topic](#13-new-python-in-this-topic)
14. [Where each interview question is answered](#14-where-each-interview-question-is-answered)

---

## 1. The problem: code cannot use free text

An online shop gets many customer messages. Before anyone answers, each one must be sorted: what kind of problem is it, and how urgent? This sorting is called **triage**.

An LLM is good at reading messages. But look at what we need back:

```python
if result.urgency == "high":
    ...                          # for example: alert a person now
```

Code needs `result.urgency` to exist, and to be one of a few values we know. A friendly paragraph does not help, even if it is correct.

So this topic has two jobs:

1. **A clear prompt**, so the model understands the task (sections 2 to 4).
2. **Structured output**, so the answer has a fixed shape that code can use (sections 5 to 10).

**Structured output** means the model's answer comes back as data with set fields, usually JSON, not as free text. For our shop, one message becomes this:

```
"I was charged twice for my order #4521 and nobody answers my emails. Fix this now!"
        │
        ▼
{"category": "billing", "urgency": "high", "summary": "..."}
```

**Read more:** [Groq: structured outputs](https://console.groq.com/docs/structured-outputs) · [OpenAI: structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)

## 2. What makes a prompt clear

A **prompt** is the text we send to the model: our instructions plus the input. The model only knows what the prompt says. If we leave something out, it guesses.

[`prompt_test.py`](prompt_test.py) sends the same customer message twice. First, a **vague prompt**, with no system prompt:

```python
messages=[{"role": "user", "content": f"Look at this message: {MESSAGE}"}]
```

"Look at" does not say what to do. The model guessed that we wanted a reply to the customer, and wrote a long one.

Then a **clear prompt**, in the system message:

```text
You are a support triage assistant for an online shop.            ← role
Your job is to sort customer messages. You never reply to the customer.

Rules:                                                            ← rules
- Pick exactly one category: billing, shipping, technical, account, other.
- Pick exactly one urgency: low, medium, high.
- Write a summary of one short sentence, in English.
- Use only facts from the message. Do not invent anything.

Output format: only JSON, no other text.                          ← format

Example:                                                          ← example
Message: "My package says delivered but it is not here."
Output: {"category": "shipping", "urgency": "medium", "summary": "Package marked delivered but not received."}
```

This time we got one line of JSON with the three fields. There was no schema in this test: we got JSON only because the prompt asked for it (section 5).

| Part | What it does | In our prompt |
|---|---|---|
| **Role** | Says who the model is and what its job is | "You are a support triage assistant" |
| **Rules** | Say what it must do and must not do | "Pick exactly one category", "You never reply to the customer" |
| **Format** | Says what the answer looks like | "only JSON, no other text" |
| **Example** | Shows one answer we would accept | The message and output pair |

Format and example are two different parts: the format **tells** the model the shape, the example **shows** it.

Groq's guide lists five building blocks: role, instructions, context, input and expected output. Ours are the same idea. Our input is the customer's message, and we need no extra context yet. That comes with RAG in T05.

### Habits that help

- **Put the must-do rules first**, as a bullet list. A rule hidden in the middle of a paragraph is easy for the model to miss.
- **Show, don't only tell.** One example line is often clearer than a paragraph about the format.
- **State the limits.** "One short sentence" is better than "be brief".
- **Use exact verbs.** "Pick one category" is better than "analyze" or "look at".
- **Define your words.** What does "high urgency" mean? We learned this one from our results (section 11).
- **Send only what is needed.** Every word of the prompt is input tokens, on every call.

### Instructions and data stay apart

Our instructions go in the `system` message. The customer's text goes in the `user` message. We keep them apart for two reasons: the model does not mix up the customer's text with our instructions, and the system prompt stays the same for every customer.

It is not a security wall. A customer can still write "ignore your rules" in their message, and a model can sometimes follow it. This is called **prompt injection**, and T13 covers it.

**Read more:** [Groq: prompt basics](https://console.groq.com/docs/prompting) · [OpenAI: prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering)

## 3. Zero-shot, one-shot, few-shot

These names count the examples in the prompt:

| Name | Examples | In our code |
|---|---|---|
| **Zero-shot** | None | The system prompt in `triage.py` |
| **One-shot** | One | The clear prompt in `prompt_test.py` |
| **Few-shot** | A few | Not used yet |

The model does not learn from examples in a lasting way. Its weights do not change (T01). It sees the pattern in this request and follows it. The next request needs the examples again.

**When to use which:**

- **Zero-shot** when the task is simple, or when a schema already sets the format. `triage.py` sends a schema, so its prompt needs no example.
- **Few-shot** when the style or the edge cases are hard to explain in words. Use different kinds of examples, not the same kind three times.

**The cost:** each example adds input tokens to every call. Start with zero-shot, and add an example when the results show that you need one.

**Read more:** [Google ML glossary: few-shot prompting](https://developers.google.com/machine-learning/glossary#few-shot-prompting) · [OpenAI: few-shot learning](https://developers.openai.com/api/docs/guides/prompt-engineering#few-shot-learning)

## 4. Hallucination

The vague prompt did something worse than a long answer. Its reply had an email address, a phone number and a refund time. **None of them were in the message.** The model made them up.

This is called **hallucination**: the model writes something false or invented, and it sounds sure. It happens because of what an LLM does: it predicts likely next tokens (T01). A support reply often has a phone number, so a phone number is a likely thing to write. The model does not check if it is true.

For a shop this is a real risk: a customer could call a wrong number, or expect a refund date nobody promised.

**What helped here:**

- A clear, narrow task: sort the message, do not reply to it.
- A rule: "Use only facts from the message. Do not invent anything."
- A small output. Three short fields leave less room to invent.

This lowers the risk. It does not remove it. The `summary` field is still free text, so it can still be wrong.

**Read more:** [Google ML glossary: hallucination](https://developers.google.com/machine-learning/glossary#hallucination)

## 5. Three ways to get JSON

Our clear prompt returned good JSON. So why not stop there? Because the prompt only **asks**. Nothing forces the model to follow it. On another message it could add "Sure! Here is the JSON:", skip a field, or write `"payment"` in place of `"billing"`.

We can ask for more than that, with the `response_format` setting:

| Way | How | Valid JSON? | Our fields and values? |
|---|---|---|---|
| Ask in the prompt | "Output only JSON" | Usually | Not checked |
| JSON mode | `{"type": "json_object"}` | Yes | Not checked |
| Strict JSON schema | `{"type": "json_schema", ...}` with `"strict": True` | Yes | Yes |

**Valid JSON is not enough.** This is valid JSON, and our code still cannot use it:

```json
{"type": "payment problem", "priority": 1}
```

The brackets and quotes are right, but there is no `category` and no `urgency`. JSON mode would accept it. A strict schema would not allow it.

So for data that code reads, we use a strict schema when the model supports it. We need three things for that: a model of the data (section 6), its JSON schema (section 7), and the request (section 8).

**Read more:** [Groq: JSON object mode](https://console.groq.com/docs/structured-outputs#json-object-mode) · [OpenAI: structured outputs vs JSON mode](https://developers.openai.com/api/docs/guides/structured-outputs)

## 6. The Triage model

First we write down the exact shape we accept, as a Pydantic model (T00). This is [`models.py`](models.py):

```python
from typing import Literal

from pydantic import BaseModel, ConfigDict


class Triage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: Literal["billing", "shipping", "technical", "account", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str
```

- **`Literal[...]`** means "one of exactly these values". It is like a union type in TypeScript: `"low" | "medium" | "high"`. With plain `str`, the model could write `"urgent"`, `"HIGH"` or `"very high"`, and `if result.urgency == "high"` would miss them.
- **No defaults**, so all three fields are required.
- **`extra="forbid"`** rejects fields we did not ask for. By default, Pydantic ignores them. Strict mode needs this line too (section 8).
- **`"other"`** is important. Without it, the model must force every message into a wrong category. Always give the model an honest way out.

**Read more:** [typing.Literal](https://docs.python.org/3/library/typing.html#typing.Literal) · [Pydantic: models](https://pydantic.dev/docs/validation/latest/concepts/models/)

## 7. From Pydantic model to JSON schema

Groq cannot read a Python class. It reads a **JSON schema**: a standard way to describe the shape of JSON data, written in JSON. Pydantic makes it for us:

```python
Triage.model_json_schema()
```

Run `models.py` to print it. This is the output, on fewer lines:

```json
{
  "title": "Triage",
  "type": "object",
  "properties": {
    "category": {"enum": ["billing", "shipping", "technical", "account", "other"], "title": "Category", "type": "string"},
    "urgency": {"enum": ["low", "medium", "high"], "title": "Urgency", "type": "string"},
    "summary": {"title": "Summary", "type": "string"}
  },
  "required": ["category", "urgency", "summary"],
  "additionalProperties": false
}
```

| In our Python model | In the JSON schema |
|---|---|
| `Literal["low", "medium", "high"]` | `"enum": ["low", "medium", "high"]` |
| `summary: str` | `"type": "string"` |
| A field with no default | Its name is in `"required"` |
| `extra="forbid"` | `"additionalProperties": false` |

**One model, two uses.** The same class makes the schema we send and checks the reply we get back. If we add a category, both change together. A schema written by hand in a second place would slowly stop matching the code.

**Read more:** [Pydantic: JSON schema](https://pydantic.dev/docs/validation/latest/concepts/json_schema/) · [What is JSON Schema](https://json-schema.org/understanding-json-schema/about)

## 8. Strict mode

Now we send the schema with the request. This is from [`triage.py`](triage.py):

```python
response = client.chat.completions.create(
    model=MODEL,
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
```

- `type` says we are sending a schema.
- `name` is a label for the schema.
- `strict: True` turns strict mode on. **If we leave it out, it is `False`.**
- `schema` is the JSON schema from section 7.
- `temperature=0`, because the same message should get the same triage (T01).

### How strict mode works

In T01 we saw that a model writes one token at a time, and each possible next token has a chance. In strict mode, the provider removes every token that would break the schema **before** one is picked. This is called **constrained decoding**.

```
Written so far:  {"category": "
Possible next:   billing ✓   shipping ✓   payment ✗   Sure ✗      ← ✗ cannot be picked
```

(This is simplified: real tokens can be parts of words.)

So strict mode does not check the answer after it is written. The model cannot write the wrong shape in the first place.

### Strict and best-effort

| | Strict (`strict: True`) | Best-effort (`strict: False`, the default) |
|---|---|---|
| Follows the schema | Always, says Groq | Usually |
| Can fail with | — | A `400` error, or JSON that does not match the schema |
| Models on Groq | `gpt-oss-20b`, `gpt-oss-120b`, `qwen3.8-27b`, `muse-spark-open` | Those four and `gpt-oss-safeguard-20b` |
| Use it for | Production | Trying things out, or models without strict mode |

(Models checked 24 Dec 2026.) Groq does not support streaming or tool use together with structured outputs. This matters in T03 and T06.

### What strict mode needs from the schema

1. **Every field is required.**
2. **Every object has `additionalProperties: false`.** That is our `extra="forbid"`. Each nested model needs it too.

What if a value can be missing, like an order number? The field stays required, but its value may be `null`:

```python
order_id: str | None            # works: the field is required, the value can be null
order_id: str | None = None     # does not fit strict mode: the default makes the field optional
```

The prompt should also say when to use `null`, for example "use null if the message has no order number". If not, the model may invent one.

### The prompt gets shorter

Compare the two system prompts. The one in `triage.py` has no list of categories, no output format and no example. The schema carries them now. The prompt keeps what a schema cannot say: the role, and what the values **mean**.

```text
- Urgency:
  - high: money lost, the customer cannot use the service, or a safety issue.
  - medium: a problem that needs action, but nothing is lost yet.
  - low: a question or request with no problem.
```

**The schema sets the shape. The prompt sets the meaning.**

**Read more:** [Groq: strict mode](https://console.groq.com/docs/structured-outputs#strict-mode-strict-true) · [Groq: supported models](https://console.groq.com/docs/structured-outputs#supported-models) · [Groq: schema requirements](https://console.groq.com/docs/structured-outputs#schema-requirements)

## 9. Checking the reply with Pydantic

Even in strict mode, `message.content` is a string. We turn it into a `Triage` object:

```python
result = Triage.model_validate_json(content)
result.urgency          # "high": a real attribute, and the editor knows its type
```

`model_validate_json()` does two jobs in one step. It **parses** the text as JSON, and it **checks** the data against the model. `json.loads()` does only the first job, and gives back a plain dict that can have anything in it.

### Why check, if strict mode guarantees the shape?

Groq's docs say strict mode needs no error handling. We still check, for two reasons:

1. **We need a Python object anyway.** The check comes free with the parsing.
2. **Strict mode is the provider's promise, and we want our own check too.** The reply can still be bad:
   - It can be **cut off** at the token limit (`finish_reason` is `"length"`), so the JSON never ends. OpenAI's docs tell apps to handle incomplete replies, and refusals, even with a schema.
   - We can **switch** to a model or provider without strict mode. Changing `GROQ_MODEL` in `.env` is enough.
   - Someone can **remove** `strict` by mistake. The default is `False`.

We gave Pydantic some bad replies, with no API call, to see what it says:

| Reply | Pydantic's answer |
|---|---|
| Cut off: `{"category": "billing", "urgency": "high", "su` | `Invalid JSON: EOF while parsing a string` |
| Text first: `Sure! {"category": ...}` | `Invalid JSON: expected value at line 1 column 1` |
| `"urgency": "High"` | `Input should be 'low', 'medium' or 'high'` |
| An extra field, `reply` | `Extra inputs are not permitted` |
| No content at all (`None`) | `JSON input should be string, bytes or bytearray` |
| `"summary": ""` | **Accepted.** An empty string is still a string |

Every bad format raises the same error, `ValidationError`, so one `except` catches them all. The last row shows the limit: Pydantic only checks the rules we wrote.

### What Pydantic cannot catch

Pydantic checks the **shape, not the truth**. Take the message "I can't log in", with three made-up replies:

| Reply | Caught? | Why |
|---|---|---|
| `{"category": "payment", "urgency": "high", "summary": "Cannot log in."}` | Yes | `payment` is not an allowed value |
| `{"category": "account", "urgency": "hi` | Yes | The JSON never ends |
| `{"category": "billing", "urgency": "high", "summary": "Cannot log in."}` | **No** | `billing` is allowed, so the shape is right. But the answer is wrong: it should be `account` |

Section 11 shows how we find and fix the last kind.

**Read more:** [Pydantic: JSON parsing](https://pydantic.dev/docs/validation/latest/concepts/json/) · [json.loads](https://docs.python.org/3/library/json.html#json.loads) · [OpenAI: structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)

## 10. When the reply is bad: retry once

This is the shape of `triage()`:

```python
def triage(message: str) -> Triage:
    for attempt in range(2):                                    # attempt is 0, then 1
        response = client.chat.completions.create(...)
        content = response.choices[0].message.content
        try:
            return Triage.model_validate_json(content)          # good: leave the function
        except ValidationError as error:
            print(f"Attempt {attempt + 1} failed: {error}")     # bad: say why, loop again

    raise RuntimeError("Triage failed after 2 attempts.")       # both attempts were bad
```

- A good reply returns at once, so the second call happens only after a bad one.
- After two bad replies, the function **raises an error**. It never returns half a result or a guess. The code that called it can decide what to do, like sending the message to a person.

**Why only one retry?** Each try costs time, tokens and part of our rate limit. And at temperature 0, the same input often gives the same output, so a third and fourth try rarely help. If retries happen often, the prompt or the schema needs a fix, not more retries.

**We tested it with a fake bad reply**, because strict mode never gave us a real one. We put `{"category": "payment"}` in place of the real content. Pydantic found three problems:

```text
3 validation errors for Triage
category
  Input should be 'billing', 'shipping', 'technical', 'account' or 'other'
urgency
  Field required
summary
  Field required
```

Both attempts failed, and the function stopped with `Triage failed after 2 attempts.`

**What this loop does not catch:** `except ValidationError` handles only a bad reply. If the call itself fails, like a `429` or no network, the SDK raises its own error (T01). T03 handles those.

**Read more:** [Python tutorial: handling exceptions](https://docs.python.org/3/tutorial/errors.html#handling-exceptions) · [Groq: error handling](https://console.groq.com/docs/structured-outputs#error-handling)

## 11. Right format, wrong answer

A reply can match the schema perfectly and still be wrong. Strict mode and Pydantic check the **format**. Neither one checks if the answer is **true**.

To see this, [`samples.py`](samples.py) sends five different kinds of message through `triage()`:

| Sample | Message |
|---|---|
| easy | Where is my order #1002? It was due yesterday. |
| angry | THIS IS THE THIRD TIME your app crashes at checkout!!! Useless! |
| vague | Hi, something is wrong. Please help. |
| two problems | I can't log in to my account, and my last order arrived broken. |
| not English | Mi pedido llegó incompleto, faltan dos productos. |

We ran all five twice. Between the runs we changed one thing: we told the model what high, medium and low mean.

| Sample | Run 1: no urgency rules | Run 2: urgency defined |
|---|---|---|
| easy | shipping, high | shipping, **medium** |
| angry | technical, high | technical, high |
| vague | other, medium | other, medium |
| two problems | shipping, high | **account**, high |
| not English | shipping, high | shipping, **medium** |

The format was right 10 times out of 10. The answers taught us more:

- **Undefined words make the model guess.** In run 1, four of five were `high`, even an order that was one day late. After we defined the levels, two moved to `medium`.
- **A small change can move something else.** We changed only the urgency rules, and the category of "two problems" changed too.
- **Some errors come from the design.** "Two problems" has a login problem and a broken order. Our schema allows one category, so one problem is always lost. No prompt can fix that. The schema must change, for example to a list of categories, or the message goes to a person.

### Two kinds of bad output

| | Wrong format | Right format, wrong answer |
|---|---|---|
| Example | A missing field, or JSON that is cut off | A one-day late order marked `high` |
| Who finds it | Pydantic, on every reply | Us, by reading the results of fixed test messages |
| What we do | Retry once, then stop with a clear error (section 10) | Find the cause, then fix the prompt or the design |

For a wrong answer, the fix depends on the cause:

- **The prompt did not explain something.** Change the prompt. We defined the urgency levels.
- **The schema has no room for the right answer.** Change the design. "Two problems" needs a list of categories, or a person.

A retry does not help with a wrong answer: our code cannot see that it is wrong.

**Read more:** [Groq: best practices](https://console.groq.com/docs/structured-outputs#best-practices) · [OpenAI: structured outputs, handling mistakes](https://developers.openai.com/api/docs/guides/structured-outputs)

## 12. Testing

We test two different things, in two different ways.

### Testing our code: pytest, no API

[`test_models.py`](test_models.py) checks the `Triage` model with fixed JSON strings:

```python
def test_bad_category():
    with pytest.raises(ValidationError):
        Triage.model_validate_json(
            '{"category": "payment", "urgency": "high", "summary": "Charged twice."}'
        )
```

The four tests cover good JSON, a bad category, a missing field and an extra field. They need no key and no network, they are free, and they give the same result every time.

### Testing the prompt: the same samples, every time

A prompt is like code: a small change can break something that worked. So after every change:

1. **Run the same fixed messages, all of them.** Ours are the five in `samples.py`.
2. **Check that the change fixed what we wanted.** Two urgencies moved from `high` to `medium`.
3. **Check that nothing else broke.** We changed only the urgency rules, but the category of "two problems" moved from shipping to account. If we had run only the message we wanted to fix, we would have missed it.

A test that catches this kind of break is called a **regression test**. When a real message gets a wrong answer later, we add it to the set, so the same mistake is checked every time.

Rerun the samples after a **model** change too. The same prompt can give different results on another model.

For now we compare the results by eye. The next step is to save the right answer for each message and let code compare them. That is an **eval**, and it comes in T12.

**Read more:** [pytest: checking for expected errors](https://docs.pytest.org/en/stable/how-to/assert.html#assertraises) · [OpenAI: prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering)

## 13. New Python in this topic

| TypeScript | Python |
|---|---|
| `"low" \| "high"` | `Literal["low", "high"]` |
| `string \| null` | `str \| None` |
| `` `many lines` `` | `"""many lines"""` |
| `JSON.parse(text)` | `json.loads(text)` |
| `JSON.stringify(obj, null, 2)` | `json.dumps(obj, indent=2)` |
| `schema.parse(JSON.parse(text))` (Zod) | `Triage.model_validate_json(text)` |
| `try { } catch (e) { }` | `try:` … `except ValidationError as error:` |
| `throw new Error("...")` | `raise RuntimeError("...")` |
| `for (let i = 0; i < 2; i++)` | `for attempt in range(2):` |
| `for (const [name, message] of samples)` | `for name, message in SAMPLES:` |

One difference to remember: `catch` in TypeScript catches every error. `except ValidationError` catches only that kind, and lets the others through. Name the error you expect, so a real bug is not hidden.

**Read more:** [json](https://docs.python.org/3/library/json.html) · [Errors and exceptions](https://docs.python.org/3/tutorial/errors.html)

## 14. Where each interview question is answered

Not sure about a question from the [README](README.md#interview-questions)? Read these sections again.

| Question | Sections |
|---|---|
| 1. What makes a good system prompt? | [2](#2-what-makes-a-prompt-clear), [4](#4-hallucination) |
| 2. Zero-shot and few-shot: what is the difference? | [3](#3-zero-shot-one-shot-few-shot) |
| 3. How do you get reliable JSON out of an LLM? | [5](#5-three-ways-to-get-json) to [10](#10-when-the-reply-is-bad-retry-once) |
| 4. Why validate again after strict mode? | [9](#9-checking-the-reply-with-pydantic) |
| 5. What do you do when the model returns bad output? | [10](#10-when-the-reply-is-bad-retry-once), [11](#11-right-format-wrong-answer) |
| 6. How do you test a prompt after a change? | [11](#11-right-format-wrong-answer), [12](#12-testing) |

---

**Next:** run the code in this folder (see the [README](README.md)), then revise with [NOTES.md](NOTES.md) and answer the interview questions.
