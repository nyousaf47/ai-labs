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

**1. Why use a virtual environment?**
A virtual environment is a private folder of packages for one project. In my practice repo, uv created it as `.venv`. It's like `node_modules` in JavaScript. Without it, Python installs packages for the whole computer. Then two projects may need different versions of the same package, and one can break the other. With a virtual environment, each project keeps its own versions. The exact versions are saved in `uv.lock`, so anyone who runs `uv sync` gets the same setup. I don't commit `.venv` to git. I commit `pyproject.toml` and `uv.lock`, and the environment is rebuilt from them.

**2. What does Pydantic give you that type hints alone do not?**
Type hints only describe the types. Python does not check them when the code runs. My editor can warn me, but bad data still passes. Pydantic checks the data when I create an object. In my practice repo, I built a Product model with name, price and in_stock. I added a rule: price must be greater than 0. When I passed price -1, Pydantic raised a ValidationError. It told me the field, the reason and the bad value. A missing field also failed. It can also convert safe values. When I sent the price as the text "10", it became the number 10.0. This is called lax mode. It works like Zod in TypeScript. It matters for API data, because data from outside is not always correct. I wrote pytest tests for these cases.

**3. When is async useful, and when does it not help?**
Async helps when the program waits for something outside, like an API or a database. While one call waits, the event loop can run other work. So if I need ten API calls, I can run them at the same time with `asyncio.gather()`. Async does not help when the work is heavy on the CPU, like a big calculation. There is nothing to wait for. It also does not help if I call a blocking function inside async code, like time.sleep. That blocks the whole event loop. In my practice repo, I used async with httpx to fetch products from a test API. It was only one call, so async did not make it faster. In Python I start the event loop myself with asyncio.run(). In Node it is already running.

**4. How do you structure a small Python service so it is easy to test?**
I split the code by job. Models go in one file, with Pydantic. Logic goes in small functions. The entry file only connects the pieces. In my practice repo, models.py has the Product model. fetch.py has fetch_products, which calls the API, and cheapest, which sorts the products. They are separate, so I can test cheapest without the internet. The main function and the `if __name__ == "__main__"` line only start the program, so importing the file in a test does not run it. Test files start with test_, so pytest finds them. I wrote four tests for the Product model: good data, bad price, missing field, and price as text. For a bigger service, I would split it into folders: API routes, services for the logic, providers for outside APIs, and models. Tests sit in their own folder.

**5. How is Python dependency management different from npm?**
In JavaScript, I use npm for packages and nvm for Node versions. In Python, I used uv, and it does both. pyproject.toml is like package.json. uv.lock is like package-lock.json. The .venv folder is like node_modules. One big difference: npm always installs packages inside the project. Python installs them for the whole computer, unless I use a virtual environment. That's why every project needs one, and uv creates it for me. Dev tools like pytest and ruff go in a dev group, like devDependencies. Python has no scripts block like npm. I run tools with uv run, for example uv run pytest. The older Python way is pip with a requirements file. uv puts all of this in one tool, and it is very fast.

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
