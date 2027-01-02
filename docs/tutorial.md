# Building Production AI Services with Python

### A hands-on tutorial: Python, software engineering and AI engineering, learned by building a real project

> **Living document.** This tutorial grows with the *Customer Support Copilot*
> project. Each new project step adds or extends chapters. See the
> [Changelog](#changelog) at the end for what was added when.

---

## How to use this tutorial

This tutorial is written for **self-study, university exams and technical
interviews**. Every concept is explained in the same pattern:

| Section | What it gives you |
| --- | --- |
| **Why** | The problem the concept solves. If you can't explain the *why*, you don't understand the concept yet. |
| **What** | A plain-language definition, then the formal one. |
| **How** | Step-by-step explanation with runnable code and its real output. |
| **Compare** | Tables contrasting the concept with similar or confusing ones. |
| **Common mistakes** | Errors beginners (and interview candidates) make. |
| **In real projects** | How industry uses it, and where it appears in our project. |
| **Interview questions** | Questions with model answers (click to expand). |
| **Remember** | The few points to keep in your head. |

**How to study a chapter**

1. Read the **Why** and try to explain it aloud before reading further.
2. Type every code example yourself (don't copy-paste) and run it with
   `uv run python file.py`. Compare your output with the one shown.
3. Change the example and predict the output *before* running it.
4. Answer the interview questions aloud, then open the model answer.

**Golden rule for "why" questions:** imagine the system **without** the
feature and describe what goes wrong. That is the reason.

### The project this tutorial is built on

We are building a **Customer Support Copilot** for an online store called
*ShopKart*: an AI assistant that answers customers, looks up orders and takes
actions, built to production standards. Every concept here was used in that
project, and each chapter points to where.

```
customer_support_ecommerce/
├── src/customer_support_ecommerce/
│   ├── main.py                 # app factory: wires everything together
│   ├── api/                    # HTTP layer: middleware, dependencies, routes
│   ├── core/                   # config, logging, errors (used everywhere)
│   ├── schemas/                # request/response contracts (Pydantic)
│   └── services/               # business logic, prompts, LLM clients
├── tests/                      # automated tests
├── pyproject.toml, uv.lock     # dependencies
└── .env.example                # documented settings
```

### Learning path

```
PART I  Python foundations
  1 Modules & imports ─▶ 2 Functions & types ─▶ 3 Classes & OOP ─▶ 4 Dataclasses
  ─▶ 5 Protocols ─▶ 6 Exceptions ─▶ 7 Decorators ─▶ 8 Async ─▶ 9 ContextVars
  ─▶ 10 Logging ─▶ 11 Python toolbox
                         │
PART II Libraries        ▼
  12 Pydantic ─▶ 13 Configuration ─▶ 14 FastAPI
                         │
PART III Engineering     ▼
  15 Tooling ─▶ 16 HTTP & APIs ─▶ 17 Architecture ─▶ 18 Testing
  ─▶ 19 Observability ─▶ 20 Security ─▶ 21 AI engineering
  ─▶ 22 Docker ─▶ 23 Continuous integration
                         │
PART IV Reference        ▼
  24 Debugging playbook · 25 Glossary
```

---

## Table of contents

**Part I: Python foundations**

1. [Modules, packages and imports](#1-modules-packages-and-imports)
2. [Functions and type hints](#2-functions-and-type-hints)
3. [Classes and object-oriented programming](#3-classes-and-object-oriented-programming)
4. [Dataclasses](#4-dataclasses)
5. [Interfaces: Protocol vs abstract base classes](#5-interfaces-protocol-vs-abstract-base-classes)
6. [Exceptions and error handling](#6-exceptions-and-error-handling)
7. [Decorators and caching](#7-decorators-and-caching)
8. [Asynchronous programming: async and await](#8-asynchronous-programming-async-and-await)
9. [Context variables](#9-context-variables)
10. [Logging](#10-logging)
11. [The Python toolbox: everyday syntax and standard library](#11-the-python-toolbox-everyday-syntax-and-standard-library)

**Part II: Libraries**

12. [Pydantic: data validation](#12-pydantic-data-validation)
13. [Configuration with pydantic-settings](#13-configuration-with-pydantic-settings)
14. [FastAPI: building web APIs](#14-fastapi-building-web-apis)

**Part III: Engineering practices**

15. [Project setup and tooling](#15-project-setup-and-tooling)
16. [HTTP and API fundamentals](#16-http-and-api-fundamentals)
17. [Software architecture and design principles](#17-software-architecture-and-design-principles)
18. [Testing](#18-testing)
19. [Observability: logs, request ids and latency](#19-observability-logs-request-ids-and-latency)
20. [Security fundamentals](#20-security-fundamentals)
21. [AI engineering fundamentals](#21-ai-engineering-fundamentals)
22. [Containers with Docker](#22-containers-with-docker)
23. [Continuous integration with GitHub Actions](#23-continuous-integration-with-github-actions)

**Part IV: Reference**

24. [Debugging playbook](#24-debugging-playbook)
25. [Glossary](#25-glossary)

[Changelog](#changelog)

---

# Part I: Python foundations

## 1. Modules, packages and imports

### 1.1 Why do we need them?

Imagine writing the whole support copilot in one file: configuration, logging,
error handling, routes, prompts, LLM calls, thousands of lines. Finding
anything would be slow, two people editing the same file would constantly
conflict, and you could not reuse one part (say, the logging setup) without
copying it.

Splitting code into **files** and **folders** solves this: each piece lives in
one predictable place, can be reused, and can be tested on its own.

### 1.2 What are they?

| Term | Plain meaning | Example in our project |
| --- | --- | --- |
| **Module** | One `.py` file | `core/config.py` |
| **Package** | A folder of modules, marked by an `__init__.py` file | `core/` |
| **Sub-package** | A package inside a package | `services/llm/` inside `services/` |
| **Import** | Using code from another module | `from customer_support_ecommerce.core.config import Settings` |

### 1.3 How imports work

When Python runs `from customer_support_ecommerce.core.config import Settings`,
it does this step by step:

1. Find a package called `customer_support_ecommerce` on its search path
   (`sys.path`). Because we installed our project with `uv`, it is found in
   `src/customer_support_ecommerce/`.
2. Inside it, find the package `core` (the folder `core/` with `__init__.py`).
3. Inside that, find the module `config` (the file `config.py`) and run it
   once (modules are cached after the first import).
4. Take the name `Settings` from that module and bind it in the current file.

**The import path mirrors the folder path**, with dots instead of slashes:

```
from customer_support_ecommerce.core.config import Settings
       │                         │     │             │
       ▼                         ▼     ▼             ▼
src/customer_support_ecommerce/ core/ config.py   class Settings inside it
```

### 1.4 `__init__.py`

An `__init__.py` file (often empty) tells Python "this folder is a regular
package". It can also contain code that runs when the package is first
imported. In our project most are empty; the top-level one holds a docstring.

> Python 3.3+ also has *namespace packages* (folders without `__init__.py`),
> but they behave differently and are meant for special cases. In application
> code, always add `__init__.py`.

### 1.5 Import styles

| Style | Example | When to use |
| --- | --- | --- |
| Import a name | `from fastapi import FastAPI` | Most common; short to use |
| Import a module | `import json` then `json.dumps(...)` | When the module name adds clarity |
| Alias | `from starlette.exceptions import HTTPException as StarletteHTTPException` | To avoid a name clash |
| Absolute import | `from customer_support_ecommerce.core.config import Settings` | Our default: clear and unambiguous |
| Relative import | `from .config import Settings` | Allowed inside a package; we avoid it for clarity |
| Wildcard | `from x import *` | **Avoid**: hides where names come from |

### 1.6 Import order (PEP 8)

PEP 8 is Python's official style guide. Imports go at the top in **three
groups separated by a blank line**:

```python
import json                      # 1. standard library (comes with Python)
import logging

import pytest                    # 2. third-party packages (installed with uv)
from fastapi import FastAPI

from customer_support_ecommerce.main import create_app   # 3. your own code
```

**Why:** a reader sees at a glance what a file depends on. `uv run ruff check --fix .`
sorts imports automatically.

### 1.7 The src layout

```
project/
├── src/
│   └── customer_support_ecommerce/   ← the package
└── tests/
```

Putting the package under `src/` means tests can only import it **after it is
installed** (uv does this). So if a file is missing from the package, tests fail
on your machine, not later in production.

### 1.8 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Folder in the wrong place (e.g. `core/` at project root) | `ModuleNotFoundError: No module named 'customer_support_ecommerce.core'` | Move it inside `src/customer_support_ecommerce/` |
| Missing `__init__.py` | Strange import behaviour | Add an empty `__init__.py` |
| Name not defined in the file (typo, unsaved file) | `ImportError: cannot import name 'X'` | Check the file on disk (`Get-Content file.py`) |
| Hyphen in a package name | `SyntaxError` on import | Packages use underscores: `customer_support_ecommerce` |
| File named like a library (`logging.py` at the top level of a script folder) | Your file is imported instead of the library | Give files unique names, keep code inside the package |

**Reading the two import errors:**

| Error | Meaning | Look at |
| --- | --- | --- |
| `ModuleNotFoundError` | The **file or folder** can't be found | Location, `__init__.py`, which Python runs |
| `ImportError: cannot import name` | File found, but **the name is not inside it** | File contents: saved? typo? |

### 1.9 In real projects

Large codebases are organised into packages by **responsibility** (api, core,
services) or by **feature** (orders, payments). Either way, the rule is the
same: one concept per module, and imports show the dependencies.

### Interview questions

**Q. What is the difference between a module and a package?**

<details><summary>Model answer</summary>

A module is a single `.py` file. A package is a directory of modules, marked by
an `__init__.py`, that can contain sub-packages. Packages let you organise code
hierarchically and import it with dotted paths.
</details>

**Q. What does `ImportError: cannot import name 'X'` tell you, compared with `ModuleNotFoundError`?**

<details><summary>Model answer</summary>

`ModuleNotFoundError` means Python could not find the module itself (wrong
location, missing package, wrong environment). `cannot import name` means the
module was found but doesn't define `X` (typo, unsaved file, or circular import).
</details>

**Q. Why use a src layout?**

<details><summary>Model answer</summary>

Tests import the installed package rather than loose files in the working
directory, so packaging mistakes are caught early.
</details>

### Remember

- Import path = folder path with dots.
- Every package folder gets an `__init__.py`.
- Imports in three groups: standard library, third-party, your own.

---

## 2. Functions and type hints

### 2.1 Why type hints?

Look at this function:

```python
def build_reply(order, days):
    ...
```

Is `order` a string id or an object? Is `days` a number or text? You have to
read the whole function (or guess). Now:

```python
def build_reply(order_id: str, days: int) -> str:
    ...
```

The signature tells you everything. **Type hints are documentation that tools
can check**: your editor autocompletes and underlines mistakes, type checkers
(mypy, Pyright) find bugs before running the code, and libraries like FastAPI
and Pydantic *use* them to validate data and generate API docs.

### 2.2 What are they?

A type hint is an annotation `name: type` on parameters and `-> type` for the
return value.

```python
def add(a: int, b: int) -> int:
    return a + b
```

### 2.3 Important: hints are not enforced at runtime

```python
def add(a: int, b: int) -> int:
    return a + b


print(add(2, 3))
print(add("2", "3"))  # type hints are NOT enforced when the code runs
```

Output:

```
5
23
```

Python happily ran `"2" + "3"` and produced `"23"`. Plain Python **ignores**
hints while running. They are checked by:

- your editor and type checkers (before running), and
- libraries that read them on purpose, like **Pydantic and FastAPI**, which
  *do* validate at runtime (Chapter 12).

### 2.4 The types we use

| Hint | Meaning | Example in our project |
| --- | --- | --- |
| `str`, `int`, `float`, `bool` | Basic types | `latency_ms: int`, `log_json: bool` |
| `dict[str, str]` | Dictionary with string keys and string values | `-> dict[str, str]` on `/health` |
| `list[tuple[str, str]]` | List of pairs of strings | `self.calls` in `RecordingLLM` |
| `str \| None` | "A string **or** None" (a *union*) | `_clean_request_id(value: str \| None)` |
| `A \| B` | Either type | `llm: RecordingLLM \| DownLLM` |
| `None` | Returns nothing | `def test_x() -> None` |
| `Any` | Any type at all (switches checking off; use sparingly) | JSON log payload values |
| `Literal["a", "b"]` | Only these exact values | `env: Literal["local", "dev", "staging", "prod"]` |
| `Annotated[T, extra]` | Type `T` plus extra information for libraries | `Annotated[Settings, Depends(get_settings)]` |

### 2.5 `Literal`: a dropdown instead of a text box

`Literal` restricts a value to a fixed list. It is **validation**, not a
performance feature.

```python
from typing import Literal

from pydantic import BaseModel, ValidationError


class ConfigWithStr(BaseModel):
    env: str


class ConfigWithLiteral(BaseModel):
    env: Literal["local", "dev", "staging", "prod"]


print("--- With str ---")
config = ConfigWithStr(env="production")  # typo: should be "prod"
print("Loaded:", config.env)
if config.env == "prod":
    print("Using production database")
else:
    print("Using TEST database  <-- silent bug!")

print()
print("--- With Literal ---")
print("Valid value:", ConfigWithLiteral(env="prod").env)
try:
    ConfigWithLiteral(env="production")
except ValidationError as error:
    print("Rejected!")
    print(error)
```

Output:

```
--- With str ---
Loaded: production
Using TEST database  <-- silent bug!

--- With Literal ---
Valid value: prod
Rejected!
1 validation error for ConfigWithLiteral
env
  Input should be 'local', 'dev', 'staging' or 'prod' [type=literal_error, input_value='production', input_type=str]
```

Step by step:

1. With `str`, the typo `production` is accepted, because it *is* a string.
2. The check `config.env == "prod"` is silently `False`, so production uses the
   test database. No error anywhere: a **silent bug**.
3. With `Literal`, Pydantic compares the value to the allowed list and rejects
   it immediately, naming the allowed values.

SQL analogy: `CHECK (env IN ('local', 'dev', 'staging', 'prod'))`.

### 2.6 Type narrowing

A value typed `Exception` could be any exception. After an `isinstance` check,
the type checker knows the exact type:

```python
async def handle(request, exc: Exception):
    if not isinstance(exc, AppError):
        raise exc
    # From here on, the type checker knows exc is an AppError,
    # so exc.code and exc.message are allowed.
    return error_body(exc.code, exc.message)
```

We use this in our exception handlers (Chapter 14), because FastAPI requires
handlers to accept a general `Exception`.

### 2.7 Keyword arguments

```python
llm.generate(system=SYSTEM_PROMPT, user=request.message)   # clear
llm.generate(SYSTEM_PROMPT, request.message)               # which is which?
```

Both parameters are strings, so swapping them by accident would not raise any
error. Keyword arguments make the call self-explanatory and order-proof.

### 2.8 Docstrings

A docstring is a string literal as the first statement of a module, class or
function. Tools (`help()`, editors, documentation generators) read it.

```python
def get_settings() -> Settings:
    """Read the environment once and reuse the same Settings object."""
```

Good docstrings say **what and why**, not how (the code shows how).

### 2.9 Common mistakes

| Mistake | Why it's wrong |
| --- | --- |
| Believing hints validate data at runtime | Plain Python ignores them; use Pydantic for runtime validation |
| Using `Any` everywhere | Switches off all checking; you lose the benefit |
| `Literal` thought of as "faster lookup" | It's about allowed values (validation) |
| Positional arguments for same-typed parameters | Easy to swap silently; use keywords |

### Interview questions

**Q. Are Python type hints enforced at runtime?**

<details><summary>Model answer</summary>

No. The interpreter ignores them. They are used by editors and static type
checkers, and by libraries such as Pydantic and FastAPI, which read them to
validate data at runtime on purpose.
</details>

**Q. Why use `Literal["local", "dev", "staging", "prod"]` instead of `str` for an environment setting?**

<details><summary>Model answer</summary>

It restricts the value to known options, so a configuration typo fails at
startup instead of silently misbehaving in production. It also documents the
allowed values and gives autocomplete.
</details>

### Remember

- Hints are documentation that tools check; Pydantic/FastAPI enforce them.
- `X | None` means "X or nothing".
- `Literal` = only these values.

---

## 3. Classes and object-oriented programming

### 3.1 Why classes?

Some things in a program have **data** and **behaviour** that belong together.
A chat service has an LLM (data) and answers messages (behaviour). A class
bundles them, and lets you create many independent objects from one blueprint.

### 3.2 What is a class?

- A **class** is a blueprint: `class Order: ...`
- An **object** (instance) is one thing built from it: `Order("A1", 500)`
- **Attributes** are the object's data; **methods** are its functions.
- `__init__` is the **constructor**: it runs when an object is created and sets
  up its attributes. `self` is the object being built.

### 3.3 Class attributes vs instance attributes

This distinction is a favourite interview topic.

```python
class Order:
    currency = "INR"  # class attribute: shared by all orders

    def __init__(self, order_id: str, amount: int) -> None:
        self.order_id = order_id  # instance attribute: one per order
        self.amount = amount


a = Order("A1", 500)
b = Order("B2", 900)
print(a.order_id, a.amount, a.currency)
print(b.order_id, b.amount, b.currency)

Order.currency = "USD"  # change the class attribute
print(a.currency, b.currency)

a.currency = "EUR"  # creates an INSTANCE attribute on a only
print(a.currency, b.currency, Order.currency)
```

Output:

```
A1 500 INR
B2 900 INR
USD USD
EUR USD USD
```

Step by step:

1. `order_id` and `amount` are stored **on each object**, so `a` and `b` differ.
2. `currency` is stored **once, on the class**. Both objects read it from there.
3. Changing `Order.currency` changes what **every** object sees.
4. `a.currency = "EUR"` does **not** change the class: it creates a new
   attribute on `a` only, which *hides* the class attribute for `a`.
   Attribute lookup order: **the object first, then its class**.

| | Class attribute | Instance attribute |
| --- | --- | --- |
| Defined | In the class body | In `__init__` via `self.x = ...` |
| Stored | Once, on the class | On each object |
| Shared? | Yes, by all instances | No |
| Our project | `AppError.status_code`, `FakeLLM.model_name` | `AppError.message`, `ChatService._llm` |

### 3.4 Inheritance

**Why:** our errors share behaviour (a message, a status code, a code) but differ
in values. Writing the same constructor in every error class would be repetitive.

**What:** a subclass **inherits** everything from its parent and can
**override** (replace) parts.

```python
class AppError(Exception):
    status_code = 500
    code = "internal_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


try:
    raise NotFoundError("Order A1 not found.")
except AppError as error:
    print(type(error).__name__, error.status_code, error.code)
    print(error.message)
    print(str(error))

print(isinstance(NotFoundError("x"), AppError))
print(isinstance(NotFoundError("x"), Exception))
print([cls.__name__ for cls in NotFoundError.__mro__])
```

Output:

```
NotFoundError 404 not_found
Order A1 not found.
Order A1 not found.
True
True
['NotFoundError', 'AppError', 'Exception', 'BaseException', 'object']
```

Step by step:

1. `NotFoundError` has no `__init__`, so it **inherits** `AppError.__init__`.
2. It **overrides** two class attributes: `status_code` and `code`.
3. `except AppError` catches it, because a `NotFoundError` **is an** `AppError`
   ("is-a" relationship). One handler covers every subclass.
4. `super().__init__(message)` calls the parent's (`Exception`'s) constructor,
   which is why `str(error)` also shows the message.
5. `__mro__` (**Method Resolution Order**) is the order Python searches for an
   attribute: the class, then its parent, up to `object`.

### 3.5 Overriding methods

We override library methods to customise behaviour:

| Our class | Parent | Method overridden | Purpose |
| --- | --- | --- | --- |
| `JsonFormatter` | `logging.Formatter` | `format()` | Output JSON instead of text |
| `RequestIdFilter` | `logging.Filter` | `filter()` | Add the request id to each record |
| `RequestContextMiddleware` | `BaseHTTPMiddleware` | `dispatch()` | Run code around each request |

The library calls these methods at the right time; we only supply the behaviour.
This is called the **template method** idea: the parent defines *when*, the
child defines *what*.

### 3.6 Composition: "has-a" instead of "is-a"

```python
class ChatService:
    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm      # ChatService HAS an LLM
```

`ChatService` doesn't inherit from an LLM; it **holds** one. This is
**composition**. It is usually more flexible than inheritance, because the part
can be swapped (a real LLM in production, a fake in tests).

| | Inheritance ("is-a") | Composition ("has-a") |
| --- | --- | --- |
| Example | `NotFoundError` is an `AppError` | `ChatService` has an `LLMClient` |
| Coupling | Tight: child depends on parent's internals | Loose: depends only on the part's interface |
| Swap at runtime? | No | Yes |
| Rule of thumb | For true type hierarchies | **Prefer** for combining behaviour |

### 3.7 Naming conventions and "private"

| Convention | Meaning | Example |
| --- | --- | --- |
| `PascalCase` | Classes | `ChatService` |
| `snake_case` | Functions, variables, modules | `get_settings`, `request_id` |
| `UPPER_CASE` | Constants | `REQUEST_ID_HEADER` |
| `_name` | "Internal, don't use from outside" | `self._llm`, `_clean_request_id` |

Python has no true private attributes; the underscore is a **convention** that
other developers (and linters) respect.

### 3.8 Common mistakes

| Mistake | Consequence |
| --- | --- |
| Forgetting `self` as the first method parameter | `TypeError: takes 0 positional arguments but 1 was given` |
| Mutable class attribute (e.g. `items = []` in class body) | All instances share one list: changes leak between objects |
| Forgetting `super().__init__()` when overriding `__init__` | Parent's setup never runs |
| Deep inheritance trees | Hard to follow; prefer composition |

### Interview questions

**Q. What is the difference between a class attribute and an instance attribute?**

<details><summary>Model answer</summary>

A class attribute is defined in the class body and shared by all instances. An
instance attribute is set on `self` (usually in `__init__`) and belongs to one
object. Lookup checks the instance first, then the class, so assigning on an
instance creates a new instance attribute that hides the class one.
</details>

**Q. Composition vs inheritance: when would you choose each?**

<details><summary>Model answer</summary>

Inheritance models a true "is-a" relationship (a `NotFoundError` is an
`AppError`). Composition models "has-a" (a `ChatService` has an LLM client) and
is preferred for combining behaviour because parts can be swapped, for example
a fake LLM in tests.
</details>

**Q. What does `super()` do?**

<details><summary>Model answer</summary>

It returns a proxy to the next class in the method resolution order, so you can
call the parent's implementation (typically `super().__init__(...)`) and then
add your own behaviour.
</details>

### Remember

- Lookup order: object, then class, then parents (MRO).
- Inheritance = is-a; composition = has-a. Prefer composition.
- `_name` means internal by convention.

---

## 4. Dataclasses

### 4.1 Why?

Many classes only **hold data**. Writing them by hand is repetitive:

```python
class LLMResult:
    def __init__(self, text, model, input_tokens=0, output_tokens=0):
        self.text = text
        self.model = model
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
    # ...plus __repr__ for printing, __eq__ for comparing...
```

### 4.2 What?

`@dataclass` generates `__init__`, `__repr__` (readable printing) and `__eq__`
(comparison by value) from the field list. `frozen=True` also makes objects
**immutable** (read-only after creation).

```python
from dataclasses import FrozenInstanceError, dataclass


@dataclass(frozen=True)
class LLMResult:
    text: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0


result = LLMResult(text="Hello", model="fake-llm", input_tokens=12)
print(result)
print(result == LLMResult("Hello", "fake-llm", 12, 0))

try:
    result.text = "Changed"
except FrozenInstanceError as error:
    print("Cannot change:", error)
```

Output:

```
LLMResult(text='Hello', model='fake-llm', input_tokens=12, output_tokens=0)
True
Cannot change: cannot assign to field 'text'
```

1. Printing shows all fields (generated `__repr__`), useful in logs and debugging.
2. Two results with the same values are equal (generated `__eq__`).
3. Changing a field raises an error: the result of an LLM call can't be
   modified by accident somewhere else in the program.

### 4.3 Dataclass vs Pydantic model

| | `@dataclass` | Pydantic `BaseModel` |
| --- | --- | --- |
| Part of | Standard library | Third-party library |
| Validates types at runtime? | No | Yes |
| Converts JSON ↔ objects | No | Yes |
| Best for | Internal data passed between our own functions | Data crossing a boundary: API requests, config, files |
| Our project | `LLMResult` | `ChatRequest`, `ChatResponse`, `Settings` |

**Rule:** validate at the boundaries (Pydantic), use light dataclasses inside.

### 4.4 Common mistakes

- Putting a field **without** a default after one **with** a default:
  `TypeError: non-default argument follows default argument`.
- Using a mutable default (`items: list = []`): use
  `field(default_factory=list)` instead.

### Interview question

**Q. When would you use a dataclass instead of a Pydantic model?**

<details><summary>Model answer</summary>

For internal data that our own trusted code creates, where runtime validation is
unnecessary overhead. Pydantic is for untrusted data at the boundaries (requests,
config, external APIs) where validation and parsing are needed.
</details>

---
## 5. Interfaces: Protocol vs abstract base classes

### 5.1 Why do we need interfaces?

Our chat service needs "something that can generate an answer". Today that's a
fake; tomorrow Claude; later an open-source model from Hugging Face. If the
service were written directly against one vendor's SDK, switching would mean
rewriting the service, and tests would have to call the real (paid, slow,
unpredictable) API.

An **interface** describes *what* a component can do, without saying *how*.
Code written against the interface works with any implementation.

### 5.2 Intuition: duck typing

Python has always worked on **duck typing**: "if it walks like a duck and
quacks like a duck, it's a duck". Python doesn't check what class an object is;
it just calls the method.

```python
from typing import Protocol


class Speaker(Protocol):
    def speak(self) -> str: ...


class Dog:  # does NOT inherit from Speaker
    def speak(self) -> str:
        return "Woof"


class Robot:  # does NOT inherit from Speaker either
    def speak(self) -> str:
        return "Beep"


def introduce(thing: Speaker) -> None:
    print("It says:", thing.speak())


introduce(Dog())
introduce(Robot())
```

Output:

```
It says: Woof
It says: Beep
```

`Dog` and `Robot` never mention `Speaker`, yet both are accepted, because they
have a `speak()` method with the right signature. A **Protocol** is duck typing
that type checkers can verify.

### 5.3 What is a Protocol?

A `Protocol` (from `typing`) declares methods, with `...` as the body. Any class
whose methods match is considered an implementation. This is **structural
typing**: compatibility is decided by **structure** (the methods it has), not by
**name** (what it inherits from).

Our project:

```python
class LLMClient(Protocol):
    """Anything with this async `generate` method can be used as an LLM."""

    async def generate(self, system: str, user: str) -> LLMResult:
        ...
```

`FakeLLM`, `RecordingLLM` and `DownLLM` (in tests) all satisfy it without
inheriting from it.

### 5.4 The alternative: abstract base classes (ABC)

```python
from abc import ABC, abstractmethod


class LLMClientBase(ABC):
    @abstractmethod
    async def generate(self, system: str, user: str) -> LLMResult: ...


class AnthropicLLM(LLMClientBase):   # must inherit explicitly
    async def generate(self, system: str, user: str) -> LLMResult: ...
```

With an ABC, implementations **must inherit** from the base. If a subclass
forgets to implement an abstract method, creating an object raises `TypeError`.

### 5.5 Protocol vs ABC

| | `Protocol` | `ABC` |
| --- | --- | --- |
| Typing style | Structural ("has the methods") | Nominal ("inherits from the base") |
| Implementations must inherit? | No | Yes |
| Checked by | Type checkers (mypy, Pyright) | Python at runtime, when instantiating |
| Third-party classes can satisfy it? | Yes, without changes | Only if they inherit (or are registered) |
| Can share implementation code? | No (interface only) | Yes (base can have real methods) |
| Best for | Decoupling; fakes in tests | Frameworks where a shared base adds behaviour |

We chose `Protocol` because it keeps implementations completely decoupled: a
test fake is just a small class with one method.

### 5.6 Why this matters: Dependency Inversion

The **D** in **SOLID** is the Dependency Inversion Principle: *high-level code
should depend on abstractions, not on concrete details*.

```
Without an interface:           With an interface:
ChatService ──▶ Anthropic SDK   ChatService ──▶ LLMClient (Protocol)
                                                   ▲      ▲      ▲
                                             FakeLLM  AnthropicLLM  HuggingFaceLLM
```

Benefits in our project:

- **Testability:** tests inject fakes: no cost, no network, no API key in CI,
  outages simulated on demand.
- **Flexibility:** switch providers with one config change.
- **Resilience (later):** fallback to another model when one provider is down;
  route easy questions to a cheaper model.

### Interview questions

**Q. What is a Protocol, and how is it different from an abstract base class?**

<details><summary>Model answer</summary>

A Protocol defines an interface structurally: any class with matching methods
satisfies it, without inheriting from it; type checkers verify it. An ABC
requires explicit inheritance and is enforced at runtime when instantiating.
Protocols keep implementations decoupled, so fakes or third-party classes can
satisfy the interface without knowing it exists.
</details>

**Q. Explain the Dependency Inversion Principle with an example.**

<details><summary>Model answer</summary>

High-level logic depends on an abstraction, not a concrete implementation. Our
`ChatService` depends on an `LLMClient` interface rather than a vendor SDK, so
we can inject a fake in tests and switch or combine providers in production
without changing the service.
</details>

---

## 6. Exceptions and error handling

### 6.1 Why?

Things go wrong: an order doesn't exist, input is invalid, the LLM provider is
down, or there's a bug. Without a deliberate approach, errors crash the
program, show confusing messages, or leak internal details to users.

### 6.2 What is an exception?

An **exception** is an object that signals an error. `raise` throws it; it
travels up the call stack until some `try/except` catches it. If nothing
catches it, the program (or request) fails with a **traceback** (the list of
calls that led to the error).

### 6.3 The full try statement

```python
def divide(a: int, b: int) -> None:
    try:
        print("  try: starting")
        result = a / b
    except ZeroDivisionError as error:
        print("  except:", error)
    else:
        print("  else: result is", result)
    finally:
        print("  finally: always runs")


print("divide(10, 2)")
divide(10, 2)
print("divide(10, 0)")
divide(10, 0)
```

Output:

```
divide(10, 2)
  try: starting
  else: result is 5.0
  finally: always runs
divide(10, 0)
  try: starting
  except: division by zero
  finally: always runs
```

| Block | Runs when |
| --- | --- |
| `try` | Always first |
| `except X as error` | An exception of type `X` (or a subclass) was raised in `try` |
| `else` | No exception was raised |
| `finally` | **Always**, even after `return` or an uncaught exception. Used for cleanup. |

In our middleware, `finally: request_id_ctx.reset(token)` guarantees the
request id is cleared whatever happens.

### 6.4 The exception hierarchy

```
BaseException
├── KeyboardInterrupt      (Ctrl+C)
├── SystemExit             (sys.exit())
└── Exception              (all "normal" errors)
    ├── ValueError, TypeError, KeyError, ZeroDivisionError, ...
    └── AppError           (ours)
        ├── NotFoundError
        └── LLMUnavailableError
```

**Why `except Exception` and never a bare `except:`?** A bare `except:` also
catches `KeyboardInterrupt` and `SystemExit`, so Ctrl+C would stop working and
the program could not exit cleanly.

### 6.5 Custom exception hierarchies

Our own base class gives every deliberate error a **stable code** and an
**HTTP status**:

```python
class AppError(Exception):
    status_code: int = 500
    code: str = "internal_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


class LLMUnavailableError(AppError):
    status_code = 503
    code = "llm_unavailable"
```

Benefits:

- One handler (`except AppError` or an `AppError` exception handler) covers all.
- A new error type is three lines.
- Callers can catch specific errors (`except NotFoundError`) when they need to.

### 6.6 Expected errors vs bugs

| | Expected errors | Unexpected errors (bugs) |
| --- | --- | --- |
| Examples | Order not found, invalid input, provider down | `AttributeError` on `None`, typos, logic errors |
| Raised by | Our code, on purpose (`raise NotFoundError(...)`) | Nobody on purpose |
| HTTP status | 404, 422, 503... | 500 |
| Message to the client | Specific and helpful | **Generic** ("Something went wrong") |
| Logged as | `warning`, no stack trace | `error` **with** full stack trace |
| Needs a developer? | No | Yes: it must be fixed |

### 6.7 Re-raising

`raise` with an existing exception object passes it on:

```python
if not isinstance(exc, AppError):
    raise exc   # not ours: let it continue to the next handler
```

### 6.8 Common mistakes

| Mistake | Why it's bad |
| --- | --- |
| Bare `except:` | Catches Ctrl+C and system exit |
| `except Exception: pass` (swallowing errors) | Bugs disappear silently; impossible to debug |
| Showing `str(exception)` to users | Can leak passwords, SQL, file paths |
| Catching too broadly too early | Hides which operation actually failed |

### Interview questions

**Q. What is the difference between `except:` and `except Exception:`?**

<details><summary>Model answer</summary>

A bare `except:` catches everything derived from `BaseException`, including
`KeyboardInterrupt` and `SystemExit`. `except Exception:` catches only normal
errors, so Ctrl+C and clean shutdowns still work.
</details>

**Q. When does `finally` run?**

<details><summary>Model answer</summary>

Always: after normal completion, after an exception is handled, when an
exception propagates, and even after a `return` in `try`. It is used for
cleanup such as closing files, releasing locks or resetting context.
</details>

**Q. Why create a custom exception hierarchy?**

<details><summary>Model answer</summary>

So deliberate errors carry stable codes and statuses, can be handled in one
place via the base class, and can still be caught individually. It separates
expected business errors from unexpected bugs.
</details>

---

## 7. Decorators and caching

### 7.1 Why?

Sometimes you want to add the same behaviour (timing, caching, registering a
route) to many functions without editing each one. A **decorator** wraps a
function to add behaviour around it.

### 7.2 Foundation: functions are objects

In Python, a function can be stored in a variable, passed to another function,
and returned from a function. A decorator is simply **a function that takes a
function and returns a new function**.

```python
@timed
def slow_square(n): ...
```

is exactly the same as:

```python
def slow_square(n): ...
slow_square = timed(slow_square)
```

### 7.3 Writing a decorator, step by step

```python
import time
from functools import lru_cache, wraps


def timed(func):
    """A decorator: wraps a function and prints how long it took."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"{func.__name__} took {elapsed_ms:.0f} ms")
        return result

    return wrapper


@timed
def slow_square(n: int) -> int:
    time.sleep(0.2)
    return n * n


print(slow_square(4))
```

Output:

```
slow_square took 200 ms
16
```

1. `timed` receives the original `slow_square` as `func`.
2. It defines `wrapper`, which records the time, calls `func`, prints the
   duration and returns the result.
3. `timed` returns `wrapper`; the name `slow_square` now points to `wrapper`.
4. `*args, **kwargs` accept any positional and keyword arguments and pass
   them through unchanged.
5. `@wraps(func)` copies the original name and docstring onto `wrapper`
   (otherwise `slow_square.__name__` would be `"wrapper"`).

### 7.4 Decorators we use

| Decorator | What it does |
| --- | --- |
| `@app.get("/health")`, `@router.post("/chat")` | **Registers** the function as the handler for a URL (returns it unchanged) |
| `@lru_cache` | Remembers results so the function body runs once per set of arguments |
| `@dataclass(frozen=True)` | Decorates a **class**, generating methods |

### 7.5 `lru_cache`: run once, reuse the result

```python
calls = 0


@lru_cache
def load_settings() -> dict[str, str]:
    global calls
    calls += 1
    return {"env": "local"}


load_settings()
load_settings()
load_settings()
print("load_settings body ran", calls, "time(s)")
print(load_settings() is load_settings())
```

Output:

```
load_settings body ran 1 time(s)
True
```

- **LRU** = *Least Recently Used*: when the cache is full, the least recently
  used entry is dropped. With no arguments there is only one entry.
- `is` checks **identity** (same object in memory): every call returns the
  *same* object.

Our `get_settings()` uses this so the environment is read and validated once.
In tests we call `get_settings.cache_clear()` to force a fresh read.

### Interview questions

**Q. What is a decorator?**

<details><summary>Model answer</summary>

A callable that takes a function (or class) and returns a replacement, usually
a wrapper that adds behaviour before or after the original. `@d` above `def f`
is shorthand for `f = d(f)`.
</details>

**Q. Why use `functools.wraps` in a decorator?**

<details><summary>Model answer</summary>

It copies the wrapped function's metadata (name, docstring, signature) to the
wrapper, so debugging, logging and frameworks that inspect functions still see
the original.
</details>

---

## 8. Asynchronous programming: async and await

### 8.1 Why?

An LLM call takes one to several seconds, and almost all of that time the
program is just **waiting** for the network. If the server waited idly, one
slow request would block everyone. Async programming lets the server **work on
other requests while one is waiting**.

**Restaurant analogy:** a synchronous waiter takes one order, stands at the
kitchen until the food is ready, serves it, then takes the next order. An
asynchronous waiter takes an order, passes it to the kitchen, and serves other
tables while it cooks. Same waiter, far more customers.

### 8.2 What are `async` and `await`?

- `async def` defines a **coroutine function**. Calling it doesn't run it
  immediately; it creates a coroutine that an **event loop** runs.
- `await x` means "pause me here until `x` is done, and let the event loop run
  other work meanwhile".
- The **event loop** is the scheduler that switches between waiting tasks.
  FastAPI/Uvicorn run one for you; in scripts you start one with `asyncio.run()`.

### 8.3 Seeing the difference

```python
import asyncio
import time


async def call_llm(name: str) -> str:
    await asyncio.sleep(1)  # pretend the LLM takes 1 second to answer
    return f"answer for {name}"


async def one_by_one() -> None:
    start = time.perf_counter()
    for name in ["A", "B", "C"]:
        await call_llm(name)
    print(f"one by one: {time.perf_counter() - start:.1f} s")


async def all_together() -> None:
    start = time.perf_counter()
    answers = await asyncio.gather(call_llm("A"), call_llm("B"), call_llm("C"))
    print(f"together:   {time.perf_counter() - start:.1f} s", answers)


asyncio.run(one_by_one())
asyncio.run(all_together())
```

Output:

```
one by one: 3.0 s
together:   1.0 s ['answer for A', 'answer for B', 'answer for C']
```

- **One by one:** each `await` waits for its call to finish before starting the
  next: 1 + 1 + 1 = 3 seconds.
- **`asyncio.gather`:** starts all three, and the waits **overlap**: about 1 second.

A web server gets this benefit automatically: while request A awaits the LLM,
requests B and C are handled.

### 8.4 Concurrency vs parallelism

| | Concurrency (async) | Parallelism (multiprocessing) |
| --- | --- | --- |
| Meaning | Many tasks **in progress**, taking turns | Many tasks **running at the same instant** |
| Uses | One thread, one CPU core | Multiple cores |
| Best for | **I/O-bound** work: network, LLM APIs, databases | **CPU-bound** work: heavy computation |
| Our case | LLM and API calls → async | Not needed yet |

### 8.5 The golden rule: never block the event loop

Inside `async def`, use non-blocking calls:

| Blocking (bad inside async) | Non-blocking (good) |
| --- | --- |
| `time.sleep(1)` | `await asyncio.sleep(1)` |
| `requests.get(url)` | `await httpx_client.get(url)` |
| A synchronous LLM SDK client | The SDK's **async** client |

One blocking call freezes **every** request on that server until it finishes.

### 8.6 Common mistakes

| Mistake | Result |
| --- | --- |
| Forgetting `await` | You get a coroutine object instead of the result, plus a "was never awaited" warning |
| Blocking calls inside `async def` | The whole server stalls |
| `await` in a normal `def` | `SyntaxError` |

### Interview questions

**Q. When does async help, and when doesn't it?**

<details><summary>Model answer</summary>

It helps with I/O-bound work (network calls, LLM APIs, databases), because
while one task waits, others run on the same thread. It doesn't speed up
CPU-bound work; that needs multiple processes.
</details>

**Q. What happens if you call `time.sleep()` inside an async endpoint?**

<details><summary>Model answer</summary>

It blocks the event loop, so no other request on that worker can progress until
it finishes. Use `await asyncio.sleep()` or async clients instead.
</details>

---
## 9. Context variables

### 9.1 Why?

We want every log line to include the id of the request it belongs to. Passing
`request_id` as a parameter through every function would be tedious and
error-prone. A global variable seems easier, but with async code **many
requests run at once on one thread**, taking turns at every `await`. A global
gets overwritten by whichever request ran last.

### 9.2 Seeing the problem and the fix

```python
import asyncio
from contextvars import ContextVar

current_user_global = "-"
current_user_ctx: ContextVar[str] = ContextVar("current_user", default="-")


async def handle_with_global(user: str) -> None:
    global current_user_global
    current_user_global = user
    await asyncio.sleep(0.1)  # another request runs while we wait
    print(f"global     | handling {user}, but variable says {current_user_global}")


async def handle_with_contextvar(user: str) -> None:
    current_user_ctx.set(user)
    await asyncio.sleep(0.1)
    print(f"contextvar | handling {user}, variable says {current_user_ctx.get()}")


async def main() -> None:
    await asyncio.gather(handle_with_global("alice"), handle_with_global("bob"))
    await asyncio.gather(handle_with_contextvar("alice"), handle_with_contextvar("bob"))


asyncio.run(main())
```

Output:

```
global     | handling alice, but variable says bob
global     | handling bob, but variable says bob
contextvar | handling alice, variable says alice
contextvar | handling bob, variable says bob
```

Step by step:

1. Alice's task sets the global to `alice`, then `await`s.
2. While Alice waits, Bob's task runs and sets the global to `bob`.
3. Alice resumes and reads `bob`: **wrong user**. In a real system, Alice's
   logs would carry Bob's request id.
4. With a `ContextVar`, each async task has **its own copy**, so both read their
   own value.

### 9.3 What is a ContextVar?

A `ContextVar` is a variable whose value depends on the **current execution
context** (roughly, the current async task). Think of it as a "per-request
global".

| Method | What it does |
| --- | --- |
| `ContextVar("name", default="-")` | Create it (once, at module level) |
| `var.set(value)` | Set the value for the current context; returns a **token** |
| `var.get()` | Read the current value (or the default) |
| `var.reset(token)` | Restore the value from before that `set` |

### 9.4 In our project

```python
token = request_id_ctx.set(request_id)   # at the start of a request
try:
    ...                                  # all logging inside sees this id
finally:
    request_id_ctx.reset(token)          # always clean up
```

The `finally` guarantees the id never leaks into unrelated work.

### 9.5 Where else this pattern is used

Request-scoped data in web frameworks, database transactions, the current user
for permission checks, and tracing libraries such as OpenTelemetry.

### Interview question

**Q. Why use a ContextVar instead of a global variable for the request id?**

<details><summary>Model answer</summary>

Many requests run concurrently on the same thread. A global would be
overwritten by another request during an `await`; a ContextVar keeps a separate
value per async task, so each request sees its own id.
</details>

---

## 10. Logging

### 10.1 Why not just `print()`?

| Need | `print()` | `logging` |
| --- | --- | --- |
| Severity levels (info, warning, error) | No | Yes |
| Turn detail on/off without editing code | No | Yes (`APP_LOG_LEVEL`) |
| Know which module wrote the line | No | Yes (logger name) |
| Timestamps, JSON format | Manual | Configurable once |
| Stack traces for errors | Manual | `logger.exception(...)` |
| Send to files, cloud services | No | Handlers |

### 10.2 The four building blocks

```
logger.info("order created")
        │
        ▼
   LOGGER  ─────── creates a LogRecord (message, level, logger name, time...)
        │
        ▼ (record travels up to the root logger)
   HANDLER ─────── decides WHERE output goes (stdout, file, network)
        │
        ├─ FILTER ──── can inspect or modify records (we add request_id)
        │
        └─ FORMATTER ─ decides HOW a record becomes text (plain or JSON)
```

| Piece | Our project |
| --- | --- |
| **Logger** | `logging.getLogger(__name__)` in each module |
| **Handler** | `StreamHandler(sys.stdout)` on the root logger |
| **Filter** | `RequestIdFilter` adds `record.request_id` |
| **Formatter** | `JsonFormatter` (production) or a text format (local) |

### 10.3 Levels

| Level | Use for | Our examples |
| --- | --- | --- |
| `DEBUG` | Detailed diagnostics, normally off | (later: prompt contents in development) |
| `INFO` | Normal events | `request`, `chat_answered` |
| `WARNING` | Something expected but notable | `app_error` (order not found) |
| `ERROR` | Something failed and needs attention | `unhandled_error` |
| `CRITICAL` | The service can't continue | (rare) |

Setting the level to `INFO` shows INFO and above, hiding DEBUG.

### 10.4 A runnable example

```python
import logging
import sys

logger = logging.getLogger("shop.orders")

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
root = logging.getLogger()
root.addHandler(handler)
root.setLevel("INFO")

logger.debug("not shown: DEBUG is below INFO")
logger.info("order %s created", "A1")
logger.warning("order %s not found", "B2")
try:
    1 / 0
except ZeroDivisionError:
    logger.exception("bug while computing discount")
```

Output:

```
INFO shop.orders: order A1 created
WARNING shop.orders: order B2 not found
ERROR shop.orders: bug while computing discount
Traceback (most recent call last):
  File "ex_logging.py", line 16, in <module>
    1 / 0
    ~~^~~
ZeroDivisionError: division by zero
```

Points to notice:

1. The DEBUG line is hidden because the level is INFO.
2. `logger.info("order %s created", "A1")` uses **lazy formatting**: the string
   is only built if the line will actually be output.
3. `logger.exception(...)` logs at ERROR level **and attaches the stack trace**.
   Only use it inside an `except` block.
4. Handlers are attached to the **root** logger; named loggers pass their
   records up to it (**propagation**). That's why we configure logging once.

### 10.5 `getLogger(__name__)`

`__name__` is the module's import path, e.g.
`customer_support_ecommerce.core.errors`. Using it gives each module its own
logger name, so every log line shows **where** it came from. Loggers form a
hierarchy by dots (`customer_support_ecommerce` is the parent of
`customer_support_ecommerce.core.errors`).

### 10.6 Structured logging with `extra`

```python
logger.info("request", extra={"fields": {"status": 200, "latency_ms": 1.8}})
```

`extra` attaches attributes to the LogRecord. Our `JsonFormatter` merges the
`fields` dictionary into the JSON output:

```json
{"ts": "2026-12-29T14:22:17.243898+00:00", "level": "INFO", "logger": "customer_support_ecommerce.access", "msg": "request", "request_id": "edadf2279b2a486f9abbe5bc22dfcbc8", "method": "GET", "path": "/health", "status": 200, "latency_ms": 1.8}
```

Why JSON is covered in [Chapter 19](#19-observability-logs-request-ids-and-latency).

### 10.7 Common mistakes

| Mistake | Problem |
| --- | --- |
| Configuring logging in many modules | Duplicate or missing lines; configure once at startup |
| `logger.info(f"... {value}")` everywhere | Works, but builds strings even when the level hides them |
| `logger.error(str(e))` instead of `logger.exception(...)` | Loses the stack trace |
| Logging secrets (API keys, passwords) | Logs are widely readable; never log secrets |
| Every expected event at ERROR | Alert fatigue (Chapter 19) |

### Interview questions

**Q. What are loggers, handlers, filters and formatters?**

<details><summary>Model answer</summary>

A logger creates log records; handlers decide where records go; filters can drop
or enrich records; formatters turn records into text. Records propagate from
named loggers up to the root logger, where we attach one handler at startup.
</details>

**Q. What's the difference between `logger.error` and `logger.exception`?**

<details><summary>Model answer</summary>

Both log at ERROR level, but `logger.exception` also attaches the current
exception's stack trace. It should be called inside an `except` block.
</details>

---

## 11. The Python toolbox: everyday syntax and standard library

Small features we used throughout. All outputs below are real.

### 11.1 Syntax

```python
order_id, amount = "A1", 1250.5
print(f"Order {order_id} costs {amount:.2f} INR")

status = 404
code = "not_found" if status == 404 else "http_error"
print(code)

loc = ("query", "limit")
print(".".join(str(part) for part in loc))

calls = [("system prompt", "Hi")]
system, user = calls[0]
print(system, "|", user)

square = lambda n: n * n
print(square(5))
```

Output:

```
Order A1 costs 1250.50 INR
not_found
query.limit
system prompt | Hi
25
```

| Feature | Meaning | Used in |
| --- | --- | --- |
| **f-string** `f"...{x}..."` | Insert values into text; `:.2f` = 2 decimal places | Error and answer messages |
| **Conditional expression** `a if cond else b` | A one-line if/else that **produces a value** | Choosing the error `code` |
| **Generator expression** `(f(x) for x in items)` | Produces values one at a time, without building a list | Building `query.limit` |
| **`str.join`** | Joins strings with a separator | Same |
| **Tuple unpacking** `a, b = pair` | Assigns each item to a name | Tests: `system, user = llm.calls[0]` |
| **`lambda`** | A small anonymous function (one expression) | `dependency_overrides[...] = lambda: ...` |

### 11.2 `getattr` with a default

```python
class Record:
    pass


record = Record()
print(getattr(record, "fields", "no fields"))
record.fields = {"latency_ms": 12}
print(getattr(record, "fields", "no fields"))
```

Output:

```
no fields
{'latency_ms': 12}
```

`getattr(obj, "name", default)` reads an attribute if it exists, otherwise
returns the default instead of raising `AttributeError`. `JsonFormatter` uses it
because not every log record has `fields`.

### 11.3 String methods

```python
print("gateway-123".replace("-", "").isalnum(), "bad id;".replace("-", "").isalnum())
print(len("Where is my order?".split()))
```

Output:

```
True False
4
```

- `.replace("-", "")` removes hyphens; `.isalnum()` is True only if every
  character is a letter or digit. Together they validate request ids.
- `.split()` splits on whitespace; we used word counts as rough token counts.

### 11.4 Standard library modules we used

| Module | Function | Why |
| --- | --- | --- |
| `json` | `json.dumps(obj, default=str)` / `json.loads(text)` | Object ↔ JSON text. `default=str` converts unsupported values (dates, ids) instead of crashing |
| `uuid` | `uuid.uuid4().hex` | Random 32-character unique id (request ids) |
| `time` | `time.perf_counter()` | Precise clock for **measuring durations** (never jumps) |
| `datetime` | `datetime.now(UTC).isoformat()` | Timestamps in UTC, the standard for servers |
| `sys` | `sys.stdout`, `sys.executable` | Output stream; which Python is running |
| `functools` | `lru_cache`, `wraps` | Caching; writing decorators |
| `contextvars` | `ContextVar` | Per-request values |
| `typing` | `Literal`, `Annotated`, `Protocol`, `Any` | Type hints |
| `dataclasses` | `dataclass` | Data containers |

**`perf_counter()` vs `time.time()`:** `time.time()` follows the system clock,
which can be adjusted (time sync, daylight saving), so a duration could even be
negative. `perf_counter()` only moves forward: use it for durations, and
`datetime` for "what time is it".

**Why UTC for servers?** Servers, users and logs span time zones. Storing UTC
avoids ambiguity; convert to local time only for display.

---
# Part II: Libraries

## 12. Pydantic: data validation

### 12.1 Why?

Data from outside your program (a JSON request, a config file, an API
response) can be **missing**, the **wrong type**, **too long** or **malicious**.
Checking all of that by hand with `if` statements in every function is long,
repetitive and easy to get wrong.

Pydantic lets you **declare** what valid data looks like, as a class with type
hints, and does the checking for you.

### 12.2 What is it?

Pydantic is a data validation library. You define a **model** (a class
inheriting from `BaseModel`). When you create an instance, Pydantic:

1. **Validates** each field against its type and constraints.
2. **Converts** values where sensible (e.g. the string `"5"` to the int `5` in
   lax mode).
3. **Raises `ValidationError`** listing every problem if the data is invalid.

### 12.3 Our chat request, step by step

```python
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: str = Field(min_length=1, max_length=64)
    message: str = Field(min_length=1, max_length=4000)


print(ChatRequest(session_id="s1", message="  Where is my order?  "))
print(ChatRequest.model_validate({"session_id": "s1", "message": "Hi"}).model_dump())

for bad in [{"session_id": "s1", "message": "   "}, {"session_id": "s1"}, {"session_id": 5, "message": "Hi"}]:
    try:
        ChatRequest.model_validate(bad)
    except ValidationError as error:
        first = error.errors()[0]
        print(bad, "->", first["loc"], first["msg"])
```

Output:

```
session_id='s1' message='Where is my order?'
{'session_id': 's1', 'message': 'Hi'}
{'session_id': 's1', 'message': '   '} -> ('message',) String should have at least 1 character
{'session_id': 's1'} -> ('message',) Field required
{'session_id': 5, 'message': 'Hi'} -> ('session_id',) Input should be a valid string
```

Walk through each line:

1. **Stripping:** `str_strip_whitespace=True` removed the surrounding spaces
   before validation.
2. **Dict in, dict out:** `model_validate(dict)` builds a model from a
   dictionary (e.g. parsed JSON); `model_dump()` turns it back into a dictionary.
3. **Whitespace-only message:** stripped to `""`, then rejected by `min_length=1`.
4. **Missing field:** no default was given, so the field is required.
5. **Wrong type:** `5` is not a string; Pydantic's default mode does not turn
   numbers into strings.

`error.errors()` returns a list of dictionaries. The key ones:

| Key | Meaning | Example |
| --- | --- | --- |
| `loc` | **Location** of the error (path to the field) | `('message',)`; in FastAPI, `('body', 'message')` or `('query', 'limit')` |
| `msg` | Human-readable message | `Field required` |
| `type` | Machine-readable error type | `missing`, `string_too_short`, `literal_error` |

### 12.4 `Field(...)`: constraints and documentation

| Argument | Meaning |
| --- | --- |
| `default=...` | Default value (makes the field optional) |
| `min_length`, `max_length` | Length limits for strings and lists |
| `gt`, `ge`, `lt`, `le` | Number limits: greater than, greater or equal, less than, less or equal |
| `description=` | Shown in FastAPI's `/docs` |

### 12.5 `model_config`

`model_config = ConfigDict(...)` sets behaviour for the whole model, e.g.
`str_strip_whitespace=True`, or `extra="forbid"` to reject unknown fields.

### 12.6 Where validation happens in our project

```
JSON body ──▶ FastAPI ──▶ Pydantic validates ChatRequest ──▶ our route
                               │
                               └─ invalid ──▶ RequestValidationError ──▶ our handler ──▶ 422
```

Our code never sees invalid data. This is **"parse, don't validate"**: turn raw
input into a trusted, typed object once, at the boundary.

### 12.7 Pydantic vs dataclass vs dict

| | `dict` | `@dataclass` | Pydantic `BaseModel` |
| --- | --- | --- | --- |
| Known fields | No | Yes | Yes |
| Type checking by editor | No | Yes | Yes |
| Validation at runtime | No | No | **Yes** |
| JSON parsing/serialising | Manual | Manual | Built in |
| Best use | Quick, local | Internal data | **Boundaries**: API, config, external data |

### Interview questions

**Q. What does Pydantic do that a dataclass doesn't?**

<details><summary>Model answer</summary>

It validates and converts data at runtime against type hints and constraints,
raising a detailed `ValidationError`, and it parses from and serialises to
JSON/dicts. Dataclasses only generate boilerplate methods.
</details>

**Q. Why validate at the API boundary?**

<details><summary>Model answer</summary>

External input is untrusted. Validating once at the boundary means the rest of
the code works with guaranteed-valid, typed objects, avoiding repeated checks
and the bugs and attacks that come from malformed input.
</details>

---

## 13. Configuration with pydantic-settings

### 13.1 Why?

The same code must run on a laptop, in CI and in production, with different
settings (log level, environment, which LLM, API keys). Hard-coding them means
changing code to deploy, and secrets end up in Git.

**12-factor app principle:** store configuration in **environment variables**.

### 13.2 What is pydantic-settings?

An extension of Pydantic where a model's fields are filled **from environment
variables** (and optionally a `.env` file), with full validation.

```python
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed, validated configuration. Invalid values fail at startup."""

    model_config = SettingsConfigDict(env_file=".env", env_prefix="APP_", extra="ignore")

    app_name: str = "customer-support-copilot"
    env: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_json: bool = True
    llm_provider: Literal["fake", "anthropic", "huggingface"] = "fake"


@lru_cache
def get_settings() -> Settings:
    """Read the environment once and reuse the same Settings object."""
    return Settings()
```

### 13.3 How a value is chosen

For the field `env`, with `env_prefix="APP_"`:

1. An **argument** passed directly, e.g. `Settings(env="dev")`, wins.
2. Otherwise the **environment variable** `APP_ENV`.
3. Otherwise the **`.env` file** line `APP_ENV=...`.
4. Otherwise the **default** in the class (`"local"`).

Then the value is **validated**: `APP_ENV=production` fails because it isn't in
the `Literal`. Because `Settings()` runs when the app starts, the server refuses
to start and prints:

```
Input should be 'local', 'dev', 'staging' or 'prod'
```

That is **fail fast**: a broken config is caught in seconds at startup, not
hours later in production. Also note: `APP_LOG_JSON=false` (a string) is
converted to the boolean `False`.

| Option | Meaning |
| --- | --- |
| `env_prefix="APP_"` | Avoids clashes: many tools use a variable called `ENV` |
| `env_file=".env"` | Also read a local file (convenient for development) |
| `extra="ignore"` | Unknown variables in `.env` don't cause errors |
| Safe defaults | App and tests work with no setup |
| `@lru_cache` | Read and validate once; reuse the same object |

### 13.4 `.env` vs `.env.example`

| | `.env` | `.env.example` |
| --- | --- | --- |
| Contains | Real values, **secrets** (API keys) | Setting names with safe placeholder values |
| In Git? | **Never** (listed in `.gitignore`) | Yes |
| Purpose | Configure *your* machine | Document what to configure |

Why never commit `.env`: a key pushed to a public repository is found by
automated scanners within minutes and misused.

In production, variables come from the platform (Docker, Kubernetes) and
secrets from a **secret manager** (Azure Key Vault, AWS Secrets Manager).

### 13.5 Testing configuration

```python
def test_invalid_value_fails_fast(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)
```

`_env_file=None` stops the test reading the developer's personal `.env`, so the
result is the same on every machine (Chapter 18).

### Interview questions

**Q. How do you manage configuration and secrets in production?**

<details><summary>Model answer</summary>

Configuration comes from environment variables (12-factor), read into a typed
settings class that validates at startup. Secrets are injected at runtime from
a secret manager, never stored in code or Git; a `.env.example` documents the
required variables.
</details>

**Q. What does "fail fast" mean for configuration?**

<details><summary>Model answer</summary>

Invalid configuration is detected when the application starts and stops it
immediately with a clear error, instead of running with wrong settings and
failing unpredictably later.
</details>

---

## 14. FastAPI: building web APIs

### 14.1 Why FastAPI?

| Need | FastAPI gives |
| --- | --- |
| Async support for slow LLM calls | Built on async (ASGI) |
| Request validation | Pydantic models in function signatures |
| API documentation | Automatic OpenAPI docs at `/docs` |
| Testability | `TestClient`, dependency overrides |
| Speed of development | Type hints drive everything |

### 14.2 How the pieces fit

```
Uvicorn (ASGI server: handles network connections)
  └── FastAPI app
        ├── Middleware (runs around every request)
        ├── Exception handlers (turn errors into responses)
        └── Routers
              └── Route functions  ◀── dependencies (Depends) injected here
```

**ASGI** (Asynchronous Server Gateway Interface) is the standard between async
Python web apps and servers. Uvicorn is an ASGI server; FastAPI is an ASGI app.
Starlette is the toolkit FastAPI is built on (middleware and `TestClient` come
from it).

### 14.3 The application factory

```python
def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_json)

    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.add_middleware(RequestContextMiddleware)
    register_error_handlers(app)
    app.include_router(health.router)
    app.include_router(chat.router)
    return app


app = create_app()
```

**Why a factory?** Each call builds a **fresh** app, so tests don't share state
and can build apps with different settings. `main.py` is pure **wiring**.

Run with: `uv run uvicorn customer_support_ecommerce.main:app --reload`
(`module:variable`; `--reload` restarts on code changes, development only).

### 14.4 Routes and routers

```python
router = APIRouter(prefix="/v1", tags=["chat"])


@router.post("/chat")
async def chat(request: ChatRequest, service: ChatServiceDep) -> ChatResponse:
    return await service.answer(request)
```

What FastAPI does for this function:

1. Registers it for `POST /v1/chat` (prefix + path).
2. Reads the JSON body and validates it as `ChatRequest` (invalid → 422).
3. Resolves the dependency `service` (14.5).
4. Calls the function and validates/serialises the return value as
   `ChatResponse`.
5. Documents all of it in `/docs`.

A **router** groups related routes; `app.include_router(...)` adds them.
`tags` group endpoints in the docs.

### 14.5 Dependency injection with `Depends`

```python
SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_chat_service(settings: SettingsDep) -> ChatService:
    return ChatService(llm=build_llm_client(settings))


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
```

When a route has a parameter `service: ChatServiceDep`, FastAPI:

1. Sees it needs `get_chat_service`.
2. Sees that needs `settings: SettingsDep` → calls `get_settings()`.
3. Calls `get_chat_service(settings)` and passes the result to the route.

`Annotated[ChatService, Depends(...)]` says: the **type** is `ChatService`, and
**how to get one** is `Depends(get_chat_service)`. Defining it once keeps routes
short.

**In tests:** `app.dependency_overrides[get_chat_service] = lambda: ChatService(llm=FakeLLM())`
replaces the real dependency without touching the route.

### 14.6 Middleware

```python
class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # BEFORE the route runs: assign request id, start timer
        response = await call_next(request)   # run the route (and inner layers)
        # AFTER: add header, write access log
        return response
```

Middleware wraps **every** request like layers of an onion. Use it for
cross-cutting concerns: request ids, timing, access logs, catching bugs.

### 14.7 Exception handlers

```python
app.add_exception_handler(AppError, _handle_app_error)
app.add_exception_handler(RequestValidationError, _handle_validation_error)
app.add_exception_handler(StarletteHTTPException, _handle_http_error)
```

When a route raises one of these, FastAPI calls the matching handler, which
returns a `JSONResponse`. We handle **expected** errors here and **unexpected**
errors in the middleware, which still knows the request id (Chapter 17).

### 14.8 `/docs`

FastAPI generates an **OpenAPI** specification from your type hints and serves
an interactive page at `/docs` where you can send real requests. The raw
specification is at `/openapi.json`.

### Interview questions

**Q. How does dependency injection work in FastAPI, and why is it useful?**

<details><summary>Model answer</summary>

Routes declare what they need with `Depends`; FastAPI calls the provider
functions (resolving nested dependencies) and passes the results in. It keeps
routes thin, centralises object creation, and lets tests swap implementations
with `dependency_overrides`.
</details>

**Q. What is the difference between middleware and an exception handler?**

<details><summary>Model answer</summary>

Middleware runs around every request (before and after the route), suited to
cross-cutting concerns like ids, timing and logging. An exception handler runs
only when a specific exception type is raised and converts it into a response.
</details>

**Q. What are ASGI, Uvicorn and Starlette?**

<details><summary>Model answer</summary>

ASGI is the interface standard between async Python web apps and servers.
Uvicorn is an ASGI server that handles connections. Starlette is the ASGI
toolkit FastAPI is built on, providing routing, middleware and the test client.
</details>

---
# Part III: Engineering practices

## 15. Project setup and tooling

### 15.1 Why tooling matters

"It works on my machine" is one of the most expensive sentences in software.
Different Python versions, different package versions and forgotten setup steps
make code behave differently on each machine. Good tooling makes every
environment **identical and reproducible**.

### 15.2 Virtual environments

A **virtual environment** (`.venv/`) is a private folder containing a Python
interpreter and the packages for **one project**. Without it, every project
shares one global set of packages, and upgrading a library for project A can
break project B.

**Environment drift** is when code runs under a different Python or package set
than you think. We hit it: tests ran with a global Python 3.10 instead of the
project's 3.12 and failed with `ModuleNotFoundError`. The clue was `Python310`
in the traceback paths.

Check which Python is running:

```powershell
uv run python -c "import sys; print(sys.executable)"
```

Expected: a path ending in `.venv\Scripts\python.exe`.

### 15.3 uv, `pyproject.toml` and `uv.lock`

| File / tool | Role |
| --- | --- |
| `uv` | Creates the venv, installs packages, runs commands inside the venv |
| `pyproject.toml` | Declares the project and its **direct** dependencies with version ranges (`fastapi>=0.12`) |
| `uv.lock` | Records the **exact** version of every package, including indirect ones |
| `.python-version` | Pins the Python version (3.12) |

**Why a lock file?** `pyproject.toml` says "FastAPI 0.12 or newer". Without a
lock, your laptop might install one version today and CI another next month.
The lock file guarantees the same versions everywhere: a **reproducible build**.

| Command | What it does |
| --- | --- |
| `uv add <pkg>` | Add an app dependency (updates pyproject, lock and venv) |
| `uv add --dev <pkg>` | Add a development-only tool (tests, linters) |
| `uv remove <pkg>` | Remove a package |
| `uv sync` | Make the venv match the lock file exactly |
| `uv run <cmd>` | Run a command inside the project's venv |

**App vs dev dependencies:** production images install only what the app needs
to run. Keeping test tools out makes images smaller, faster to build and safer
(fewer packages that could have vulnerabilities).

**Why `uv run` and not `pytest` directly?** `uv run` always uses the project's
venv, synced with the lock. A bare `pytest` uses whatever Windows finds first on
the PATH.

### 15.4 Ruff: linting and formatting

- A **linter** finds likely bugs and style problems (unused imports, undefined
  names, wrong import order).
- A **formatter** rewrites code into one consistent style, so reviews focus on
  logic, not spacing.

```powershell
uv run ruff check --fix .   # lint and auto-fix what's safe
uv run ruff format .        # format
```

### 15.5 Git essentials

| Concept | Meaning |
| --- | --- |
| Repository | The project's full history |
| Commit | A saved snapshot with a message |
| `git status` | What changed and what will be committed |
| `.gitignore` | Files Git must never track (`.venv/`, caches, `.env`) |
| Push | Upload commits to GitHub |

**Conventional Commits** prefix messages with the type of change:

| Prefix | For |
| --- | --- |
| `feat:` | New feature |
| `fix:` | Bug fix |
| `test:` | Tests only |
| `docs:` | Documentation only |
| `refactor:` | Code change without behaviour change |
| `chore:` | Setup, tooling, dependencies |

A clean history makes changes easy to review and can generate changelogs
automatically.

### 15.6 Editor hygiene

- Select the project interpreter: **Ctrl+Shift+P → Python: Select Interpreter → `.venv`**.
- Turn on **File → Auto Save**. Python only sees what's saved; an unsaved file
  caused `ImportError: cannot import name 'ChatServiceDep'` in our project.

### Interview questions

**Q. Why commit a lock file?**

<details><summary>Model answer</summary>

It pins exact versions of all dependencies, including transitive ones, so local,
CI and production install identical packages. Builds become reproducible and
upgrades become deliberate, reviewable changes.
</details>

**Q. What is environment drift and how do you prevent it?**

<details><summary>Model answer</summary>

Code running under a different interpreter or package set than intended. Prevent
it with per-project virtual environments, a pinned Python version, a lock file,
and running tools through the project manager (`uv run`).
</details>

---

## 16. HTTP and API fundamentals

### 16.1 Request and response

Every API interaction is a **request** from a client and a **response** from the
server.

```
REQUEST                                   RESPONSE
POST /v1/chat HTTP/1.1                    HTTP/1.1 200 OK
Content-Type: application/json            Content-Type: application/json
X-Request-ID: gateway-123                 X-Request-ID: gateway-123

{"session_id": "s1",                      {"session_id": "s1",
 "message": "Where is my order?"}          "answer": "...", "model": "fake-llm", ...}
 ▲ method, path, headers, body             ▲ status code, headers, body
```

### 16.2 Methods

| Method | Meaning | Has a body? | Our use |
| --- | --- | --- | --- |
| `GET` | Read something | No | `/health`, `/ready` |
| `POST` | Send data / trigger an action | Yes | `/v1/chat` |
| `PUT` / `PATCH` | Replace / partly update | Yes | (later) |
| `DELETE` | Remove | Usually no | (later) |

Data sent with `GET` goes in the **query string**: `/items?limit=10`.

### 16.3 Status codes

| Code | Name | Meaning | When we return it |
| --- | --- | --- | --- |
| **200** | OK | Success | Normal answers |
| **404** | Not Found | Resource or URL doesn't exist | Unknown route, `NotFoundError` |
| **405** | Method Not Allowed | Wrong method for this URL | `GET /v1/chat` |
| **422** | Unprocessable Content | Well-formed JSON, but invalid data | Empty or oversized message |
| **500** | Internal Server Error | A bug on the server | Unhandled exception |
| **503** | Service Unavailable | A dependency is down | LLM provider unavailable |

The first digit gives the family: **2xx** success, **4xx** the client's fault
(fix the request), **5xx** the server's fault (retrying later may help).

**400 vs 422:** 400 usually means the request couldn't be read at all (broken
JSON); 422 means it was read but the content fails validation. FastAPI uses 422
for validation errors.

### 16.4 Headers

Key–value metadata on requests and responses: `Content-Type`
(`application/json`), `Authorization` (later), and custom ones like
`X-Request-ID`. The `X-` prefix is a historical convention for non-standard
headers.

### 16.5 API versioning

Clients (mobile apps, other teams) depend on the exact shape of your API. If you
rename a field, they break. Putting the version in the path (`/v1/chat`) lets
you publish a breaking change as `/v2/chat` while `/v1` keeps working until
clients migrate.

### 16.6 A consistent error contract

Every error we return looks the same:

```json
{"error": {"code": "not_found", "message": "Order A123 not found.", "request_id": "edadf227..."}}
```

| Field | For |
| --- | --- |
| `code` | Machines: stable, clients branch on it (`if code == "not_found"`) |
| `message` | Humans: can be reworded or translated without breaking clients |
| `request_id` | Support: find the exact logs |

### Interview questions

**Q. What is the difference between 4xx and 5xx status codes?**

<details><summary>Model answer</summary>

4xx means the client made an error (bad input, missing resource, not
authorised) and should change the request. 5xx means the server failed (bug or
unavailable dependency); the request may succeed if retried later.
</details>

**Q. Why version an API?**

<details><summary>Model answer</summary>

Clients depend on the API's contract. Versioning lets you release breaking
changes under a new version while existing clients keep using the old one until
they migrate.
</details>

---

## 17. Software architecture and design principles

### 17.1 Layered architecture

```
┌──────────────────────┐
│ ROUTE (api/routes)    │  HTTP only: validate input, call the service
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ SERVICE (services)    │  Business logic: prompts, LLM calls, timing, logging
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ LLMClient (interface) │  Fake now; Anthropic / Hugging Face later
└──────────────────────┘
Cross-cutting (used by all layers): core/config, core/logging, core/errors
```

Each layer depends only on the layer below. The route doesn't know about LLMs;
the service doesn't know which LLM it uses.

### 17.2 Separation of concerns and thin routes

**Separation of concerns:** each part of the code has **one job**.

Imagine the LLM logic lived inside the route. In a later phase, an
**evaluation script** must run 200 test questions through the chatbot. It would
have to start a web server and send HTTP requests, or copy the logic. Copies
drift apart, and then you evaluate different code from what runs in production.

With the logic in `ChatService`, the script calls `await service.answer(request)`
directly. The same service will serve the MCP server and background workers.

### 17.3 Dependency injection

**Dependency injection (DI):** an object **receives** the things it needs
instead of creating them itself.

```python
class ChatService:
    def __init__(self, llm: LLMClient) -> None:   # injected
        self._llm = llm
```

| Without DI | With DI |
| --- | --- |
| `self._llm = AnthropicLLM()` inside the class | `ChatService(llm=...)` from outside |
| Tests call the real paid API | Tests pass a fake: no cost, no network, no key in CI |
| Can't simulate an outage | `DownLLM` simulates one on demand |
| Switching provider = editing the class | Switching = passing a different object |

### 17.4 Design principles used

| Principle | Meaning | In our project |
| --- | --- | --- |
| **Dependency Inversion** (SOLID "D") | Depend on abstractions, not concrete classes | `ChatService` → `LLMClient` Protocol |
| **Single Responsibility** (SOLID "S") | A module/class has one reason to change | `config.py`, `logging.py`, `errors.py` |
| **Single source of truth** | Define something in exactly one place | `error_body()` defines the error shape |
| **Fail fast** | Detect problems as early as possible | Settings validated at startup |
| **Safe defaults** | Works securely with no configuration | `fake` LLM, `local` env |
| **Convention over configuration** | Follow standard layouts and names | src layout, `/health`, `X-Request-ID` |

### 17.5 Design patterns used

| Pattern | What it is | Where |
| --- | --- | --- |
| **Application factory** | A function builds the app | `create_app()` |
| **Factory** | One function decides which class to create, from config | `build_llm_client(settings)` |
| **Dependency injection** | Objects receive their dependencies | `ChatService(llm=...)`, `Depends` |
| **Middleware / chain of responsibility** | Layers that each handle part of a request | `RequestContextMiddleware` |
| **Template method** | Parent defines when, child defines what | `JsonFormatter.format()` |
| **Adapter** (coming in Phase 1) | Wrap a vendor SDK behind our interface | `AnthropicLLM` |

### 17.6 The 12-factor app (the parts we applied)

The 12-factor methodology is a widely used checklist for cloud services. So far:

| Factor | Our implementation |
| --- | --- |
| Codebase | One repo in Git |
| Dependencies | Declared in `pyproject.toml`, locked in `uv.lock` |
| Config | Environment variables via `Settings` |
| Logs | Written to stdout as an event stream (JSON) |
| Dev/prod parity | Same code and locked dependencies everywhere |

### 17.7 Expected vs unexpected errors: where each is handled

```
Request
  ▼
RequestContextMiddleware ── catches UNEXPECTED errors (bugs):
  │                          log stack trace → generic 500 with request id
  ▼
Exception handlers ──────── EXPECTED errors:
  │                          AppError → 404/503, validation → 422, unknown route → 404
  ▼
Route → Service → LLM
```

Bugs are caught in the middleware because it still knows the request id. A
FastAPI handler for `Exception` runs in Starlette's outermost layer, after our
middleware has cleared the id.

### Interview questions

**Q. Why keep routes thin?**

<details><summary>Model answer</summary>

Separation of concerns: routes only translate HTTP. Business logic in services
can be reused by other entry points (evaluation scripts, MCP servers, workers)
and tested without HTTP, with no duplicated code that could drift apart.
</details>

**Q. What is dependency injection and why use it?**

<details><summary>Model answer</summary>

Passing an object's dependencies in from outside instead of creating them
inside. It makes code testable (inject fakes), flexible (swap implementations
via configuration) and loosely coupled.
</details>

**Q. What is the factory pattern? Give an example.**

<details><summary>Model answer</summary>

A function or class that decides which concrete class to create, hiding that
decision from callers. `build_llm_client(settings)` returns a `FakeLLM` or a
real provider based on configuration; callers just receive an `LLMClient`.
</details>

---

## 18. Testing

### 18.1 Why automated tests?

Without tests, every change means clicking through the app by hand, and you
still miss things. Automated tests check behaviour in seconds, every time, on
every machine and in CI. They let you change code **confidently**.

### 18.2 Anatomy of a test: Arrange, Act, Assert

```python
def test_health_returns_ok() -> None:
    client = TestClient(create_app())          # Arrange: set up

    response = client.get("/health")           # Act: do one thing

    assert response.status_code == 200         # Assert: check the result
    assert response.json() == {"status": "ok"}
```

- pytest finds files named `test_*.py` and functions named `test_*`.
- A failing `assert` fails the test, and pytest shows both values.
- Name tests after the **behaviour** they check: `test_empty_message_is_rejected`.

### 18.3 Types of tests

| Type | Tests | Speed | Our examples |
| --- | --- | --- | --- |
| **Unit** | One function/class directly | Fastest | `test_logging.py`, `test_llm_factory.py`, `test_config.py` |
| **API / integration** | The app through HTTP (in memory) | Fast | `test_chat.py`, `test_errors.py`, `test_health.py` |
| **End-to-end** | The deployed system, real dependencies | Slow | (later) |

The **test pyramid**: many unit tests, fewer integration tests, few end-to-end.

### 18.4 `TestClient`

`TestClient(app)` calls the app **in memory**: no server, no network, no port.
Requests look like real HTTP calls: `client.get(...)`,
`client.post(url, json={...})`, `client.get(url, params={"limit": "abc"})`.

### 18.5 pytest tools

| Tool | What it does | Example |
| --- | --- | --- |
| `assert` | Check a condition | `assert body["model"] == "fake-llm"` |
| `pytest.raises(X)` | Assert that an error **is** raised | `with pytest.raises(ValidationError): ...` |
| `monkeypatch.setenv / delenv` | Change environment variables for one test, auto-restored | `monkeypatch.setenv("APP_ENV", "prod")` |
| `-q` / `-v` | Quiet / verbose (lists every test name) | `uv run pytest -v` |

### 18.6 Test doubles

A **test double** stands in for a real dependency, like a stunt double.

| Kind | Behaviour | Our example |
| --- | --- | --- |
| **Fake** | A working, simplified implementation | `FakeLLM` returns a canned answer |
| **Stub** | Returns fixed values | (similar to fake) |
| **Spy** | Records how it was called, for later checks | `RecordingLLM.calls` |
| **Failing fake** | Always raises, to simulate failures | `DownLLM` raises `LLMUnavailableError` |
| **Mock** | Pre-programmed expectations, verified automatically | (`unittest.mock`, later) |

The spy lets us check what went **into** the LLM (the system prompt and the
user's message), not just what came out.

### 18.7 Swapping dependencies in FastAPI tests

```python
def _app_with_llm(llm):
    app = create_app()
    app.dependency_overrides[get_chat_service] = lambda: ChatService(llm=llm)
    return app
```

The route code is unchanged; only what it receives differs.

### 18.8 Testing infrastructure with test-only routes

To test error handling before any real endpoint fails, add routes **inside the
test** that fail on purpose (`raise NotFoundError(...)`,
`raise RuntimeError("database password is hunter2")`).

### 18.9 Deterministic tests

A test must give the **same result every time, everywhere**. Sources of
non-determinism we removed:

| Source | Fix |
| --- | --- |
| Real LLM (different answers each time) | `FakeLLM` |
| Developer's personal `.env` | `Settings(_env_file=None)` |
| Machine-specific values | Assert only stable fields (e.g. `status`, not `env`) |

**Flaky tests** (randomly failing) destroy trust: people start ignoring
failures.

### 18.10 Boundary-value testing

Bugs hide at the edges of limits. For `min_length=1, max_length=4000` test:
`""`, `"   "` (whitespace only), a normal message, and 4001 characters.

### 18.11 Security tests

```python
assert "hunter2" not in response.text   # internals never leak
```

A test can prove a security property, and keep proving it after every change.

### 18.12 Check the count

`uv run pytest -v` lists every test. "4 passed" when 5 were expected means a
test was never written: it passes silently. Always check the number.

### 18.13 Fixtures and `conftest.py`

**Why?** Many tests need the same setup (settings, a client, test data) and the
same cleanup. Copying it into every test is repetitive, and forgetting it in one
test causes subtle bugs.

**The bug that taught us this.** Four chat tests failed with 503 on the
developer's laptop. The captured log said:

```
"code": "llm_unavailable", "detail": "LLM provider 'anthropic' is not available yet."
```

The developer's `.env` still had `APP_LLM_PROVIDER=anthropic` from an
experiment, and app-level tests read `.env`. The tests would pass in CI (no
`.env` there) but fail locally: **non-deterministic**.

**What is a fixture?** A function marked `@pytest.fixture` that prepares
something for tests and (optionally) cleans up afterwards. Tests receive
fixtures by naming them as parameters, or automatically with `autouse=True`.

**The fix**, in `tests/conftest.py`:

```python
"""Shared test setup, applied to every test automatically."""

from collections.abc import Iterator

import pytest

from customer_support_ecommerce.core.config import get_settings


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Give every test the same safe settings, whatever is in the developer's .env."""
    monkeypatch.setenv("APP_ENV", "local")
    monkeypatch.setenv("APP_LLM_PROVIDER", "fake")
    monkeypatch.setenv("APP_LOG_LEVEL", "INFO")
    monkeypatch.setenv("APP_LOG_JSON", "false")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

How it works, step by step:

1. pytest loads `conftest.py` automatically; fixtures defined there are
   available to every test in the folder.
2. `autouse=True` runs the fixture for **every** test without being requested.
3. Before the test (code before `yield`): set every `APP_*` variable. In
   pydantic-settings, **environment variables take priority over `.env`**, so
   the developer's file is overridden.
4. `get_settings.cache_clear()`: `get_settings` is cached with `@lru_cache`;
   without clearing, the first test's settings would leak into all others.
5. `yield` hands control to the test.
6. After the test (code after `yield`): clear the cache again. This
   **teardown** runs even if the test fails. `monkeypatch` restores the
   variables automatically.

**Proof it works:** leave `APP_LLM_PROVIDER=anthropic` in `.env` and run
`uv run pytest -q` → all tests pass.

| Fixture feature | Meaning |
| --- | --- |
| `@pytest.fixture` | Declares a fixture |
| Parameter name | A test asks for a fixture by naming it (`def test_x(client): ...`) |
| `autouse=True` | Applied to every test automatically |
| `yield` | Splits setup (before) and teardown (after) |
| `conftest.py` | Shared fixtures for a folder and its sub-folders |
| Built-in fixtures | pytest provides some, like `monkeypatch`, `tmp_path`, `capsys` |

**Lesson:** a test must control **all** its inputs. A good check is to run the
suite with a deliberately "bad" local configuration.

### Interview questions

**Q. What are test doubles? Give examples.**

<details><summary>Model answer</summary>

Objects that replace real dependencies in tests: fakes (simplified working
implementations), stubs (fixed returns), spies (record calls) and mocks
(verified expectations). We use a fake LLM, a spy that records the prompt sent,
and a failing fake that simulates a provider outage.
</details>

**Q. Why must tests be deterministic, and how do you test code that calls an LLM?**

<details><summary>Model answer</summary>

Non-deterministic tests fail randomly and lose the team's trust. LLM output
varies, so unit and API tests inject a deterministic fake through the
interface; real-model quality is measured separately with evaluation sets.
</details>

**Q. What is a pytest fixture, and what does `yield` do in one?**

<details><summary>Model answer</summary>

A reusable piece of test setup that pytest injects into tests by name (or into
every test with `autouse=True`). Code before `yield` runs before the test
(setup) and code after it runs afterwards (teardown), even if the test fails.
Shared fixtures live in `conftest.py`.
</details>

**Q. Unit test vs integration test?**

<details><summary>Model answer</summary>

A unit test checks one function or class in isolation; an integration test
checks several parts working together (e.g. the app through HTTP with
middleware, validation and handlers). Unit tests are faster and pinpoint
failures; integration tests catch wiring problems.
</details>

---
## 19. Observability: logs, request ids and latency

### 19.1 Why?

In production you can't attach a debugger. When a customer says "my chat failed
at 7:32 PM", the logs are your only evidence. **Observability** is the ability
to understand what a running system is doing from the data it emits.

The three pillars:

| Pillar | Question it answers | Our status |
| --- | --- | --- |
| **Logs** | What happened, in detail? | JSON logs with request ids (done) |
| **Metrics** | How much, how fast, how often? (counts, percentiles) | Latency and tokens logged; dashboards later |
| **Traces** | Where did the time go across services? | Request id now; OpenTelemetry later |

### 19.2 Structured (JSON) logs

Compare finding "all slow chat requests":

```
Plain text:  2026-12-29 19:34:13 INFO access request GET /v1/chat 200 2350ms
             → needs a fragile regex; breaks when someone rewords the message

JSON:        {"msg": "request", "path": "/v1/chat", "status": 200, "latency_ms": 2350, ...}
             → query: path = "/v1/chat" AND latency_ms > 2000
```

Each value is a **named field**, so log platforms (Azure Monitor, Datadog,
Grafana Loki, ELK) can filter, aggregate, chart and alert on it.

### 19.3 Request ids

```
Request ─▶ Middleware: assign id "3f9c1a7e", start timer
              │
              ├─▶ your code logs ─▶ {"msg": "chat_answered", "request_id": "3f9c1a7e", ...}
              │
              ◀─ response + header X-Request-ID: 3f9c1a7e
           Middleware logs: {"msg": "request", "status": 200, "latency_ms": 1.4,
                             "request_id": "3f9c1a7e"}
```

- Every log line for a request shares one id, so you can pull the full story of
  one request out of millions of lines.
- The id is returned in the `X-Request-ID` header and in error bodies, so a
  customer or frontend can report it.
- If a gateway already sent an id, we **reuse** it (if safe), so one id follows
  the request across services: the basis of **distributed tracing**.

### 19.4 Measuring latency

```python
start = time.perf_counter()
response = await call_next(request)
latency_ms = round((time.perf_counter() - start) * 1000, 1)
```

Latency is usually reported as **percentiles**: p50 (median), p95, p99. The
average hides slow outliers, while p95 says "95% of requests were faster than
this". For LLM apps, latency and cost per request are the two numbers everyone
watches.

### 19.5 Log levels and alerting

Teams configure **alerts** on ERROR logs (page the on-call engineer). So:

| Event | Level | Stack trace? | Alert? |
| --- | --- | --- | --- |
| Normal request | INFO | No | No |
| Order not found (expected) | WARNING | No | No |
| Bug | ERROR (`logger.exception`) | Yes | Yes |

Logging normal events as errors causes **alert fatigue**: engineers get paged
constantly, start ignoring alerts, and miss the real incident.

### 19.6 Liveness vs readiness

| Endpoint | Question | If it fails, the orchestrator... |
| --- | --- | --- |
| `/health` (liveness) | Is the process alive? | Restarts the container |
| `/ready` (readiness) | Can it serve traffic now? (later: DB, LLM reachable) | Stops routing traffic to it, without restarting |

Why separate: if the LLM provider is down, restarting your container won't fix
it, but you want traffic sent elsewhere.

### Interview questions

**Q. Why structured JSON logs instead of plain text?**

<details><summary>Model answer</summary>

Each value is a named field, so logs are queryable: filter by request id,
status or latency, aggregate and alert. Plain text requires fragile regex
parsing that breaks when messages change.
</details>

**Q. How would you debug one customer's failed request?**

<details><summary>Model answer</summary>

Get the request id from the response header or error body (or use the time
window), search the logs for that id, and read every line for that request in
order: path, status, latency, model and prompt version, and any error with its
stack trace.
</details>

**Q. Liveness vs readiness probes?**

<details><summary>Model answer</summary>

Liveness checks the process is alive; failure triggers a restart. Readiness
checks it can serve traffic (dependencies available); failure removes it from
the load balancer without restarting.
</details>

---

## 20. Security fundamentals

### 20.1 The core rule: anything from outside is untrusted

Headers, request bodies, query parameters, uploaded files, and later, text that
the LLM reads from documents or websites: all of it can be malicious. Validate
it before you trust it.

### 20.2 Secrets management

| Do | Don't |
| --- | --- |
| Read secrets from environment variables / a secret manager | Hard-code API keys |
| Keep `.env` in `.gitignore` | Commit `.env` |
| Document variables in `.env.example` with placeholder values | Put real values in examples |
| Rotate a key immediately if it leaks | Assume a deleted commit removes it (history keeps it) |

### 20.3 Log injection

If we logged any incoming `X-Request-ID`, an attacker could send:

- a value with a newline, creating a **fake log line** to hide an attack or
  mislead investigators;
- a 10 MB value, copied into every log line, filling disks and log bills.

Our defence:

```python
def _clean_request_id(value: str | None) -> str:
    if value and len(value) <= MAX_REQUEST_ID_LENGTH and value.replace("-", "").isalnum():
        return value
    return uuid.uuid4().hex
```

Only short ids with letters, digits and hyphens are reused; anything else is
replaced.

### 20.4 Never leak internals

Exception messages and stack traces can contain passwords, SQL queries, file
paths and library versions, which give an attacker a map of your system.

| Who | Sees |
| --- | --- |
| Client | `{"error": {"code": "internal_error", "message": "Something went wrong. Please try again.", "request_id": "..."}}` |
| Your team (logs) | Full stack trace, linked by the same request id |

Our test proves it: an exception containing `hunter2` never appears in the
response.

### 20.5 Input limits and denial of wallet

LLMs charge **per token**. Without input limits, an attacker (or a bug) can
send huge inputs in every request and run up a large bill: a **denial of
wallet** attack. Limits also protect latency for other users and reduce room
for hidden prompt-injection text.

Our `max_length=4000` on `message` is **our own guardrail**, not a model limit
(modern models accept very long inputs).

### 20.6 Defence in depth

No single control is enough. We layer them: validation at the boundary,
safe error messages, cleaned headers, secrets outside code. Later phases add
prompt-injection detection, PII masking, output checks, authentication and rate
limiting.

### Interview questions

**Q. Why return a generic message for 500 errors?**

<details><summary>Model answer</summary>

Exception messages and stack traces can leak secrets and internals that help
attackers. The client gets a generic message plus a request id; full details go
to the logs, which only the team can read.
</details>

**Q. What is log injection and how do you prevent it?**

<details><summary>Model answer</summary>

Inserting crafted input into logs, for example with newlines to forge entries or
huge values to flood storage. Prevent it by validating or sanitising untrusted
values (length, allowed characters) before logging them, and by using structured
logging that escapes values.
</details>

**Q. What is denial of wallet?**

<details><summary>Model answer</summary>

An attack on pay-per-use services where the attacker drives up costs (for LLMs,
by sending huge or numerous requests) rather than taking the service down.
Defences include input limits, rate limits, quotas and cost monitoring.
</details>

---

## 21. AI engineering fundamentals

### 21.1 What makes LLM applications different?

| Traditional code | LLM applications |
| --- | --- |
| Same input → same output | Same input can give different outputs |
| Behaviour defined by code | Behaviour defined by code **+ prompt + model** |
| Cost per request ≈ fixed | Cost per request depends on **tokens** |
| Errors are exceptions | "Errors" can be confident wrong answers (hallucinations) |
| Tests check exact outputs | Quality must be **evaluated** statistically |

This table explains most of the design choices in our project.

### 21.2 Provider-agnostic LLM interface

```python
class LLMClient(Protocol):
    async def generate(self, system: str, user: str) -> LLMResult: ...
```

Business code depends on this interface, so we can:

- test with deterministic fakes;
- switch between Claude and open models with one setting;
- later add **fallbacks** (provider down → use another) and **routing** (simple
  questions → cheaper model).

### 21.3 Tokens and cost

A **token** is a chunk of text a model processes, roughly 3–4 characters of
English on average. Providers charge separately for input and output tokens:

```
cost per request = input_tokens × input_price + output_tokens × output_price
```

Worked example (illustrative prices):

```
System prompt + user message = 250 input tokens
Answer                       = 150 output tokens
Input price  = $3  per million tokens  → 250 × 3 / 1,000,000  = $0.00075
Output price = $15 per million tokens  → 150 × 15 / 1,000,000 = $0.00225
Cost per request                                              = $0.0030
At 100,000 requests per day                                   = $300 per day
```

That's why we log `input_tokens` and `output_tokens` for every call.

### 21.4 System prompts

The **system prompt** sets the assistant's role, tone and rules; the **user
message** is the customer's text. Ours includes first safety rules: admit when
you don't know, offer a human, never invent orders or policies (a first defence
against **hallucination**).

### 21.5 Prompt versioning and model metadata

An LLM's answer depends on the **prompt and the model** as much as on the code.
If answers get worse on Tuesday and someone changed the prompt on Monday, you
need to know. So every response and log line carries `prompt_version` and
`model`:

- **Debug:** trace bad answers to a specific change and roll back.
- **Evaluate:** compare versions with scores (later phase).
- **Cost:** attribute spend per model.
- **Audit:** know exactly what produced any disputed answer.

### 21.6 Testing LLM applications

| Layer | How it's tested |
| --- | --- |
| Plumbing (API, validation, errors) | Deterministic fakes, regular tests |
| Prompt and model quality | **Evaluation**: a test set of questions scored automatically (later phase) |
| Safety | Guardrail tests and red-teaming (later phase) |

### 21.7 Guardrails so far

| Guardrail | Protects against |
| --- | --- |
| Message length limit (4,000 chars) | Cost abuse, latency, hidden injection text |
| Whitespace/empty rejection | Wasted calls |
| Safety rules in the system prompt | Invented facts, missing human handoff |
| Generic 500 errors | Leaking internals |

### Interview questions

**Q. How is building with LLMs different from traditional software?**

<details><summary>Model answer</summary>

Outputs are non-deterministic and depend on the prompt and model as well as the
code; cost scales with tokens; failures include confident wrong answers, not
just exceptions. So you need provider abstraction, prompt and model versioning,
token and cost tracking, guardrails, and statistical evaluation in addition to
normal tests.
</details>

**Q. Why return `prompt_version` and `model` with every answer?**

<details><summary>Model answer</summary>

Because they determine the answer as much as the code. Recording them lets you
trace bad answers to a specific change, compare versions in evaluation, track
cost per model and audit any response.
</details>

**Q. How do you estimate the cost of an LLM feature?**

<details><summary>Model answer</summary>

Measure average input and output tokens per request, multiply by each token
price, then by expected request volume. Log real token counts per call to
monitor actual spend.
</details>

---

## 22. Containers with Docker

### 22.1 Why?

The app runs on your laptop because it has Python 3.12, uv, the right packages
and your settings. A server or a colleague's laptop has none of that, and even
small differences (Python version, OS libraries, package versions) change
behaviour: the classic **"it works on my machine"**.

Docker packages the application **together with** its Python, dependencies and
operating-system files into one unit that runs the same everywhere: your
laptop, CI, any cloud.

### 22.2 The core concepts

```
Dockerfile ──docker build──▶ IMAGE ──docker run──▶ CONTAINER (running app)
(recipe)                     (packaged app,          (a running instance;
                              read-only template)     you can run many)
                                  │
                                  └──docker push──▶ REGISTRY (Docker Hub, Azure ACR)
                                                    servers pull images from here
```

| Term | Meaning | Analogy |
| --- | --- | --- |
| **Dockerfile** | Instructions to build an image | A recipe |
| **Image** | Read-only package: OS files + Python + app + dependencies | A class, or a cake mould |
| **Container** | A running, isolated instance of an image | An object, or a cake |
| **Layer** | The cached result of one Dockerfile instruction | Saved progress |
| **Registry** | Storage for images that servers pull from | GitHub, for images |
| **Build context** | The folder sent to Docker when building | The ingredients on the table |

### 22.3 Containers vs virtual machines

| | Virtual machine | Container |
| --- | --- | --- |
| What's virtualised | Hardware; runs a full guest OS | Processes and filesystem; shares the host kernel |
| Size | Gigabytes | Tens to hundreds of megabytes |
| Start time | Minutes | Seconds |
| Isolation | Stronger | Good, but weaker than a VM |
| Typical use | Whole servers, different OSes | Packaging and running applications |

### 22.4 `.dockerignore`

Lists files that must never be sent to the build (like `.gitignore` for Docker):

```
.venv
.env
.git
__pycache__
*.pyc
.pytest_cache
.ruff_cache
.mypy_cache
tests
docs
.vscode
```

**Why `.env` above all:** images are pushed to registries and shared. A secret
inside an image is readable by anyone who can pull it. Settings are injected at
**run time** instead (22.8).

### 22.5 Our Dockerfile, instruction by instruction

```dockerfile
# ---------- Stage 1: builder (has uv, builds the virtual environment) ----------
FROM python:3.12-slim AS builder

# Copy the uv binary from its official image
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

# 1) Dependencies only: this layer is cached until pyproject.toml or uv.lock change
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

# 2) Then our code: changes often, so it comes last
COPY src ./src
RUN uv sync --frozen --no-dev --no-editable


# ---------- Stage 2: runtime (small, no build tools, non-root) ----------
FROM python:3.12-slim AS runtime

RUN groupadd --system app && useradd --system --gid app --create-home app

WORKDIR /app
COPY --from=builder --chown=app:app /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    APP_ENV=prod \
    APP_LOG_JSON=true

USER app
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]

CMD ["uvicorn", "customer_support_ecommerce.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
```

| Instruction | Meaning | Why |
| --- | --- | --- |
| `FROM image AS name` | Start a stage from a base image | `python:3.12-slim`: official, minimal, matches our Python |
| `COPY --from=<image> /uv /bin/uv` | Copy a file out of another image | Get uv without installing it |
| `WORKDIR /app` | Set the working directory | Predictable paths |
| `ENV KEY=value` | Set environment variables | Configure uv, Python and app defaults |
| `COPY src dest` | Copy files from the build context | Bring in lock files, then code |
| `RUN command` | Run a command during the build | Install dependencies |
| `uv sync --frozen` | Install exactly what `uv.lock` says | Reproducible builds |
| `--no-dev` | Skip test/lint tools | Smaller, safer image |
| `--no-install-project` | Dependencies only, not our package yet | Enables layer caching (22.6) |
| `--no-editable` | Install our package as a normal copy | Runtime needs only `.venv`, not `src/` |
| `USER app` | Run as an unprivileged user | Least privilege (22.7) |
| `PYTHONUNBUFFERED=1` | Don't buffer output | Logs appear immediately and aren't lost on a crash |
| `EXPOSE 8000` | Document the listening port | Informational; `-p` publishes it |
| `HEALTHCHECK` | Command Docker runs periodically | Liveness: mark the container healthy/unhealthy |
| `CMD [...]` | The process the container runs | Start Uvicorn |

### 22.6 Layer caching: the order of instructions matters

Docker caches each instruction's result. It reuses a cached layer only if that
instruction **and every instruction before it** are unchanged.

Change one line in `chat.py` and rebuild:

```
COPY pyproject.toml uv.lock README.md   ✓ unchanged → CACHED
RUN uv sync ... --no-install-project     ✓ CACHED  (the slow step: downloading packages)
COPY src ./src                           ✗ changed → rebuild from here on
RUN uv sync ... --no-editable            rebuilds  (fast: only our package)
```

If `src/` were copied first, every code change would invalidate the cache and
re-download every dependency: minutes instead of seconds, on every build.
**Rule: order instructions from least to most frequently changed.**

### 22.7 Multi-stage builds and least privilege

**Multi-stage:** stage 1 (`builder`) has uv and build caches; stage 2
(`runtime`) starts fresh and copies only the finished `.venv`. The final image
has no build tools, no caches and no source files: smaller, faster to pull, and
fewer tools for an attacker.

**Non-root user:** by default, containers run as root. If an attacker exploits
a bug in the app, root lets them change any file, install tools and more easily
attempt to escape to the host. Running as `app` follows the **principle of
least privilege**: every component gets only the permissions it needs.

Verify:

```powershell
docker exec copilot whoami
```

Output: `app`.

### 22.8 Building, running and configuring

```powershell
docker build -t customer-support-copilot:0.1.0 .
docker run --rm -p 8000:8000 --name copilot customer-support-copilot:0.1.0
```

| Flag | Meaning |
| --- | --- |
| `-t name:tag` | Name and version the image |
| `.` | The build context (current folder) |
| `--rm` | Remove the container when it stops |
| `-p HOST:CONTAINER` | **Port mapping**: forward a host port to the container |
| `--name` | Name the container |
| `-d` | Detached: run in the background |
| `-e KEY=value` | Set an environment variable at run time |
| `--env-file .env` | Load variables from a file at run time |

**Why `--host 0.0.0.0`?** Inside a container, `127.0.0.1` means "this container
only", so the port mapping couldn't reach the app. `0.0.0.0` means "listen on
all interfaces".

**One image, many environments (12-factor):**

```powershell
docker run --rm -p 8000:8000 -e APP_ENV=staging customer-support-copilot:0.1.0
```

`/ready` now reports `staging`. The same image moves from staging to production;
only its configuration changes. An invalid value (`-e APP_ENV=production`) makes
the container exit immediately with the validation error: fail fast.

### 22.9 Health status

```
NAMES     STATUS                                     PORTS
copilot   Up Less than a second (health: starting)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
```

| Status | Meaning |
| --- | --- |
| `health: starting` | Within the start period, or no check completed yet |
| `healthy` | The last check passed |
| `unhealthy` | `--retries` checks in a row failed; orchestrators restart it |

`[::]` is the IPv6 "all interfaces" address, so the port is mapped for IPv4 and IPv6.

### 22.10 Docker Compose

Compose describes one or more services in a YAML file, so you don't retype long
commands, and later can start the app with its database and other services
together.

```yaml
services:
  api:
    build: .
    image: customer-support-copilot:local
    ports:
      - "8000:8000"
    env_file:
      - .env
```

`docker compose up --build` starts it; `docker compose down` stops and removes
it. `env_file` passes `.env` at **run time**; it is never copied into the image.

### 22.11 Common mistakes

| Mistake | Consequence |
| --- | --- |
| Copying code before dependencies | Slow rebuilds: cache invalidated on every change |
| `.env` or secrets in the image | Anyone who can pull the image gets the secrets |
| Running as root | Bigger blast radius if compromised |
| `--host 127.0.0.1` in the container | App unreachable from outside |
| Forgetting `-p` | Container runs, but the browser can't connect |
| Using `latest` tags everywhere | Builds change silently when the base image changes; pin versions |
| Single huge stage | Build tools and caches shipped to production |

### 22.12 In real projects

Images are built in CI, tagged with a version or commit id, pushed to a registry
(Docker Hub, Azure Container Registry, Amazon ECR), and run by an orchestrator
(Kubernetes, Azure Container Apps, AWS ECS), which uses the health check to
restart failed containers and the readiness endpoint to route traffic.

### Interview questions

**Q. Why install dependencies before copying the source code in a Dockerfile?**

<details><summary>Model answer</summary>

Layer caching. A layer is reused only if it and all previous instructions are
unchanged. Dependencies change rarely and code often, so installing dependencies
first means code changes reuse the cached dependency layer and rebuilds take
seconds.
</details>

**Q. What is a multi-stage build and why use it?**

<details><summary>Model answer</summary>

A Dockerfile with several stages: tools are used to build in early stages and
only the result is copied into a clean final stage. The final image is smaller
and contains fewer tools an attacker could use.
</details>

**Q. Why run containers as a non-root user?**

<details><summary>Model answer</summary>

Least privilege: if the application is compromised, an unprivileged user limits
what the attacker can change and makes escaping to the host harder.
</details>

**Q. How should a container get its configuration and secrets?**

<details><summary>Model answer</summary>

At run time, as environment variables (`-e`, env files, orchestrator config) and
from a secret manager, never baked into the image, because images are shared
through registries. This also lets one image run in every environment.
</details>

**Q. Container vs virtual machine?**

<details><summary>Model answer</summary>

A VM virtualises hardware and runs a full guest OS; a container shares the
host's kernel and isolates processes and filesystems. Containers are much
lighter and start in seconds; VMs give stronger isolation.
</details>

### Remember

- Image = package; container = running instance.
- Order Dockerfile instructions from least to most frequently changed.
- Multi-stage, non-root, health check, no secrets in images.

---

## 23. Continuous integration with GitHub Actions

### 23.1 Why?

Without automation, quality depends on memory: did you run the tests, the
linter, the formatter, and build the image before pushing? Eventually someone
forgets, and broken code reaches the main branch. **Continuous Integration
(CI)** runs all checks automatically, on a clean machine, for every push and
pull request.

### 23.2 How GitHub Actions is organised

```
Workflow (.github/workflows/ci.yml)   ← triggered by events (push, pull request)
 └── Job: lint-and-test               ← runs on a fresh VM (runs-on)
 │    └── Steps: checkout → install uv → sync → lint → format check → tests
 └── Job: docker (needs: lint-and-test)
      └── Steps: checkout → build image → run container → poll /health
```

| Term | Meaning |
| --- | --- |
| **Workflow** | A YAML file describing automation |
| **Event / trigger** | What starts it (`on: push`, `pull_request`) |
| **Job** | A group of steps on one fresh virtual machine |
| **Step** | One command (`run:`) or one reusable action (`uses:`) |
| **Action** | A published, reusable step (`actions/checkout`, `astral-sh/setup-uv`) |
| **Runner** | The machine that executes a job (`ubuntu-latest`) |
| `needs:` | Makes one job wait for another (and skip if it fails) |

### 23.3 Our workflow

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  lint-and-test:
    name: Lint and test
    runs-on: ubuntu-latest
    steps:
      - name: Check out the code
        uses: actions/checkout@v5

      - name: Install uv
        uses: astral-sh/setup-uv@v6
        with:
          enable-cache: true

      - name: Install dependencies
        run: uv sync --locked

      - name: Lint
        run: uv run ruff check .

      - name: Check formatting
        run: uv run ruff format --check .

      - name: Run tests
        run: uv run pytest -v

  docker:
    name: Build and smoke-test the image
    runs-on: ubuntu-latest
    needs: lint-and-test
    steps:
      - name: Check out the code
        uses: actions/checkout@v5

      - name: Build the image
        run: docker build -t customer-support-copilot:ci .

      - name: Start the container and wait for /health
        run: |
          docker run -d --name copilot -p 8000:8000 customer-support-copilot:ci
          for attempt in $(seq 1 20); do
            if curl -fsS http://localhost:8000/health; then
              echo " -> healthy"
              exit 0
            fi
            sleep 1
          done
          echo "Container never became healthy. Logs:"
          docker logs copilot
          exit 1
```

### 23.4 The important choices

| Choice | Why |
| --- | --- |
| `uv sync --locked` | **Fails** if `uv.lock` doesn't match `pyproject.toml` (someone changed dependencies without locking). Guarantees CI uses the same versions as Docker and developers. |
| `ruff format --check` | Reports unformatted files without changing them; CI must never modify code |
| `enable-cache: true` | Reuses downloaded packages between runs: faster CI |
| `needs: lint-and-test` | No point building an image from code that fails tests |
| **Smoke test** | Tests check the *code*; the smoke test checks the *package*. It catches a wrong `CMD`, a missing file or dependency, or a module-path error, which unit tests can't see. |
| `curl -fsS` | `-f` fail on HTTP errors, `-s` silent, `-S` still show errors |
| `docker logs` on failure | Makes failures debuggable from the CI page |
| No `.env` in CI | Tests must pass with defaults; our conftest fixture guarantees it |

`exit 0` / `exit 1`: a step **succeeds if its command exits with 0**, and fails
on any other code. That is how shell scripts tell CI the result.

### 23.5 `--frozen` vs `--locked`

| Flag | Behaviour | Where we use it |
| --- | --- | --- |
| `--frozen` | Install from `uv.lock` without checking it against `pyproject.toml` | Dockerfile (fast, trusts the lock) |
| `--locked` | Check that `uv.lock` is up to date; **fail** if not, then install | CI (catches a forgotten `uv lock`) |

### 23.6 Reading results

- GitHub → repository → **Actions** tab: every run, with each step's log.
- A red ✗ on a commit or pull request: open it, find the first failed step, and
  read the last lines of its log.
- A **status badge** in the README shows the current state:

```markdown
![CI](https://github.com/<your-username>/customer_support_ecommerce/actions/workflows/ci.yml/badge.svg)
```

### 23.7 In real projects

Teams add **branch protection**: pull requests can't be merged unless CI is
green. Later stages of the pipeline (**CD, continuous delivery/deployment**) push
the image to a registry and deploy it automatically to staging, then production.

### Interview questions

**Q. What is CI and why use it?**

<details><summary>Model answer</summary>

Continuous integration automatically builds and tests every change on a clean
machine. It catches broken code, style issues and packaging errors before they
reach the main branch, and makes quality independent of anyone's memory.
</details>

**Q. Tests already pass in CI. Why smoke-test the Docker image?**

<details><summary>Model answer</summary>

Tests check the code in CI's Python environment, not the packaged image. The
image can still fail to start (wrong command, missing file or dependency). The
smoke test runs the real container and checks its health endpoint.
</details>

**Q. Why `uv sync --locked` in CI?**

<details><summary>Model answer</summary>

It fails if the lock file is out of date with `pyproject.toml`, so CI never
silently resolves different versions from the ones Docker and developers use.
</details>

**Q. What's the difference between CI and CD?**

<details><summary>Model answer</summary>

CI integrates and verifies every change automatically (build, lint, test). CD
(continuous delivery/deployment) takes verified builds and releases them
automatically: delivery makes them ready to deploy, deployment actually deploys
them to environments.
</details>

### Remember

- Workflow → jobs (fresh VMs) → steps (`run` or `uses`).
- CI must pass with defaults only: no `.env`, no secrets needed for tests.
- Tests check code; the smoke test checks the image.

---

# Part IV: Reference

## 24. Debugging playbook

**Method:** read the **last** lines of the traceback first (the actual error),
then walk **up** to the first line that's in *your* code.

| Symptom | Likely cause | How to check / fix |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'your_package'` | Wrong Python (global instead of `.venv`) | Look for `Python310` etc. in paths; `uv run python -c "import sys; print(sys.executable)"`; always `uv run` |
| `ModuleNotFoundError: ...your_package.core` | Folder in the wrong place or missing `__init__.py` | `tree src /F`; move it inside the package |
| `ImportError: cannot import name 'X'` | Name missing from the file: unsaved, typo, wrong file | Check the tab for ●; `Get-Content file.py`; turn on Auto Save |
| Many test files fail at once | One shared import is broken | Find the common file at the bottom of the tracebacks |
| Fewer tests passed than expected | A test was never written or not collected | `uv run pytest -v` and count |
| `DeprecationWarning` in test output | A library API is changing | Follow the message (e.g. install `httpx2`); keep output clean |
| "Failed to hardlink files" from uv | Cache and project on different drives | Harmless; set `UV_LINK_MODE=copy` |
| Server refuses to start with a validation error | Invalid value in `.env` | Read the allowed values in the message; fix `.env` |
| Tests pass in CI but fail locally (or the reverse) | Tests read the developer's `.env` | Autouse fixture in `conftest.py` sets all settings (Chapter 18.13) |
| Invalid request returns 503 instead of 422 | A dependency failed before body validation | Fix the dependency; create clients at startup |
| Container status `health: starting` | Checked before the first health check ran | Wait for the interval (30 s), check again |
| Container runs but the browser can't connect | No `-p` mapping, or app listens on `127.0.0.1` | `docker run -p 8000:8000`; `--host 0.0.0.0` |
| CI fails at `uv sync --locked` | `uv.lock` out of date with `pyproject.toml` | Run `uv lock` (or `uv add`) locally and commit `uv.lock` |
| CI fails at `ruff format --check` | Files not formatted | Run `uv run ruff format .` before pushing |
| Yellow squiggles under imports in VS Code | Editor using the wrong interpreter | Select `.venv` as the interpreter |
| Response is 503 `llm_unavailable` | Provider not configured or down | Check `APP_LLM_PROVIDER` and provider status |

**Useful commands**

| Task | Command |
| --- | --- |
| Which Python runs? | `uv run python -c "import sys; print(sys.executable)"` |
| Folder tree (Windows) | `tree src /F` |
| File contents on disk | `Get-Content path\to\file.py` |
| List tests by name | `uv run pytest -v` |
| What will Git commit? | `git status` |

---

## 25. Glossary

| Term | Meaning |
| --- | --- |
| **ABC** | Abstract base class: an interface enforced by inheritance |
| **Alert fatigue** | Too many alerts, so real ones get ignored |
| **API** | Application Programming Interface: how programs talk to each other |
| **ASGI** | Standard interface between async Python web apps and servers |
| **async / await** | Syntax for code that can pause while waiting, letting other tasks run |
| **Boundary-value testing** | Testing at the edges of limits |
| **Build context** | The folder sent to Docker when building an image |
| **CI / CD** | Continuous integration (verify every change) / continuous delivery or deployment (release verified builds) |
| **Container** | A running, isolated instance of an image |
| **Dockerfile** | Instructions for building an image |
| **Fixture** | Reusable test setup and teardown provided by pytest |
| **Health check** | A periodic command that reports whether a container is healthy |
| **Image** | A read-only package of an app with its runtime and dependencies |
| **Layer** | The cached result of one Dockerfile instruction |
| **Least privilege** | Give each component only the permissions it needs |
| **Multi-stage build** | A Dockerfile that builds in one stage and ships only the result |
| **Port mapping** | Forwarding a host port to a container port (`-p 8000:8000`) |
| **Registry** | Storage that images are pushed to and pulled from |
| **Smoke test** | A quick check that the deployed or packaged system starts and responds |
| **Workflow** | A GitHub Actions automation file made of jobs and steps |
| **Class attribute** | Data stored once on the class, shared by all instances |
| **Composition** | An object holding other objects ("has-a") |
| **ContextVar** | A per-task variable; a "per-request global" |
| **Coroutine** | The object produced by calling an `async def` function |
| **Dataclass** | A class whose boilerplate methods are generated from fields |
| **Decorator** | A function that wraps another function to add behaviour |
| **Denial of wallet** | Attack that drives up usage costs |
| **Dependency injection** | Giving an object its dependencies from outside |
| **Dependency Inversion** | Depending on abstractions, not concrete classes |
| **Deterministic** | Same input always gives the same output |
| **Distributed tracing** | Following one request across services via a shared id |
| **Environment drift** | Code running under a different interpreter or packages than intended |
| **Event loop** | The scheduler that runs async tasks |
| **Factory** | A function that decides which class to create |
| **Fail fast** | Detect and stop on problems as early as possible |
| **Flaky test** | A test that fails randomly |
| **Hallucination** | An LLM stating something false with confidence |
| **Instance attribute** | Data stored on one object |
| **Liveness / readiness** | "Is it alive?" / "Can it serve traffic?" |
| **Lock file** | Exact versions of all dependencies |
| **Log injection** | Forging or flooding logs through crafted input |
| **Middleware** | Code that runs around every request |
| **MRO** | Method Resolution Order: where Python looks for attributes |
| **Observability** | Understanding a running system from its logs, metrics and traces |
| **OpenAPI** | Standard description of an HTTP API; powers `/docs` |
| **PEP 8** | Python's official style guide |
| **Protocol** | A structural interface: any class with matching methods fits |
| **Prompt versioning** | Tracking which prompt produced which answer |
| **Reproducible build** | Same inputs produce the same installed environment |
| **Separation of concerns** | Each part of the code has one job |
| **Spy** | A test double that records how it was called |
| **Structural typing** | Compatibility decided by available methods, not inheritance |
| **System prompt** | Instructions that set an LLM's role and rules |
| **Test double** | A stand-in for a real dependency in tests |
| **Token** | A chunk of text an LLM processes and charges for |
| **12-factor app** | A methodology for building cloud services (config in env, logs to stdout, ...) |
| **Type narrowing** | A check (like `isinstance`) that tells the type checker the exact type |
| **Virtual environment** | A project-private Python installation |

---

## Changelog

| Version | Date | Added |
| --- | --- | --- |
| 1.0 | 2027-01-02 | Chapters 1–23, covering project Steps 1–6: project setup, first endpoint, configuration, structured logging, error handling, chat endpoint with an LLM interface |
| 1.1 | 2027-01-02 | Step 7: new chapters 22 (Docker) and 23 (CI with GitHub Actions); section 18.13 (fixtures and `conftest.py`); reference chapters renumbered to 24–25; new debugging rows and glossary terms |

**Coming next (Phase 1):** real LLM providers (Hugging Face, Claude) behind the
interface, creating clients at startup with FastAPI lifespan, HTTP clients,
timeouts and retries, then context managers, comprehensions, generators and
streaming, `asyncio.gather`, pytest parametrize, RAG, evaluation and guardrails.
