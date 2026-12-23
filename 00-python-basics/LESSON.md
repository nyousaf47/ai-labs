# T00 — Python for full stack developers: lesson

This lesson teaches the Python we need for the rest of the course, in plain words, compared with JavaScript and TypeScript. Every section ends with **Read more** links to the official docs. You can learn the topic from this page alone; the links are there if you want more depth.

**Before you start:** you know JavaScript or TypeScript. You do not need any Python.

**After this lesson you can:** set up a Python project, read and write everyday Python, check data with Pydantic, call an API with async code, and test it with pytest.

## Contents

1. [Projects with uv](#1-projects-with-uv)
2. [How a Python file runs](#2-how-a-python-file-runs)
3. [Core syntax](#3-core-syntax)
4. [Functions](#4-functions)
5. [Type hints](#5-type-hints)
6. [Classes](#6-classes)
7. [Pydantic: checking data](#7-pydantic-checking-data)
8. [Async code](#8-async-code)
9. [HTTP calls with httpx](#9-http-calls-with-httpx)
10. [Testing with pytest](#10-testing-with-pytest)
11. [Code style with Ruff](#11-code-style-with-ruff)

---

## 1. Projects with uv

**uv** is the tool that manages a Python project. It does the jobs of npm and nvm together: it installs the right Python version, installs packages, and runs code.

| Idea | JavaScript | Python with uv |
|---|---|---|
| Project file | `package.json` | `pyproject.toml` |
| Installed packages | `node_modules/` | `.venv/` (the virtual environment) |
| Exact versions | `package-lock.json` | `uv.lock` |
| Add a package | `npm install httpx` | `uv add httpx` |
| Add a dev tool | `npm install -D jest` | `uv add --dev pytest` |
| Install everything | `npm install` | `uv sync` |
| Run something | `npx jest` | `uv run pytest` |

**Virtual environment.** A private folder of packages for one project. Without it, Python installs packages for the whole computer, and two projects that need different versions of the same package break each other. uv creates `.venv` for us. We never commit `.venv`; we commit `pyproject.toml` and `uv.lock`, and anyone can rebuild the same environment with `uv sync`.

**Dev dependencies.** Tools we need only while building, like pytest and Ruff. They go in a separate `dev` group, like `devDependencies`.

**Why uv, not pip or conda.** These are the other tools you will see in Python projects:

| Tool | What it does | When it fits |
|---|---|---|
| `pip` + `venv` | The classic pair. `python -m venv .venv` makes the environment, `pip install` adds packages, often listed in `requirements.txt`. No lock file of its own, no Python version manager | Older projects and tutorials |
| `conda` | Package, dependency and environment management for any language, not only Python. It can install system libraries, like CUDA for GPUs | Data science and GPU setups |
| `uv` | One tool to replace pip, pip-tools, virtualenv, pyenv and more. Lock file, Python versions and environments built in | New Python projects, like this course |

uv also accepts pip commands (`uv pip install httpx`), so older guides still work with it.

**Plain or packaged project.** `uv init` makes a plain project: a folder of scripts you run directly. `uv init --package` makes an installable package with a `src/` folder. This course starts plain and adds a small shared package later.

**Read more:** [uv: working on projects](https://docs.astral.sh/uv/guides/projects/) · [uv: managing dependencies](https://docs.astral.sh/uv/concepts/projects/dependencies/) · [uv overview](https://docs.astral.sh/uv/) · [pip](https://pip.pypa.io/en/stable/) · [venv](https://docs.python.org/3/library/venv.html) · [conda](https://docs.conda.io/projects/conda/en/stable/)

## 2. How a Python file runs

Python runs a file from top to bottom. A script needs no `main` function and no class.

**Importing a file also runs it.** `import greet` runs every top-level line of `greet.py` once. A `def` line does not call the function: it only creates it. So any top-level line that does work, like a `print` or an API call, also runs when another file imports it.

**`__name__` tells a file how it was started.** Python sets this variable in every file:

- Run directly (`python greet.py`): `__name__` is `"__main__"`.
- Imported (`import greet`): `__name__` is the file's name, `"greet"`.

```python
# greet.py
print("greet.py runs, __name__ is", __name__)

def hello() -> None:
    print("hello")

if __name__ == "__main__":
    hello()
```

```python
# app.py
import greet
print("app.py runs")
```

| We run | Output |
|---|---|
| `python greet.py` | `greet.py runs, __name__ is __main__`, then `hello` |
| `python app.py` | `greet.py runs, __name__ is greet`, then `app.py runs` |

When imported, the `print` at the top still runs, but `hello()` does not, because the `if` is false.

**The entry point pattern.** Put the work in a `main()` function and call it only under the `if`. Then running the file does the work, and importing it only gives access to its functions and classes:

```python
async def main() -> None:
    ...

if __name__ == "__main__":     # true only when this file is run directly
    asyncio.run(main())        # start the async code
```

This is what [`fetch.py`](fetch.py) does. `uv run python 00-python-basics/fetch.py` calls the API. Another file can import `fetch.py` without calling the API. In Node, the same check is `require.main === module`.

**Indentation is the block.** Python has no curly brackets. A colon starts a block, and the lines indented under it (4 spaces) belong to it.

**Read more:** [Executing modules as scripts](https://docs.python.org/3/tutorial/modules.html)

## 3. Core syntax

### Values

| TypeScript | Python |
|---|---|
| `number` | `int` (whole) or `float` (decimal) |
| `string` | `str` |
| `true` / `false` | `True` / `False` |
| `null` / `undefined` | `None` |
| `&&`, `\|\|`, `!` | `and`, `or`, `not` |
| `` `Hello ${name}` `` | `f"Hello {name}"` (an f-string) |

### Lists (JavaScript arrays)

```python
prices = [12.5, 3.0, 8.75]
prices.append(5.5)       # push
prices[0]                # first item
prices[-1]               # last item: negative indexes count from the end
prices[1:3]              # slice: items 1 and 2 (the end is not included)
len(prices)              # length
```

### Tuples (fixed lists)

A tuple is like a list that cannot change after it is made. It uses round brackets.

```python
point = (10, 20)
point[0]                 # 10: read like a list
x, y = point             # unpack: const [x, y] = point
point[0] = 5             # TypeError: a tuple cannot change
```

A comma makes a tuple, even without brackets. So one line can unpack two values:

```python
lowest, highest = min(prices), max(prices)   # the right side is a tuple of two values
```

Use a tuple for a small fixed group of values, like a pair, or several values returned from a function. The closest TypeScript match is a tuple type, `[number, number]`, made read-only.

### Dicts (JavaScript objects)

```python
product = {"name": "pen", "price": 2.5}
product["name"]          # read a key; a missing key raises an error
product.get("size")      # read a key; a missing key gives None
product["color"] = "blue"
```

### if / elif / else

```python
if stock == 0:
    print("Out of stock")
elif stock < 10:         # elif means "else if"
    print("Low stock")
else:
    print("In stock")
```

### Loops

```python
for p in prices:                         # for (const p of prices)
    print(p)

for i, p in enumerate(prices):           # index and value together
    print(i, p)

for key, value in product.items():       # keys and values of a dict
    print(key, value)

for i in range(1, 6):                    # 1 to 5: the end is not included
    print(i)
```

### Comprehensions (map and filter in one line)

Read a comprehension as **[keep this, for each item, if a condition]**:

```python
cheap = [p for p in prices if p < 10]    # prices.filter(p => p < 10)
with_tax = [p * 1.1 for p in prices]     # prices.map(p => p * 1.1)
```

**In our code:** [`practice.py`](practice.py) runs every example in this section.

**Read more:** [An informal introduction](https://docs.python.org/3/tutorial/introduction.html) · [Control flow](https://docs.python.org/3/tutorial/controlflow.html) · [Data structures](https://docs.python.org/3/tutorial/datastructures.html) · [f-strings](https://docs.python.org/3/tutorial/inputoutput.html)

## 4. Functions

```python
def label(name: str, in_stock: bool = True) -> str:
    """Return whether the product is available or sold out."""
    if in_stock:
        return f"{name}: available"
    return f"{name}: sold out"

label("Pen")                      # uses the default: in_stock=True
label("Book", in_stock=False)     # a keyword argument, passed by name
```

- `def` starts a function. `-> str` is the return type.
- A parameter with a default value is optional.
- **Keyword arguments** pass values by name, which makes calls easy to read.
- The `"""docstring"""` on the first line describes the function, like JSDoc.
- `return` gives a value back. `print` only shows text; it does not return anything.
- A **lambda** is a small one-line function: `lambda p: p.price` is like `p => p.price`.

**Read more:** [Defining functions](https://docs.python.org/3/tutorial/controlflow.html)

## 5. Type hints

Type hints label the types of variables, parameters and return values:

```python
def cheapest(products: list[Product], count: int = 3) -> list[Product]:
```

**The big difference from TypeScript:** Python does not check type hints when the code runs. Your editor can warn you, but wrong data still goes through. To check data at runtime, we use Pydantic (section 7).

**Read more:** [typing module](https://docs.python.org/3/library/typing.html)

## 6. Classes

```python
class SupportTicket(BaseModel):          # class SupportTicket extends BaseModel
    id: int
    subject: str

class UrgentTicket(SupportTicket):       # inherits every field, adds one
    escalated_to: str
```

Inheritance is written in brackets after the class name. Python keywords are lowercase: `class`, not `Class`.

**Read more:** [Classes](https://docs.python.org/3/tutorial/classes.html)

## 7. Pydantic: checking data

**Pydantic** checks data when an object is created. It is the Python version of Zod. We use it for any data that comes from outside the program, like an API response, because that data is not always correct.

```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str
    price: float = Field(gt=0)    # a rule: greater than 0
    in_stock: bool
```

What happens with different data:

| We create | Result |
|---|---|
| `Product(name="Pen", price=2.5, in_stock=True)` | A valid product |
| `Product(name="Pen", price=0, in_stock=True)` | `ValidationError`: price must be greater than 0 |
| `Product(name="Pen", price=2.5)` | `ValidationError`: `in_stock` is missing |
| `Product(name="Pen", price="10", in_stock=True)` | A valid product with `price` 10.0 |

**ValidationError** tells us the field, the reason and the bad value, so errors are easy to fix.

**Lax mode.** By default Pydantic converts safe values, like the text `"10"` to the number `10.0`. It does not convert unsafe ones, like `"abc"` to a number.

**Required or optional.** A field with no default is required. A default makes it optional. `| None` only allows the value `None`; it does not make the field optional.

| We write | Missing | `None` |
|---|---|---|
| `name: str` | Error | Error |
| `is_vip: bool = False` | Uses `False` | Error |
| `description: str \| None = None` | Uses `None` | Allowed |
| `brand: str \| None` | Error | Allowed |

In TypeScript, `description?: string` is the closest match to `description: str | None = None`.

**Strict mode: no conversion.** To reject `"10"` for a number, turn on strict mode. Then each value must already have the right type.

```python
from pydantic import BaseModel, ConfigDict, Field

class Product(BaseModel):
    price: float = Field(gt=0, strict=True)   # strict for one field

class StrictProduct(BaseModel):
    model_config = ConfigDict(strict=True)    # strict for every field
    name: str
    price: float
    in_stock: bool
```

| We create | Lax (default) | Strict |
|---|---|---|
| `price="10"` | `10.0` | `ValidationError` |
| `in_stock="true"` | `True` | `ValidationError` |
| `price=10` | `10.0` | `10.0`: an `int` is still allowed for a `float` |

Strict mode suits data that should already be typed, like our own JSON. Lax mode suits outside data, like form fields or query strings, where everything arrives as text.

**In our code:** [`models.py`](models.py) holds the `Product` model and a few practice models.

**Read more:** [Models](https://pydantic.dev/docs/validation/latest/concepts/models/) · [Fields and rules](https://pydantic.dev/docs/validation/latest/concepts/fields/) · [Conversion table](https://pydantic.dev/docs/validation/latest/concepts/conversion_table/) · [Strict mode](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/) · [Validation errors](https://pydantic.dev/docs/validation/latest/errors/validation_errors/)

## 8. Async code

**async / await** lets a program wait for slow outside work, like an API call, without blocking other work. The idea is the same as in JavaScript.

| JavaScript | Python |
|---|---|
| `async function f() {}` | `async def f():` |
| `await fetch(url)` | `await client.get(url)` |
| The event loop is already running | We start it: `asyncio.run(main())` |
| `Promise.all([...])` | `asyncio.gather(...)` |

**Event loop.** The part that runs async code and switches between tasks while they wait. Node starts it for you; in Python we start it ourselves with `asyncio.run()`.

**When async helps:** many calls that wait on the network or a database. Ten API calls can run at the same time with `asyncio.gather()`.

**When it does not help:** heavy CPU work, like a big calculation, because there is nothing to wait for. And a **blocking call** inside async code, like `time.sleep()`, stops the whole event loop. Use `await asyncio.sleep()` instead.

**Read more:** [Coroutines and tasks](https://docs.python.org/3/library/asyncio-task.html)

## 9. HTTP calls with httpx

**httpx** makes HTTP requests, like `fetch` or axios. It has a normal client and an async client.

```python
async with httpx.AsyncClient(timeout=10) as client:   # closes itself when done
    response = await client.get(API_URL)
    response.raise_for_status()                       # 4xx or 5xx → raise an error
data = response.json()                                # the body as dicts and lists
```

- `async with` opens the client and closes it at the end, even if an error happens.
- `timeout=10` stops a request that hangs for more than 10 seconds.
- `raise_for_status()` turns an error response into an exception. Without it, a 404 would pass silently.

**In our code:** [`fetch.py`](fetch.py) gets products from the DummyJSON test API, turns each one into a `Product`, and prints the 3 cheapest.

**Read more:** [Quickstart](https://www.python-httpx.org/quickstart/) · [Async support](https://www.python-httpx.org/async/)

## 10. Testing with pytest

**pytest** is the Python test runner, like Jest. It finds files named `test_*.py` and runs every function whose name starts with `test_`.

```python
def test_valid_product() -> None:
    product = Product(name="Pen", price=2.5, in_stock=True)
    assert product.price == 2.5                     # expect(...).toBe(...)

def test_bad_price_raises() -> None:
    with pytest.raises(ValidationError):            # the test passes only if this raises
        Product(name="Pen", price=0, in_stock=True)
```

**`assert`** is a Python keyword, not a pytest function. `assert condition` does nothing when the condition is true, and stops the test with an error when it is false. pytest needs no `expect` or `toBe`: it reads the condition and shows both sides when it fails.

```python
product = Product(name="Pen", price=2.5, in_stock=True)   # 1. create a product
assert product.price == 2.5                               # 2. is price 2.5? yes, so go on
```

If `price` were `3.0`, pytest would report `assert 3.0 == 2.5` and mark the test as failed.

**`pytest.raises`** checks that code fails in the expected way. It is Jest's `expect(() => ...).toThrow()`.

```python
with pytest.raises(ValidationError):            # 1. expect a ValidationError inside this block
    Product(name="Pen", price=0, in_stock=True) # 2. price 0 breaks the gt=0 rule, so Pydantic raises
```

| What happens inside the block | Test result |
|---|---|
| A `ValidationError` is raised | Passes: the bad data was rejected |
| Nothing is raised | Fails: the bad data was accepted |
| A different error is raised | Fails with that error |

`with` opens a block that sets something up and closes it at the end. Here it catches the error, so the error does not stop the test.
- Good tests need no internet. Our tests import `Product` directly and never call the API.

**In our code:** [`test_models.py`](test_models.py) has 4 tests. Run them with `uv run pytest 00-python-basics`.

**Read more:** [Get started](https://docs.pytest.org/en/stable/getting-started.html) · [Assertions](https://docs.pytest.org/en/stable/how-to/assert.html)

## 11. Code style with Ruff

**Ruff** is a linter and a formatter in one tool, like ESLint and Prettier together.

```bash
uv run ruff check       # find problems, like unused imports
uv run ruff format      # format the code
```

Our VS Code settings run Ruff on save, so the code is fixed and formatted as we type. One trap: fix-on-save removes an import that is not used yet. Write the code that uses an import before adding it.

**Read more:** [The Ruff linter](https://docs.astral.sh/ruff/linter/) · [The Ruff formatter](https://docs.astral.sh/ruff/formatter/)

---

**Next:** run the code in this folder (see the [README](README.md)), then revise with [NOTES.md](NOTES.md) and answer the interview questions.
