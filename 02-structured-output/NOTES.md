# T02 — Prompts and structured output: notes

Revision notes for this topic. To learn it, read [LESSON.md](LESSON.md) first. The topic overview is in [README.md](README.md).

## Big ideas

- **Code needs a fixed shape.** `result.urgency` must exist and be a value we know. Free text cannot promise that.
- **A clear prompt has four parts:** role, rules, format, example. What we leave out, the model guesses.
- **The prompt asks, strict mode forces, Pydantic checks.** Three layers, each with its own job.
- **One Pydantic model, two uses.** It makes the JSON schema we send and checks the reply, so the two always match.
- **The schema sets the shape, the prompt sets the meaning.** The schema allows `high`; only the prompt can say what `high` means.
- **A right format can be a wrong answer.** No schema catches that. A fixed set of samples does.
- **Retry once, then fail clearly.** Never return half a result.

## How a call flows

```
Triage model ──model_json_schema()──► schema
                                         │
system prompt + message + schema ───────►│ Groq, strict mode (constrained decoding)
                                         │
reply text ◄─────────────────────────────┘
    │
Triage.model_validate_json(text)
    ├── valid   → Triage object → result.urgency
    └── invalid → ValidationError → retry once → then RuntimeError
```

## Three ways to get JSON

| Way | How | Valid JSON? | Right fields? |
|---|---|---|---|
| Ask in the prompt | "Output only JSON" | Usually | Not checked |
| JSON mode | `"type": "json_object"` | Yes | Not checked |
| Strict JSON schema | `"type": "json_schema"`, `strict: True` | Yes | Yes, forced while the model writes |

With `strict: False`, the default, a schema is only best-effort: the reply can miss the schema, or the call can fail with a `400`.

## Key code

```python
class Triage(BaseModel):
    model_config = ConfigDict(extra="forbid")          # no extra fields; strict mode needs it
    category: Literal["billing", "shipping", "technical", "account", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str                                       # no default = required

response_format={
    "type": "json_schema",
    "json_schema": {"name": "triage", "strict": True, "schema": Triage.model_json_schema()},
}

for attempt in range(2):
    ...                                                # call the model, read content
    try:
        return Triage.model_validate_json(content)     # parse + check in one step
    except ValidationError as error:
        print(f"Attempt {attempt + 1} failed: {error}")
raise RuntimeError("Triage failed after 2 attempts.")

order_id: str | None                                   # can be null, still required: fits strict mode

with pytest.raises(ValidationError):                   # test expects an error
    Triage.model_validate_json('{"category": "billing", "urgency": "high"}')
```

## Results to remember

| What | Result |
|---|---|
| Vague prompt | Long reply with an invented email, phone number and refund time |
| Clear prompt (one-shot) | One line of JSON, nothing invented |
| 5 samples, 2 runs | 10 of 10 matched the schema |
| Run 1, urgency not defined | 4 of 5 were `high` |
| Run 2, urgency defined | 2 of those 4 moved to `medium` |
| Two problems in one message | shipping in run 1, account in run 2: one problem always lost |
| Fake reply `{"category": "payment"}` | 3 errors, 2 failed attempts, `RuntimeError` |

## Common traps

- `strict` is `False` when we leave it out. Set it to `True`.
- A field with a default, like `str | None = None`, is not in `required`, so it does not fit strict mode. Use `str | None` with no default.
- Every nested model needs `extra="forbid"` too.
- `str` for a fixed choice lets in `"High"` and `"urgent"`. Use `Literal`.
- No `"other"` in the choices forces a wrong category.
- JSON mode gives valid JSON, not our fields.
- A reply cut off at the token limit is broken JSON, even with a schema. Check `finish_reason`.
- `summary: str` accepts an empty string. Pydantic only checks the rules we wrote.
- `except ValidationError` does not catch a `429` or a network error. Those are SDK errors.
- After a prompt change, rerun all the samples, not only the one we fixed.
- On Groq, structured outputs do not work together with streaming or tool use.

## Terms

Prompt, system prompt, zero-shot, one-shot, few-shot, hallucination, structured output, JSON schema, JSON mode, strict mode, best-effort mode, constrained decoding, validation, retry, regression test. Meanings: [glossary](../docs/GLOSSARY.md).

## Model answers

Try each question first: say or write the answer without looking, then compare. The questions alone are in the [README](README.md#interview-questions).

Each answer is general: it answers the question, and nothing more. Under "More detail" are the follow-up questions, and **My example**: use it when someone asks "Have you done this?"

**1. What makes a good system prompt?**

A good system prompt has four parts: the role, the rules, the format and an example. The role says what the model's job is. The rules are short, with the most important ones first. The format says what to return, and the example shows it. The instructions go in the system prompt, and the customer's text goes in the user message.

*Remember: role, rules, format, example.*

<details>
<summary>More detail</summary>

- *Why keep the customer's text separate?* It helps the model see what is an instruction and what is only data.
- *How do you write clear rules?* I define the words. Don't only say "urgent": say what high, medium and low mean.
- *My example:* with a vague prompt, the model wrote a long reply and invented an email and a phone number. With a clear one, it returned one line of JSON and invented nothing.
</details>

**2. What is the difference between zero-shot and few-shot prompting?**

Zero-shot means there is no example in the prompt. One-shot means one example, and few-shot means a few. I start with zero-shot when the task is simple. I use few-shot when the style or the special cases are hard to explain in words, because examples show the model what I want. But every example adds tokens, so each call costs more.

*Remember: no example or a few. Examples show, but cost tokens.*

<details>
<summary>More detail</summary>

- *When is zero-shot enough?* For a simple task, or when a JSON schema already sets the format.
- *What makes good examples?* Different cases, also the difficult ones. They must follow my own rules.
- *My example:* I used one example to get clean JSON. Later I added a strict JSON schema and removed the example, and it still worked.
</details>

**3. How do you get reliable JSON out of an LLM?**

I use three layers. First, a clear prompt says what to put in each field. Second, strict mode with a JSON schema makes the model return exactly that shape. Third, my code checks the reply, for example with Pydantic. If the check fails, I retry once. If it fails again, I stop with a clear error.

*Remember: prompt → strict schema → check → retry once.*

<details>
<summary>More detail</summary>

- *Why one Pydantic model for both?* It makes the schema and also checks the reply, so the two always match.
- *Does valid JSON mean a right answer?* No. It checks the shape, not the truth.
- *My example:* I built this to sort support messages. All 5 test messages returned valid JSON. I also sent a fake bad reply, and Pydantic caught all three errors in it.
</details>

**4. Strict mode guarantees the schema. Why validate again in your code?**

Because I don't trust only one layer. A reply can still be cut off before the end, the provider can have a bug, or later I may use a model with no strict mode. Without a check, bad data goes into my app. Also, the reply is only text. Validation turns it into an object that my code can use safely.

*Remember: cut off, bug, other model. And text → object.*

<details>
<summary>More detail</summary>

- *What happens when the check fails?* My code catches the error, retries once, and then stops with a clear error.
- *What can validation not catch?* A wrong answer in the right format, like the wrong category.
- *My example:* I sent a fake reply with a wrong category and two missing fields. Pydantic caught all three errors.
</details>

**5. What do you do when the model returns bad output?**

There are two kinds. If the format is wrong, my code catches it, retries once, and then stops with a clear error or sends it to a person. If the format is right but the answer is wrong, code can't see it. I find those with a fixed set of test messages, and then I fix the prompt or the design.

*Remember: wrong format → retry. Wrong answer → test set, then fix the prompt.*

<details>
<summary>More detail</summary>

- *Why retry only once?* Each call costs time and tokens. At temperature 0, the next reply is often the same.
- *What do you log?* Which attempt failed, and why.
- *My example:* one message had two problems, but my schema allowed only one category. So the format was right, and one problem was lost. I found it with my test messages.
</details>

**6. How would you test that a prompt still works after you change it?**

I treat a prompt like code. I keep a fixed set of test messages with the answers I expect, and I run all of them after every change. I check two things: did the change fix what I wanted, and did it break something that worked before? A small change in one rule can change other answers too.

*Remember: same messages, every change: fixed? broken?*

<details>
<summary>More detail</summary>

- *Why run all of them?* The new problem is often in a message I was not thinking about.
- *How do you make it automatic?* Save the expected answer for each message, and let a test fail when the result is different.
- *My example:* I changed only the urgency rules. The urgency got better, but the category of one message changed too. I saw it only because I ran all 5 again. I compared them by hand. The automatic version is my next step.
</details>

## Practice questions

Answer each one out loud, then open the answer.

<details>
<summary><b>1. Walk through what happens when <code>triage()</code> gets a message, up to <code>result.urgency</code>.</b></summary>

The function sends the system prompt, the customer's message and the JSON schema from `Triage.model_json_schema()` to Groq, with `strict: True` and temperature 0. The model writes JSON that fits the schema. The text is in `choices[0].message.content`. `Triage.model_validate_json()` parses it and checks it. If it is valid, the function returns a `Triage` object, and we read `result.urgency`. If not, it catches the `ValidationError`, prints why, and tries once more. After two bad replies it raises `RuntimeError`.
</details>

<details>
<summary><b>2. JSON mode and strict mode both return valid JSON. What is the difference?</b></summary>

JSON mode only promises that the text is valid JSON. The fields can have any name and any value, so `{"type": "payment problem"}` is allowed. Strict mode follows our schema: the three fields, only the allowed values, nothing extra. Code that reads `result.category` needs strict mode.
</details>

<details>
<summary><b>3. How does strict mode force the shape?</b></summary>

With constrained decoding. The model writes one token at a time. At each step, the provider removes the tokens that would break the schema, and one of the others is picked. So it is not a check after the answer is written: the wrong shape cannot be written at all.
</details>

<details>
<summary><b>4. What does <code>Literal</code> become in the JSON schema? Why not use <code>str</code>?</b></summary>

It becomes an `enum`, a list of allowed values. With `str`, the model could write "High", "urgent" or "very high". All are valid strings, but `if result.urgency == "high"` misses them. `Literal` gives the model a closed list and makes Pydantic reject everything else.
</details>

<details>
<summary><b>5. We want an optional <code>order_id</code> in the triage. How do we add it in strict mode?</b></summary>

`order_id: str | None`, with no default. Strict mode needs every field to be required, so the field is always there, and its value is `null` when the message has no order number. With `= None`, Pydantic leaves the field out of `required`, and the schema breaks the strict mode rules. The prompt should also say when to use null, so the model does not invent a number.
</details>

<details>
<summary><b>6. The prompt in <code>triage.py</code> has no categories list, no format and no example. Why does it still work?</b></summary>

The schema carries them. The `enum` lists the categories, and strict mode forces the format, so repeating them only costs tokens. The prompt keeps what a schema cannot say: the role, what each urgency level means, and "do not invent anything".
</details>

<details>
<summary><b>7. A message has two problems, and the triage returns one. Can a better prompt fix it?</b></summary>

No. The schema has room for one category, so one problem is always lost. A prompt can only change which one. The design must change: a list of categories, `list[Literal[...]]`, or a rule that sends such messages to a person. This is not a format error, so Pydantic cannot see it. We found it only by reading the sample results.
</details>

<details>
<summary><b>8. Interview: your triage returned valid JSON for months. Today, support says urgent messages are marked low. What do you do?</b></summary>

The format is fine, so strict mode and Pydantic will not show the problem. First I collect the real messages that were marked wrong. Then I check what changed: the prompt, the model name, or the kind of messages customers send. I add the wrong ones to my fixed samples, with the right answer. I fix the cause, for example a clearer meaning for "high". Then I rerun all the samples, old and new, to see that nothing else broke. While I work on it, a person checks the messages marked low.
</details>
