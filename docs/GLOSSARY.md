# Glossary

Terms learned in the topics, in plain English. One line each, tied to what was built.
Added when a topic is done. Grouped by topic, newest last.

| Term | Meaning (plain English) | Topic | Where we used it |
|---|---|---|---|
| uv | Python tool that creates the project, installs packages, makes the virtual environment and runs code. Like npm and nvm in one | T00 | `uv init`, `uv add`, `uv run` |
| pyproject.toml | The project file: name, Python version, packages, tool settings. Like `package.json` | T00 | Repo root |
| Virtual environment | A private folder of packages for one project (`.venv`). Like `node_modules`. Without it, Python installs packages for the whole computer | T00 | `.venv/`, made by uv |
| Lock file | Records the exact version of every package, so every install is the same. Like `package-lock.json` | T00 | `uv.lock` |
| Dev dependencies | Packages only for building, not for running the app. Like `devDependencies` | T00 | pytest and ruff (`uv add --dev`) |
| Type hints | Labels for types, like `price: float`. Python does not check them when the code runs; the editor can warn | T00 | Every function in `fetch.py` |
| Runtime | The time when the code is running, not when it is written | T00 | Pydantic checks data at runtime |
| Pydantic | Library that checks data when an object is created. Like Zod | T00 | `Product` model in `models.py` |
| ValidationError | The error Pydantic raises when data breaks a rule. Shows the field, the reason and the bad value | T00 | `price=-1`, missing `in_stock` |
| Lax mode | Pydantic's default: it converts safe values, like the text `"10"` to `10.0` | T00 | `test_price_text_is_converted` |
| Strict mode (Pydantic) | Pydantic setting that turns off conversion: `"10"` for a float is an error. `Field(strict=True)` or `ConfigDict(strict=True)` | T00 | Lesson section 7 |
| async / await | Lets the program wait for slow outside work, like an API call, without blocking other work | T00 | `fetch_products()` with httpx |
| Event loop | The part that runs async code. In Python you start it yourself with `asyncio.run()`; Node starts it for you | T00 | `asyncio.run(main())` |
| Blocking call | A call that stops everything until it finishes, like `time.sleep()`. Inside async code, it stops the event loop | T00 | Interview question 3 |
| Entry point | The file and function where the program starts: `main()` plus `if __name__ == "__main__":` | T00 | Bottom of `fetch.py` |
| pytest | Python test runner. Finds `test_` files and functions and runs them. Like Jest | T00 | `test_models.py` |
| assert | Built-in check in a test. Fails the test if the condition is false. Like `expect(...).toBe(...)` | T00 | `test_valid_product` |
| Linter | Tool that finds code problems and style issues. Ruff does linting and formatting. Like ESLint + Prettier | T00 | `uv run ruff check` |
| Docstring | A `"""text"""` note on the first line of a file, function or class. Like JSDoc | T00 | Every file and function |
| Comprehension | A one-line loop that builds a list. Like `map()` and `filter()` | T00 | `cheap = [p for p in prices if p < 10]` |
| Tuple | A list that cannot change after it is made: `(10, 20)`. Like a readonly TS tuple | T00 | `point` in `practice.py` |
