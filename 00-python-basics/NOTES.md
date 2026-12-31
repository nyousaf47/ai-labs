# T00 — Python basics: notes

Revision notes for this topic. To learn it, read [LESSON.md](LESSON.md) first. The topic overview is in [README.md](README.md).

## Big ideas

- **uv = npm + nvm.** It starts the project, installs packages, makes `.venv` and runs code with the right Python.
- **Plain vs packaged project.** Plain (`uv init`, the default): scripts and practice folders, run files directly. Packaged (`uv init --package`): one app you ship or install, with a `src/` folder, `[build-system]` and a command in `[project.scripts]`.
- **A Python file runs top to bottom.** No class or `main` is needed for a script. Real programs still use an entry point.
- **Type hints are not checked when the code runs.** Pydantic checks data at runtime, like Zod.
- **Split by job.** Models → logic functions → entry file → tests. Small pure functions are easy to test.

## How a program flows

```
uv run python 00-python-basics/fetch.py
        │
        ▼
fetch.py ── if __name__ == "__main__": asyncio.run(main())
        │
        ├─ main()            entry: connects the pieces
        ├─ fetch_products()  async: API call → Product objects
        └─ cheapest()        plain logic: sort, take 3
                │
        models.py ── Product (Pydantic checks every item)

test_models.py ── imports Product directly, no internet
```

## Key code

```python
class Product(BaseModel):
    name: str
    price: float = Field(gt=0)   # rule: greater than 0
    in_stock: bool

async with httpx.AsyncClient(timeout=10) as client:   # closes itself
    response = await client.get(API_URL)
    response.raise_for_status()                       # 4xx/5xx → error

sorted(products, key=lambda p: p.price)[:3]           # 3 cheapest

with pytest.raises(ValidationError):                  # test expects an error
    Product(name="Pen", price=0, in_stock=True)

if __name__ == "__main__":                            # not run on import
    asyncio.run(main())
```

## Syntax: TypeScript → Python

| TypeScript | Python |
|---|---|
| `class B extends A {}` | `class B(A):` |
| `function f(a: number): number {}` | `def f(a: int) -> int:` |
| `number` | `int` (whole) or `float` (decimal) |
| `null`, `void` | `None` |
| `true` / `false` | `True` / `False` |
| `&&`, `\|\|`, `!` | `and`, `or`, `not` |
| `else if` | `elif` |
| `i++` | `i += 1` |
| `` `Hello ${name}` `` | `f"Hello {name}"` |
| `arr.at(-1)` | `items[-1]` |
| `arr.slice(1, 3)` | `items[1:3]` |
| `arr.length` | `len(items)` |
| `obj.key` | `obj["key"]`, or `obj.get("key")` → `None` if missing |
| `const t: readonly [number, number] = [1, 2]` | `t: tuple[int, int] = (1, 2)` (cannot change) |
| `const [x, y] = t` | `x, y = t` |
| `arr.map(p => p * 2)` | `[p * 2 for p in items]` |
| `arr.filter(p => p < 10)` | `[p for p in items if p < 10]` |
| `for (const x of arr)` | `for x in items:` |
| `for (let i = 1; i < 6; i++)` | `for i in range(1, 6):` (end not included) |
| `/** JSDoc */` | `"""docstring"""` |

## Common traps for JavaScript developers

- `Class` → `class`. Python keywords are lowercase.
- The default goes after the type: `active: bool = True`.
- `number` → `int` or `float`.
- `print` inside a function that should `return`. `print` shows text; `return` gives the value back.
- Indent with 4 spaces. The indent decides what is inside a loop or `if`.
- Ruff's fix-on-save removes unused imports: write the code that uses an import before adding it.
- `gt` is greater than, `ge` is greater or equal. `Field(gt=0)` rejects 0.
- Dicts have no dot access: `product["name"]`, not `product.name`.
- httpx timeouts are in seconds, and a 4xx or 5xx does not raise until `raise_for_status()`.

## Terms

uv, pyproject.toml, virtual environment, lock file, dev dependencies, type hints, runtime, Pydantic, ValidationError, lax mode, strict mode, tuple, async/await, event loop, blocking call, entry point, pytest, assert, linter, docstring, comprehension. Meanings: [glossary](../docs/GLOSSARY.md).

## Model answers

Try each question first: say or write the answer without looking, then compare. The questions alone are in the [README](README.md#interview-questions).

Each answer is general: it answers the question, and nothing more. Under "More detail" are the follow-up questions, and **My example**: use it when someone asks "Have you done this?"

**1. Why use a virtual environment?**

A virtual environment is a private folder of packages for one project, like `node_modules` in JavaScript. Without it, Python installs packages for the whole computer. Then two projects can need different versions of the same package, and one can break the other. With it, each project keeps its own versions.

*Remember: one project, its own packages.*

<details>
<summary>More detail</summary>

- *Do you commit it to git?* No. I commit `pyproject.toml` and the lock file, and rebuild the environment from them.
- *What does the lock file do?* It saves the exact versions, so everyone gets the same setup.
- *My example:* I use uv. It creates the environment as `.venv`, and `uv sync` installs the exact versions from `uv.lock`.
</details>

**2. What does Pydantic give you that type hints alone do not?**

Type hints only describe the types. Python does not check them when the code runs, so bad data still passes. Pydantic checks the data when I create an object. If something is wrong, it raises an error with the field, the reason and the bad value. This matters for data from outside, like an API. It's like Zod in TypeScript.

*Remember: type hints describe, Pydantic checks.*

<details>
<summary>More detail</summary>

- *What else can it do?* Rules, like "price must be greater than 0", and safe conversion, like the text "10" to the number 10.0. That is called lax mode.
- *What does it not check?* If the data is true. A wrong price in the right format still passes.
- *My example:* I built a Product model with a price rule. Price -1 and a missing field both raised a `ValidationError`, and I wrote tests for these cases.
</details>

**3. When is `async` useful in Python, and when does it not help?**

Async helps when the program waits for something outside, like an API or a database. While one call waits, other work can run. So ten API calls can run at the same time. It does not help with heavy CPU work, because there is nothing to wait for. And a blocking call inside async code stops everything else.

*Remember: good for waiting, not for calculating.*

<details>
<summary>More detail</summary>

- *How do you run many calls together?* With `asyncio.gather()`.
- *What is a blocking call?* A call that does not give control back while it waits, like `time.sleep()`. It blocks the whole event loop.
- *What is different from Node?* In Node, the event loop is already running. In Python, I start it with `asyncio.run()`.
- *My example:* I used async with httpx to fetch products from an API. It was only one call, so async did not make it faster.
</details>

**4. How do you structure a small Python service so it is easy to test?**

I split the code by job. Data models go in one file, the logic goes in small functions, and calls to outside APIs stay separate. The main file only connects the pieces. So I can test the logic without the internet, a database or a key.

*Remember: one job per piece, outside calls separate.*

<details>
<summary>More detail</summary>

- *Why does `if __name__ == "__main__"` help?* The program does not start when a test imports the file.
- *What about a bigger service?* I use folders: API routes, services for the logic, providers for outside APIs, and models. Tests have their own folder.
- *My example:* one function fetches products from an API, and another finds the cheapest one. They are separate, so the second one can be tested without the internet.
</details>

**5. How is Python dependency management different from npm?**

The biggest difference is where packages go. npm installs them inside the project. Python installs them for the whole computer, unless I use a virtual environment. A modern tool like uv handles this for me. `pyproject.toml` is like `package.json`, `uv.lock` is like `package-lock.json`, and `.venv` is like `node_modules`.

*Remember: npm is per project, Python needs a virtual environment.*

<details>
<summary>More detail</summary>

- *What about versions of the language?* In JavaScript I use nvm for Node versions. uv manages packages and Python versions.
- *Where do dev tools go?* In a dev group, like `devDependencies`.
- *Is there a scripts block?* uv has none like npm's. I run tools with `uv run`, for example `uv run pytest`.
- *What is the older way?* pip with a requirements file.
</details>

## Practice questions

Answer each one out loud, then open the answer.

<details>
<summary><b>1. What do <code>pyproject.toml</code> and <code>uv.lock</code> each do? Which command installs everything after a fresh clone?</b></summary>

`pyproject.toml` describes the project: Python version, the dependencies we chose with version ranges (`pydantic>=2.12`), and dev groups. `uv.lock` pins the exact version of every package, sub-dependencies included, so every install is the same. After a clone, `uv sync` creates `.venv` and installs what the lock file says. Like `package.json`, `package-lock.json` and `npm ci`.
</details>

<details>
<summary><b>2. List, tuple, dict: what is the difference, and what is the closest TypeScript match?</b></summary>

A list is ordered and can change: `[1, 2]`, like an array. A tuple is ordered and cannot change: `(1, 2)`, like a readonly tuple type `[number, number]`; use it for fixed pairs or several return values. A dict holds key-value pairs, like an object or a `Map`. Read it with `d["key"]` (error if missing) or `d.get("key")` (`None` if missing). Dicts have no dot access.
</details>

<details>
<summary><b>3. What is the difference between <code>description: str | None = None</code> and <code>brand: str | None</code>?</b></summary>

`description` is optional: when it is missing, Pydantic uses `None`. `brand` is required: leaving it out raises a `ValidationError` (`missing`), but passing `None` is allowed. The default decides if a field is required; the type decides which values are allowed.
</details>

<details>
<summary><b>4. What does <code>Field(gt=0)</code> do? What happens to the price <code>"10"</code> by default, and how do we reject it?</b></summary>

`gt=0` means greater than 0, so 0 and negative prices raise a `ValidationError`. `ge=0` would allow 0 (`lt` and `le` are less than, less or equal). By default Pydantic is in lax mode and converts `"10"` to the field's type: `10.0` for a `float`. To reject text, use `Field(gt=0, strict=True)` for one field, or `model_config = ConfigDict(strict=True)` for the whole model.
</details>

<details>
<summary><b>5. Why do we need <code>asyncio.run(main())</code>, and what does <code>await</code> do?</b></summary>

Node runs an event loop for us; Python does not. `asyncio.run()` creates the loop, runs `main()` to the end and closes it. Call it once, at the entry point. Calling an async function without `await` only creates a coroutine object; nothing runs. `await` pauses only that function while it waits for I/O, like an HTTP call, and the loop can run other tasks. `asyncio.gather()` runs several calls at the same time.
</details>

<details>
<summary><b>6. In <code>fetch.py</code>, what do <code>async with</code>, <code>timeout=10</code> and <code>raise_for_status()</code> do?</b></summary>

`async with` opens the HTTP client and closes its connections when the block ends, even on an error. `timeout=10` gives the request at most 10 seconds (httpx uses seconds; its default is 5), then raises `httpx.TimeoutException`, so a stuck API cannot hang the program. httpx does not raise on 4xx or 5xx by itself, like `fetch` in JS. `raise_for_status()` raises `httpx.HTTPStatusError`, so we stop with a clear error instead of parsing an error page.
</details>

<details>
<summary><b>7. Explain <code>return sorted(products, key=lambda p: p.price)[:count]</code>. Does Python check <code>list[Product]</code> at runtime?</b></summary>

The type hints say the function takes a list of `Product` and returns one. `sorted` returns a new list (`.sort()` would change the original). `key=lambda p: p.price` sorts by price, like `p => p.price` in JS. `[:count]` keeps the first `count` items; a shorter list gives fewer items, not an error. Python does not check the hints when the code runs, and Pydantic does not check function arguments either: it checks data only when a model is created. `cheapest([1, 2])` fails inside the lambda with an `AttributeError`.
</details>

<details>
<summary><b>8. Interview: why validate API data with Pydantic instead of using the dict from <code>response.json()</code>?</b></summary>

API data comes from outside the program, so its shape can change: fields can be missing, renamed or the wrong type. With Pydantic we check it once, at the boundary, when the model is created. Bad data fails right there with an error that names the field and the reason, instead of a `KeyError` deep in the code or a wrong value that slips through. After that we work with typed objects, with editor help and rules like `price > 0`. Like Zod in TypeScript.
</details>
