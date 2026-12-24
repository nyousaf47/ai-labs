# T02 — Prompts and structured output

**Status:** LOCKED. Links checked 24 Dec 2026.

**Goal:** write clear prompts, and get answers back as checked JSON that code can use. Explain prompt design and structured output in an interview.

## 1. Learn (45 min)

Read only the parts named.

- Groq prompting basics: "Prompt Building Blocks", "Role Channels", "Core Principles", "Common Mistakes to Avoid": https://console.groq.com/docs/prompting
- Groq structured outputs: "Introduction", "Strict Mode", "Supported models", "Choosing Between Strict and Best-effort Mode": https://console.groq.com/docs/structured-outputs
- Pydantic to JSON schema (`model_json_schema()`): https://pydantic.dev/docs/validation/latest/concepts/json_schema/
- Pydantic JSON parsing (`model_validate_json()`): https://pydantic.dev/docs/validation/latest/concepts/json/

## 2. Build (2–3 h)

Lab folder: `02-structured-output/` (stand-alone: built before the product repo). Groq only (`openai/gpt-oss-20b` supports strict mode).

The job: read a customer support message and return a **triage**: category, urgency, a one-line summary.

1. `prompt_test.py`: the same message with a vague prompt and a clear system prompt (role, rules, output format, one example). Compare the answers.
2. `models.py`: a Pydantic `Triage` model with fixed choices for category and urgency.
3. `triage.py`: send the model's JSON schema with `response_format` (`json_schema`, `strict: true`), temperature 0. Parse the reply with `Triage.model_validate_json()`.
4. Handle a bad reply: catch `ValidationError`, retry once, then fail with a clear message.
5. `samples.py`: 5 test messages (easy, angry, vague, two problems, not English). Run them all and check every result.
6. `test_models.py`: pytest tests for the model with fixed JSON (no API call).

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`02-structured-output/README.md`, `LESSON.md` and `NOTES.md` (see `AGENTS.md`, "Publishing a topic"):
- what makes a prompt clear: role, rules, format, example
- free text vs JSON mode vs strict JSON schema, and why code needs strict
- why we still validate with Pydantic after strict mode
- the 5 sample results: what worked, what did not

## 4. Interview prep (45 min)

**Terms:** prompt, system prompt, zero-shot, one-shot, few-shot, hallucination, structured output, JSON schema, JSON mode, strict mode, constrained decoding, validation, retry, regression test.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What makes a good system prompt?
2. What is the difference between zero-shot and few-shot prompting?
3. How do you get reliable JSON out of an LLM?
4. Strict mode guarantees the schema. Why validate again in your code?
5. What do you do when the model returns bad output?
6. How would you test that a prompt still works after you change it?

## Done when

- [ ] `02-structured-output/` pushed; no key in any commit
- [ ] All 5 samples return a valid `Triage`, and you can explain every line
- [ ] `README.md`, `LESSON.md` and `NOTES.md` written in `02-structured-output/`
- [ ] 6 questions answered out loud and checked against the model answers
- [ ] Glossary and question bank rows for T02 added
