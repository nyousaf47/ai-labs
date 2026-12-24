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

**1. What makes a good system prompt?**
A good system prompt has four parts: role, rules, format and example. The role tells the model what its job is. For example: "You are a triage assistant. You never reply to the customer." The rules are a short bullet list, with the must-dos at the top. In my test, I defined what high, medium and low urgency mean. The format says what to return. I asked for only JSON. The example shows one line of the JSON I expect. Instructions go in the system prompt, and the customer's message goes in the user message. So the model never mixes up the customer's text with my instructions. I tested this. With a vague prompt, the model wrote a long reply and invented an email and a phone number. With a clear system prompt, it returned one line of JSON with the right category, and it invented nothing.

**2. What is the difference between zero-shot and few-shot prompting?**
Zero-shot means the prompt has no example. One-shot means one example. Few-shot means a few examples. Examples show the model what I want, instead of only telling it. In my test, my vague prompt had no instructions and no example. The model wrote a long reply and invented an email, a phone number and a refund time. Then I wrote a clear system prompt with a role, rules, a format and one example. So it was one-shot. The result was one clean line of JSON. Later, in my triage code, I used strict mode with a JSON schema. There I removed the example, so it was zero-shot. It still worked, because the schema already sets the format. So I use zero-shot when the task is simple or a schema sets the format. I use few-shot when the style or the edge cases are hard to explain in words. But examples add tokens, so every call costs a bit more.

**3. How do you get reliable JSON out of an LLM?**
I use three layers, and then a retry. First, a clear prompt. It tells the model what to put in the answer: the category, the urgency and a short summary. Second, strict mode. I write a Pydantic model, for example `Triage`, with fixed choices and required fields. I turn it into a JSON schema and send it to Groq with strict set to true. Strict mode forces the model to return exactly that shape. I also use temperature 0. Third, I check the reply with Pydantic. The same model validates it and gives me a Python object. So the schema and the check always match. If the check fails, I retry once. If it fails again, I stop with a clear error. I don't retry forever. I tested this. All 5 of my sample messages returned valid JSON. I also sent a fake bad reply with a wrong category and missing fields. Pydantic caught all three errors, and the code stopped with a clear message.

**4. Strict mode guarantees the schema. Why validate again in your code?**
Strict mode is a promise from the provider. But I don't trust one layer alone, so my code checks the reply again with Pydantic. A reply can still be bad. For example, it can be cut off before the JSON ends. The provider can have a bug. Or later I switch to a model or provider that has no strict mode. Without a check, bad data goes into my app. So I use `model_validate_json`. If the reply is wrong, it raises a validation error. My code catches it, retries once, and then stops with a clear error. The second reason: I need a Python object anyway. The reply is only text. Pydantic parses it and checks it in one step, and gives me a `Triage` object. Then my code reads `result.urgency` safely. I tested the check. I sent a fake reply with a wrong category and two missing fields. Pydantic caught all three errors.

**5. What do you do when the model returns bad output?**
First, I check what kind of bad output it is. If the format is wrong, Pydantic catches it. My code catches the validation error and logs which attempt failed and why. Then it retries once. If it fails again, it stops with a clear error. I retry only once, because each call costs time and tokens. At temperature 0, the same input often gives the same output, so more retries don't help much. In a real app, I would then send the message to a human. I tested this. I put a fake bad reply in my code. Both attempts failed, and the code stopped with "Triage failed after 2 attempts". The second kind is harder: the format is right, but the answer is wrong. Pydantic can't catch that. In my test, a message had two problems, but my schema allows one category. So one problem was lost. I find this kind with a fixed set of test messages, and I fix it in the prompt or the design.

**6. How would you test that a prompt still works after you change it?**
I treat a prompt like code. A small change can break something else. So I keep a fixed set of test messages, and I rerun all of them after every prompt change. I check two things. Did my change fix what I wanted? And did it break anything that worked before? I did this in my practice project. I had 5 test messages. My first prompt marked 4 of 5 as high urgency. So I added a meaning for high, medium and low to the prompt. Then I reran all 5. The fix worked: two messages moved to medium. But something else changed. One message had two problems, and its category flipped from shipping to account. I only changed the urgency rules, and the category changed too. I saw it only because I reran all 5. Right now I compare the results by hand. The next step is to make it automatic: save the expected answer for each message, and let a test fail when a result is different.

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
