# T00 — Python for full stack developers

**Goal:** set up the repo and write clean Python the way you write TypeScript: typed, tested, async where needed.

## 1. Learn (1–1.5 h)

Skim, don't study. You already know these ideas from JavaScript.

- Python tutorial, sections 3–9: https://docs.python.org/3/tutorial/
- Lists, dicts, comprehensions: https://docs.python.org/3/tutorial/datastructures.html
- Type hints: https://docs.python.org/3/library/typing.html
- async / await: https://docs.python.org/3/library/asyncio.html
- Projects with uv: https://docs.astral.sh/uv/guides/projects/

| JavaScript / TypeScript | Python |
|---|---|
| `npm` + `package.json` | `uv` + `pyproject.toml` |
| `node_modules` | `.venv` |
| `interface` / `type` | Pydantic model or `dataclass` |
| `fetch` / `axios` | `httpx` |
| `Promise`, `async/await` | `asyncio`, `async/await` |
| Jest / Vitest | pytest |
| ESLint + Prettier | Ruff |

## 2. Build (2–3 h)

Lab folder: `00-python-basics/` (stand-alone: built before the product repo).

1. Repo setup: `uv init`, root `README.md`, `.gitignore` (with `.env`, `.venv`).
2. Add tools: `uv add httpx pydantic`, `uv add --dev pytest ruff`.
3. `models.py`: a Pydantic `Product` model (name, price, in_stock). Bad data must raise an error.
4. `fetch.py`: async function that gets JSON from a public test API with `httpx`, turns it into `Product` objects, and prints the 3 cheapest.
5. `test_models.py`: 3 pytest tests (valid data, bad price, missing field).
6. Run `uv run ruff check` and `uv run pytest`. Both clean.

Docs for step 3–6: https://docs.pydantic.dev/latest/ · https://www.python-httpx.org/ · https://docs.pytest.org/en/stable/getting-started.html · https://docs.astral.sh/ruff/

## 3. Explain (30 min)

`00-python-basics/README.md`:
- how to run it (`uv sync`, `uv run …`)
- why Pydantic: it checks data at runtime, like Zod
- one thing that surprised you coming from TypeScript

## 4. Interview prep (30 min)

**Terms:** virtual environment, type hints, Pydantic, async/await, event loop, pytest, linter.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Why use a virtual environment?
2. What does Pydantic give you that type hints alone do not?
3. When is `async` useful in Python, and when does it not help?
4. How do you structure a small Python service so it is easy to test?
5. How is Python dependency management different from npm?

## Done when

- [ ] Repo is public with root README and `00-python-basics/`
- [ ] `ruff` and `pytest` pass
- [ ] You can explain every line
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T00 written (`notes/T00_PYTHON_BASICS.md`)
