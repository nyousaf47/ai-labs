# 00 — Python for full stack developers

**Goal:** set up a Python project and write Python the way a TypeScript developer writes code: typed, tested, and async where it helps.

**Read in this order:** the [plan](../topics/T00_PYTHON_BASICS.md), [LESSON.md](LESSON.md) to learn, the code in this folder to practise, then [NOTES.md](NOTES.md) to revise.

## What you learn

1. **Project setup with uv:** `pyproject.toml`, `.venv`, `uv.lock`, and dev tools.
2. **Core syntax, compared with TypeScript:** lists, dicts, tuples, `if`, loops, comprehensions, functions.
3. **Data checks with Pydantic:** a model that rejects bad data when the code runs.
4. **Async HTTP calls:** `httpx` with `async`/`await` and `asyncio.run()`.
5. **Tests and code style:** pytest for tests, Ruff for linting and formatting.

## Files

| File | What it is |
|---|---|
| [`LESSON.md`](LESSON.md) | The lesson: every idea in this topic, explained with examples and links to the official docs |
| [`NOTES.md`](NOTES.md) | Revision: the key code, common traps, and model answers to the interview questions |
| [`practice.py`](practice.py) | Core syntax: lists, dicts, tuples, loops, comprehensions, functions |
| [`models.py`](models.py) | Pydantic models: a `Product` with a rule (price greater than 0), plus practice models |
| [`fetch.py`](fetch.py) | Gets products from a test API (DummyJSON) and prints the 3 cheapest |
| [`test_models.py`](test_models.py) | 4 tests: good data, bad price, missing field, price sent as text |

## How to run

From the repo root:

```bash
uv sync                                        # install packages from uv.lock
uv run python 00-python-basics/fetch.py        # print the 3 cheapest products
uv run python 00-python-basics/practice.py     # run the syntax practice
uv run pytest 00-python-basics                 # run the tests
uv run ruff check                              # lint
```

## Results

`fetch.py` prints the 3 cheapest of the 30 products DummyJSON returns:

```text
Green Chili Pepper: $0.99
Green Bell Pepper: $1.29
Cucumber: $1.49
```

`pytest` passes all 4 tests.

## What surprised us coming from TypeScript

- Indentation is the block. Python has no curly brackets.
- We start the event loop ourselves with `asyncio.run()`. In Node, it is already running.
- Type hints are not checked when the code runs. Pydantic does that job.

## Interview questions

Answer each one out loud, then compare with the model answers in [NOTES.md](NOTES.md#model-answers).

1. Why use a virtual environment?
2. What does Pydantic give you that type hints alone do not?
3. When is `async` useful in Python, and when does it not help?
4. How do you structure a small Python service so it is easy to test?
5. How is Python dependency management different from npm?

**Terms to explain:** virtual environment, type hints, Pydantic, async/await, event loop, pytest, linter. Meanings are in the [glossary](../docs/GLOSSARY.md).

