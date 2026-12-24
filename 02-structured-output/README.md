# 02 — Prompts and structured output

**Goal:** write clear prompts, get answers back as checked JSON that code can use, and explain both in an interview.

**Read in this order:** the [plan](../topics/T02_PROMPTS_STRUCTURED_OUTPUT.md), [LESSON.md](LESSON.md) to learn, the code in this folder to practise, then [NOTES.md](NOTES.md) to revise.

The job in this topic: read a customer message and return a **triage**, with a category, an urgency and a one-line summary.

## What you learn

1. **Clear prompts:** role, rules, format and example, and what a vague prompt gives you.
2. **Zero-shot, one-shot, few-shot:** when an example helps, and what it costs.
3. **Three ways to get JSON:** asking in the prompt, JSON mode, and a strict JSON schema.
4. **One Pydantic model, two uses:** it makes the schema we send and checks the reply we get.
5. **Bad replies:** catch the error, retry once, then stop with a clear message.
6. **Testing a prompt:** the same samples after every change, because a right format can still be a wrong answer.

## Files

| File | What it is |
|---|---|
| [`LESSON.md`](LESSON.md) | The lesson: every idea in this topic, explained with examples and links to the official docs |
| [`NOTES.md`](NOTES.md) | Revision: the key code, common traps, and model answers to the interview questions |
| [`prompt_test.py`](prompt_test.py) | The same message with a vague prompt and a clear prompt |
| [`models.py`](models.py) | The `Triage` model. Run it to print its JSON schema |
| [`triage.py`](triage.py) | `triage()`: strict schema, Pydantic check, one retry |
| [`samples.py`](samples.py) | Sends 5 different messages through `triage()` |
| [`test_models.py`](test_models.py) | 4 tests: good JSON, bad category, missing field, extra field |

## How to run

From the repo root, with your Groq key in `.env` (see [T01](../01-llm-basics/README.md#how-to-run)):

```bash
uv sync                                             # install packages from uv.lock
uv run python 02-structured-output/prompt_test.py   # vague prompt vs clear prompt
uv run python 02-structured-output/models.py        # print the JSON schema (no key needed)
uv run python 02-structured-output/triage.py        # triage one message
uv run python 02-structured-output/samples.py       # triage 5 messages
uv run pytest 02-structured-output                  # run the tests (no key needed)
```

`GROQ_MODEL` must be a model with strict mode, like the default `openai/gpt-oss-20b`.

## Results

**Vague prompt vs clear prompt:** the same message about a double charge.

| Prompt | What came back | Can code use it? |
|---|---|---|
| Vague: "Look at this message" | A long reply to the customer, with an invented email address, phone number and refund time | No |
| Clear: role, rules, format, example | One line of JSON with category, urgency and summary. Nothing invented | Yes, but nothing forces it |

**Five samples, run twice:** in run 2, the prompt also says what high, medium and low mean.

| Sample | Run 1 | Run 2 |
|---|---|---|
| Easy: late order | shipping, high | shipping, **medium** |
| Angry: app crashes at checkout | technical, high | technical, high |
| Vague: "something is wrong" | other, medium | other, medium |
| Two problems: login and broken order | shipping, high | **account**, high |
| Not English: Spanish, missing items | shipping, high | shipping, **medium** |

All 10 replies matched the schema. The urgency rules fixed the levels that were too high. The message with two problems lost one of them in both runs, because the schema allows only one category.

**A fake bad reply:** for `{"category": "payment"}`, Pydantic found 3 errors. Both attempts failed, and the code stopped with `Triage failed after 2 attempts.`

`pytest` passes all 4 tests.

## What surprised us

- A right format does not mean a right answer. Strict mode never failed, and the urgency was still wrong.
- We changed only the urgency rules, and one message changed its category too.
- With a schema, the prompt gets shorter: the schema sets the shape, and the prompt only explains the meaning.

## Interview questions

Answer each one out loud, then compare with the model answers in [NOTES.md](NOTES.md#model-answers).

1. What makes a good system prompt?
2. What is the difference between zero-shot and few-shot prompting?
3. How do you get reliable JSON out of an LLM?
4. Strict mode guarantees the schema. Why validate again in your code?
5. What do you do when the model returns bad output?
6. How would you test that a prompt still works after you change it?

**Terms to explain:** prompt, zero-shot, one-shot, few-shot, hallucination, structured output, JSON schema, JSON mode, strict mode, constrained decoding, validation, retry, regression test. Meanings are in the [glossary](../docs/GLOSSARY.md).
