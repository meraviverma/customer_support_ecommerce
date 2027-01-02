# Docker for Beginners

### A hands-on guide, from zero to running our Customer Support Copilot in a container

This guide assumes **no prior Docker knowledge**. Read it in order: each section
builds on the previous one. Every section has commands to type yourself.

> Written for Windows with **Docker Desktop** and PowerShell. The `docker`
> commands are identical on Mac and Linux.

---

## Table of contents

1. [The problem Docker solves](#1-the-problem-docker-solves)
2. [The five core ideas](#2-the-five-core-ideas)
3. [How Docker runs on Windows](#3-how-docker-runs-on-windows)
4. [Exercise 1: your first container](#4-exercise-1-your-first-container)
5. [Exercise 2: run Python without installing it](#5-exercise-2-run-python-without-installing-it)
6. [Exercise 3: a web server and port mapping](#6-exercise-3-a-web-server-and-port-mapping)
7. [Exercise 4: look inside a running container](#7-exercise-4-look-inside-a-running-container)
8. [Exercise 5: build your own image](#8-exercise-5-build-your-own-image)
9. [Layers and caching](#9-layers-and-caching)
10. [Environment variables and configuration](#10-environment-variables-and-configuration)
11. [Volumes: keeping data](#11-volumes-keeping-data)
12. [Our project's Docker setup](#12-our-projects-docker-setup)
13. [Docker Compose](#13-docker-compose)
14. [Cleaning up](#14-cleaning-up)
15. [Troubleshooting](#15-troubleshooting)
16. [Command cheat sheet](#16-command-cheat-sheet)
17. [Interview questions](#17-interview-questions)

---

## 1. The problem Docker solves

You built the copilot on your laptop. It works because your laptop has:

- Python **3.12** (not 3.10, not 3.13)
- exactly the right versions of FastAPI, Pydantic and 30 other packages
- the right operating-system libraries
- your `.env` settings

Now you want it to run on a cloud server, a colleague's laptop, or in CI. Each
of those machines is different. Something will be missing or have the wrong
version, and the app breaks with errors you never saw: **"it works on my machine"**.

**Docker's idea:** don't ship *just your code*; ship your code **together with
everything it needs to run**, in one sealed package. Any machine with Docker
runs that package the same way.

**Analogy: a shipping container.** Before standard containers, every cargo
(sacks, barrels, cars) needed different handling at every port. A standard steel
container means ships, trains and cranes don't care what's inside: they move the
box. Docker does the same for software: servers don't care whether the box holds
Python, Java or Node; they run the box.

---

## 2. The five core ideas

Learn these five words and Docker makes sense.

```
   ┌────────────┐   docker build   ┌──────────┐   docker run   ┌─────────────┐
   │ Dockerfile │ ───────────────▶ │  IMAGE   │ ─────────────▶ │  CONTAINER  │
   │  (recipe)  │                  │ (package)│                │  (running)  │
   └────────────┘                  └────┬─────┘                └─────────────┘
                                        │ docker push / pull
                                        ▼
                                  ┌──────────┐
                                  │ REGISTRY │  (Docker Hub, Azure ACR...)
                                  └──────────┘
```

| Word | What it is | Analogy |
| --- | --- | --- |
| **Dockerfile** | A text file with step-by-step instructions to build an image | A recipe |
| **Image** | A read-only package: a minimal OS + Python + your app + dependencies | A frozen meal, ready to heat |
| **Container** | A **running** instance of an image, isolated from your computer | The meal, heated and being eaten |
| **Registry** | An online store of images, to share and download them | A supermarket freezer section |
| **Layer** | Each Dockerfile step saved as a cached slice of the image | Saved progress in a game |

**Image vs container, the most important distinction:**

- An **image** never changes and never runs by itself. It's a template.
- A **container** is created *from* an image and runs. You can start **many
  containers from one image**, just as you can create many objects from one
  Python class.

| Python | Docker |
| --- | --- |
| Class | Image |
| Object (instance) | Container |
| `obj = MyClass()` | `docker run my-image` |

### Container vs virtual machine

You may have used a virtual machine (VirtualBox, VMware). A container is much
lighter:

```
     VIRTUAL MACHINES                        CONTAINERS
┌────────┐ ┌────────┐ ┌────────┐     ┌──────┐ ┌──────┐ ┌──────┐
│ App A  │ │ App B  │ │ App C  │     │App A │ │App B │ │App C │
│ Libs   │ │ Libs   │ │ Libs   │     │Libs  │ │Libs  │ │Libs  │
│Guest OS│ │Guest OS│ │Guest OS│     └──────┘ └──────┘ └──────┘
└────────┘ └────────┘ └────────┘     ┌──────────────────────────┐
┌──────────────────────────────┐     │      Docker Engine        │
│          Hypervisor          │     ├──────────────────────────┤
├──────────────────────────────┤     │  Host OS (shared kernel)  │
│           Host OS            │     └──────────────────────────┘
└──────────────────────────────┘
```

| | Virtual machine | Container |
| --- | --- | --- |
| Contains | A whole operating system | Only the app and what it needs |
| Size | Gigabytes | Megabytes to a few hundred MB |
| Starts in | Minutes | Seconds |
| Isolation | Very strong | Strong, but shares the host kernel |

---

## 3. How Docker runs on Windows

Containers need a **Linux kernel**. Windows doesn't have one, so **Docker
Desktop** runs a small Linux virtual machine in the background (using **WSL 2**,
the Windows Subsystem for Linux) and runs your containers inside it. You don't
have to manage that VM; Docker Desktop does.

```
Your PowerShell ──docker command──▶ Docker Desktop ──▶ Linux VM (WSL 2) ──▶ containers
```

**Important:** Docker Desktop must be **running** (whale icon in the system tray)
before any `docker` command works. If it isn't, you'll see an error mentioning
`dockerDesktopLinuxEngine` or "cannot connect to the Docker daemon".

Check everything is ready:

```powershell
docker --version
docker info
```

`docker --version` prints the client version (yours: 29.x). `docker info` prints
a lot of details; if it shows an error instead, start Docker Desktop and wait
until it says "Engine running".

---

## 4. Exercise 1: your first container

```powershell
docker run hello-world
```

Expected output (shortened):

```
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
...
Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

**What just happened, step by step:**

1. Docker looked for an image called `hello-world` **on your computer**. Not found.
2. It **pulled** (downloaded) it from **Docker Hub**, the default registry.
3. It **created a container** from the image and **started** it.
4. The container printed its message and **exited** (its job was done).

Run it again:

```powershell
docker run hello-world
```

This time there's no "Pulling": the image is already on your computer.

Now list images and containers:

```powershell
docker images
docker ps
docker ps -a
```

| Command | Shows |
| --- | --- |
| `docker images` | Images stored on your computer |
| `docker ps` | **Running** containers (none: hello-world already exited) |
| `docker ps -a` | **All** containers, including stopped ones (two hello-world containers, status `Exited (0)`) |

**Lesson:** every `docker run` creates a **new** container. Stopped containers
stay around until you remove them; that's why we'll use `--rm` (Section 14).

`Exited (0)` means the program finished successfully; any other number means it
failed (exit codes, same as in CI).

---

## 5. Exercise 2: run Python without installing it

```powershell
docker run --rm -it python:3.12-slim python
```

You're now in a Python 3.12 prompt running **inside a Linux container**,
whatever Python your Windows has. Try:

```python
import platform, sys
print(sys.version)
print(platform.system())
exit()
```

Expected:

```
3.12.x (main, ...) [GCC ...]
Linux
```

| Part | Meaning |
| --- | --- |
| `python:3.12-slim` | Image name `python`, **tag** `3.12-slim` (tag = version/variant) |
| `--rm` | Delete the container automatically when it stops |
| `-it` | **Interactive** + **terminal**: lets you type into the container |
| `python` (at the end) | The command to run inside the container |

**Image tags:** `python:3.12-slim` and `python:3.13` are different images of the
same name. `slim` is a smaller variant without extra tools. If you omit the tag,
Docker uses `latest`, which changes over time; in real projects **always pin a
tag**.

Want a shell instead of Python?

```powershell
docker run --rm -it python:3.12-slim bash
```

You're in a Linux terminal. Try `ls /`, `whoami` (you'll see `root`), `cat /etc/os-release`,
then `exit`. Nothing you do here affects your Windows machine: that's **isolation**.

---

## 6. Exercise 3: a web server and port mapping

Run a real web server (nginx) in the background:

```powershell
docker run -d --name web -p 8080:80 nginx:alpine
```

Open http://localhost:8080 in your browser. You'll see "Welcome to nginx!".

| Part | Meaning |
| --- | --- |
| `-d` | **Detached**: run in the background and give your terminal back |
| `--name web` | Give the container a name (otherwise Docker invents one like `quirky_einstein`) |
| `-p 8080:80` | **Port mapping**: your computer's port **8080** → the container's port **80** |
| `nginx:alpine` | nginx image, Alpine Linux variant (very small) |

### Port mapping explained

A container has its **own private network**. nginx listens on port 80 *inside*
the container, which your browser can't reach directly. `-p` opens a door:

```
Browser ──▶ localhost:8080 (your PC) ──-p 8080:80──▶ port 80 (inside container) ──▶ nginx
            HOST side                                 CONTAINER side
```

The format is always **`HOST:CONTAINER`**. Try `-p 9090:80` and the same nginx
is at http://localhost:9090.

Check it's running, see its logs, then stop and remove it:

```powershell
docker ps
docker logs web
docker stop web
docker rm web
```

- `docker logs web` shows everything the container printed (each browser visit
  appears as a line).
- `docker stop` stops it gracefully; `docker rm` deletes the stopped container.

---

## 7. Exercise 4: look inside a running container

Start nginx again and open a shell **inside** the running container:

```powershell
docker run -d --name web -p 8080:80 nginx:alpine
docker exec -it web sh
```

Inside, try:

```sh
ls /usr/share/nginx/html
cat /usr/share/nginx/html/index.html
exit
```

`docker exec` runs an extra command in an **already running** container. It's
the main way to investigate a container: check files, settings, users.

| `docker run` | `docker exec` |
| --- | --- |
| Creates and starts a **new** container | Runs a command in an **existing**, running container |

Clean up:

```powershell
docker stop web
docker rm web
```

---

## 8. Exercise 5: build your own image

Let's build a tiny image before looking at our project. Create an empty folder
anywhere (e.g. `D:\docker-practice`), and inside it two files.

`app.py`:

```python
import os
import platform

name = os.environ.get("GREETING_NAME", "world")
print(f"Hello, {name}! I am running on {platform.system()}.")
```

`Dockerfile` (exactly this name, no extension):

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY app.py .
CMD ["python", "app.py"]
```

Build and run it from that folder:

```powershell
docker build -t hello-app:1.0 .
docker run --rm hello-app:1.0
```

Expected:

```
Hello, world! I am running on Linux.
```

**The Dockerfile, line by line:**

| Instruction | Meaning |
| --- | --- |
| `FROM python:3.12-slim` | Start from this existing image (the **base image**) |
| `WORKDIR /app` | Create `/app` inside the image and work there |
| `COPY app.py .` | Copy `app.py` from your folder into `/app` in the image |
| `CMD ["python", "app.py"]` | The command the container runs when started |

**The build command:**

| Part | Meaning |
| --- | --- |
| `docker build` | Build an image from a Dockerfile |
| `-t hello-app:1.0` | **Tag** (name) it `hello-app`, version `1.0` |
| `.` | The **build context**: this folder's files are available to `COPY` |

### Common Dockerfile instructions

| Instruction | Purpose | Runs when |
| --- | --- | --- |
| `FROM` | Base image | Build |
| `WORKDIR` | Set working directory | Build |
| `COPY` | Copy files into the image | Build |
| `RUN` | Run a command (e.g. install packages) and save the result in the image | **Build** |
| `ENV` | Set an environment variable | Build (and stays for run time) |
| `EXPOSE` | Document which port the app listens on | Documentation only |
| `USER` | Switch to another user | Build and run |
| `HEALTHCHECK` | Command Docker runs periodically to check health | Run |
| `CMD` | Default command when the container starts | **Run** |

**`RUN` vs `CMD`** is a classic confusion: `RUN` happens **once, while building**
(e.g. `RUN pip install ...`); `CMD` happens **every time a container starts**.

---

## 9. Layers and caching

Each instruction in a Dockerfile creates a **layer**. Docker **caches** layers:
if an instruction and everything before it haven't changed, Docker reuses the
saved result instead of redoing it.

See the layers of your image:

```powershell
docker history hello-app:1.0
```

Now rebuild without changing anything:

```powershell
docker build -t hello-app:1.0 .
```

It finishes almost instantly, and the output mentions `CACHED` for each step.
Edit `app.py` (change the message) and rebuild: `FROM` and `WORKDIR` are cached,
but `COPY app.py .` and everything after it run again.

**The rule:** once one layer changes, **every layer after it is rebuilt**. So
put things that change **rarely** (installing dependencies) **before** things
that change **often** (your code).

```
Good order                              Bad order
COPY requirements / lock files          COPY all code
RUN install dependencies   ← cached     RUN install dependencies ← re-runs on EVERY
COPY code                  ← changes                               code change (slow!)
```

This is exactly why our project's Dockerfile copies `pyproject.toml` and
`uv.lock` and installs dependencies **before** copying `src/` (Section 12).

---

## 10. Environment variables and configuration

The same image should work in development, staging and production. You don't
rebuild it for each; you pass different **environment variables** when you run it.

Try with the practice image:

```powershell
docker run --rm -e GREETING_NAME=Ravi hello-app:1.0
```

Expected:

```
Hello, Ravi! I am running on Linux.
```

| Way | Example | Use |
| --- | --- | --- |
| `-e NAME=value` | `docker run -e APP_ENV=staging ...` | One or two variables |
| `--env-file file` | `docker run --env-file .env ...` | Many variables from a file |
| `ENV` in Dockerfile | `ENV APP_ENV=prod` | Default values baked into the image |

Run-time values (`-e`, `--env-file`) **override** the `ENV` defaults from the
Dockerfile.

**Golden rule:** never put secrets (API keys, passwords) in a Dockerfile or
copy a `.env` file into an image. Images are shared through registries; anyone
who can download the image can read its files. Secrets are passed at **run time**.

---

## 11. Volumes: keeping data

A container's files are **temporary**: when you delete the container, anything
written inside it is gone. That's fine for our stateless API, but a database
must keep its data.

A **volume** is storage managed by Docker that lives **outside** the container
and survives it:

```powershell
docker volume create practice-data
docker run --rm -v practice-data:/data python:3.12-slim sh -c "echo saved > /data/note.txt"
docker run --rm -v practice-data:/data python:3.12-slim cat /data/note.txt
```

Expected output of the last command:

```
saved
```

The first container wrote a file and was deleted; the second, a completely new
container, still read the file, because it lived in the volume.

| Part | Meaning |
| --- | --- |
| `-v practice-data:/data` | Mount the volume `practice-data` at `/data` inside the container |
| `sh -c "..."` | Run a shell command |

We'll use volumes in a later phase for the database (Postgres + pgvector).
Remove the practice volume with `docker volume rm practice-data`.

---

## 12. Our project's Docker setup

Now you know enough to read our real files.

### 12.1 `.dockerignore`

Works like `.gitignore`: files listed here are **not sent** to the build.

```
.venv          # your local environment (Windows-specific, huge)
.env           # SECRETS: must never be inside an image
.git           # history isn't needed to run the app
__pycache__, *.pyc, .pytest_cache, .ruff_cache, .mypy_cache   # caches
tests, docs, .vscode   # not needed to run the app
```

### 12.2 The Dockerfile: two stages

Our Dockerfile uses a **multi-stage build**: the first stage *builds*, the second
stage *runs*, and only the result is copied from the first into the second.

```
STAGE 1: builder                         STAGE 2: runtime (the final image)
┌───────────────────────────────┐        ┌───────────────────────────────┐
│ python:3.12-slim              │        │ python:3.12-slim              │
│ + uv (the installer)          │        │ + user "app" (not root)       │
│ + pyproject.toml, uv.lock     │        │ + .venv  ◀── copied from stage 1
│ + install dependencies        │ ─────▶ │ + settings (ENV)              │
│ + src/ (our code)             │  .venv │ + health check                │
│ + install our package         │        │ + CMD: start uvicorn          │
└───────────────────────────────┘        └───────────────────────────────┘
   thrown away after the build              this is what runs
```

**Why two stages?** The final image contains only what's needed to **run**: no
uv, no build caches, no source files. It's smaller, faster to download, and has
fewer tools an attacker could misuse.

The full file:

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

### 12.3 Every line in plain words

**Stage 1 (builder):**

| Line | Plain words |
| --- | --- |
| `FROM python:3.12-slim AS builder` | Start from a small Linux + Python 3.12 image; call this stage "builder" |
| `COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv` | Take the `uv` program out of uv's official image and put it here |
| `WORKDIR /app` | Work in the folder `/app` |
| `UV_COMPILE_BYTECODE=1` | Pre-compile Python files so the app starts faster |
| `UV_LINK_MODE=copy` | Copy files instead of linking (avoids warnings) |
| `UV_PYTHON_DOWNLOADS=0` | Use this image's Python; don't download another |
| `COPY pyproject.toml uv.lock README.md ./` | Copy **only** the dependency files first |
| `RUN uv sync --frozen --no-dev --no-install-project` | Install the **dependencies** exactly as locked, without test tools, and not our code yet (this slow step gets cached) |
| `COPY src ./src` | Now copy our code |
| `RUN uv sync --frozen --no-dev --no-editable` | Install our package into `.venv` as a normal (non-editable) package |

**Stage 2 (runtime):**

| Line | Plain words |
| --- | --- |
| `FROM python:3.12-slim AS runtime` | Start again from a **clean** image |
| `groupadd` / `useradd ... app` | Create a normal user called `app` |
| `COPY --from=builder --chown=app:app /app/.venv /app/.venv` | Copy only the finished `.venv` from stage 1, owned by `app` |
| `PATH="/app/.venv/bin:$PATH"` | Make `python` and `uvicorn` mean the ones in `.venv` |
| `PYTHONUNBUFFERED=1` | Print logs immediately (don't hold them in memory) |
| `PYTHONDONTWRITEBYTECODE=1` | Don't write `.pyc` files while running |
| `APP_ENV=prod`, `APP_LOG_JSON=true` | Default settings for this image (overridable with `-e`) |
| `USER app` | From now on, run as `app`, **not root** |
| `EXPOSE 8000` | Note that the app listens on port 8000 |
| `HEALTHCHECK ...` | Every 30 s, call `/health`; after 3 failures, mark the container unhealthy |
| `CMD [...]` | When the container starts, run Uvicorn on port 8000 |

**Three things to understand well:**

1. **Why not root?** If an attacker finds a bug in the app and runs commands
   inside the container, as root they could change anything and more easily
   attack the host. As `app`, they can do very little. This is the **principle of
   least privilege**.
2. **Why `--host 0.0.0.0`?** Inside a container, `127.0.0.1` means "this
   container only", so even with `-p 8000:8000` your browser couldn't reach it.
   `0.0.0.0` means "accept connections on all network interfaces".
3. **Why no `.env` in the image?** Secrets in an image leak to everyone who can
   pull it. Settings come from `ENV` defaults and are overridden with `-e` or
   `--env-file` at run time.

### 12.4 Build and run the copilot

From the project root (Docker Desktop running):

```powershell
docker build -t customer-support-copilot:0.1.0 .
docker run -d --rm -p 8000:8000 --name copilot customer-support-copilot:0.1.0
```

Check it:

```powershell
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

Expected (first seconds, then `healthy` after about 30 s):

```
NAMES     STATUS                                     PORTS
copilot   Up Less than a second (health: starting)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
```

| Health status | Meaning |
| --- | --- |
| `health: starting` | The first check hasn't run yet |
| `healthy` | The last check passed |
| `unhealthy` | 3 checks in a row failed |

Then:

- http://localhost:8000/ready → `{"status":"ready","env":"prod","llm_provider":"fake"}`
- http://localhost:8000/docs → try `POST /v1/chat`
- `docker logs copilot` → the JSON logs
- `docker exec copilot whoami` → `app`

Try configuration at run time:

```powershell
docker stop copilot
docker run -d --rm -p 8000:8000 --name copilot -e APP_ENV=staging -e APP_LOG_JSON=false customer-support-copilot:0.1.0
```

`/ready` now says `staging`: same image, different settings. Stop it with
`docker stop copilot` (with `--rm`, it's also deleted).

---

## 13. Docker Compose

Typing long `docker run` commands is tiring, and soon the app will need other
services (a database, a cache). **Docker Compose** describes everything in one
YAML file.

Our `docker-compose.yml`:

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

| Key | Meaning | Same as |
| --- | --- | --- |
| `services:` | The list of containers to run | |
| `api:` | A service called `api` | `--name` (roughly) |
| `build: .` | Build the image from the Dockerfile in this folder | `docker build .` |
| `image:` | Name of the built image | `-t` |
| `ports:` | Port mapping | `-p 8000:8000` |
| `env_file:` | Load variables from `.env` **at run time** | `--env-file .env` |

| Command | What it does |
| --- | --- |
| `docker compose up --build` | Build (if needed) and start; logs in the terminal |
| `docker compose up -d --build` | Same, in the background |
| `docker compose ps` | Status of the services |
| `docker compose logs -f` | Follow the logs (Ctrl+C to stop following) |
| `docker compose down` | Stop and remove the containers |

Later, adding a database will be a few more lines under `services:`, and one
`docker compose up` will start everything together.

---

## 14. Cleaning up

Images and stopped containers take disk space. Check usage:

```powershell
docker system df
```

| Command | Removes |
| --- | --- |
| `docker rm <name>` | One stopped container |
| `docker container prune` | All stopped containers |
| `docker rmi <image>` | One image (no container may be using it) |
| `docker image prune` | "Dangling" images (old untagged builds) |
| `docker volume rm <name>` | One volume (**deletes its data**) |
| `docker system prune` | Stopped containers, unused networks, dangling images and build cache |

Each prune asks for confirmation. **Tip:** use `--rm` with `docker run` for
experiments, so containers delete themselves.

Remove the practice image: `docker rmi hello-app:1.0`.

---

## 15. Troubleshooting

| Error or symptom | Cause | Fix |
| --- | --- | --- |
| `error during connect ... dockerDesktopLinuxEngine` / "cannot connect to the Docker daemon" | Docker Desktop isn't running | Start Docker Desktop; wait for "Engine running" |
| `Bind for 0.0.0.0:8000 failed: port is already allocated` | Something already uses port 8000 (often your local `uvicorn`, or an old container) | Stop it, or map another port: `-p 8001:8000` |
| `Conflict. The container name "/copilot" is already in use` | A container with that name exists (maybe stopped) | `docker rm -f copilot`, then run again |
| Container runs but the browser can't connect | Forgot `-p`, or the app listens on `127.0.0.1` | Add `-p 8000:8000`; use `--host 0.0.0.0` |
| Container exits immediately | The app crashed at startup | `docker logs <name>` (run without `--rm` so the container stays to inspect) |
| Status stays `health: starting` | Checked too early | Wait for the interval (30 s) |
| Status `unhealthy` | `/health` doesn't answer | `docker logs <name>`; check the app started on port 8000 |
| Build fails at `COPY ... uv.lock` | `uv.lock` missing | Run `uv lock` (or `uv sync`) locally and commit it |
| `pull access denied` / image not found | Typo in image name or tag | Check the exact name on Docker Hub |
| Changes to code not in the container | Old image | Rebuild: `docker build ...` (or `docker compose up --build`) |

**Debugging a crashing container:** run it **without** `--rm`, so it's kept
after it stops, then read its logs:

```powershell
docker run --name debug customer-support-copilot:0.1.0
docker logs debug
docker rm debug
```

---

## 16. Command cheat sheet

**Images**

| Command | Purpose |
| --- | --- |
| `docker build -t name:tag .` | Build an image from the Dockerfile here |
| `docker images` | List images |
| `docker history name:tag` | Show an image's layers |
| `docker pull name:tag` | Download an image |
| `docker rmi name:tag` | Delete an image |

**Containers**

| Command | Purpose |
| --- | --- |
| `docker run --rm name:tag` | Run, delete when stopped |
| `docker run -d --name x -p 8000:8000 name:tag` | Run in background, named, with port mapping |
| `docker run -e KEY=value ...` / `--env-file .env` | Pass settings |
| `docker run -it name:tag bash` | Interactive shell in a new container |
| `docker ps` / `docker ps -a` | Running / all containers |
| `docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"` | Compact view |
| `docker logs x` / `docker logs -f x` | Show / follow logs |
| `docker exec -it x sh` | Shell inside a running container |
| `docker exec x whoami` | Run one command inside |
| `docker stop x` / `docker start x` | Stop / start again |
| `docker rm x` / `docker rm -f x` | Remove / force-remove (even if running) |
| `docker inspect x` | Full details (JSON) |

**Compose**

| Command | Purpose |
| --- | --- |
| `docker compose up --build` | Build and start |
| `docker compose up -d --build` | Same, in the background |
| `docker compose ps` / `logs -f` | Status / follow logs |
| `docker compose down` | Stop and remove |

**Housekeeping**

| Command | Purpose |
| --- | --- |
| `docker system df` | Disk usage |
| `docker system prune` | Remove unused data |
| `docker volume ls` / `docker volume rm x` | List / remove volumes |

---

## 17. Interview questions

**Q. What problem does Docker solve?**

<details><summary>Model answer</summary>

It packages an application with its runtime and dependencies into an image, so
it runs identically on any machine with Docker, eliminating "it works on my
machine" problems and simplifying deployment.
</details>

**Q. What is the difference between an image and a container?**

<details><summary>Model answer</summary>

An image is a read-only template containing the app and its environment. A
container is a running instance created from an image. Many containers can run
from one image, like objects from a class.
</details>

**Q. Container vs virtual machine?**

<details><summary>Model answer</summary>

A VM virtualises hardware and runs a full guest operating system; a container
shares the host's kernel and isolates only processes and files. Containers are
much lighter and start in seconds; VMs provide stronger isolation.
</details>

**Q. What is the difference between `RUN` and `CMD`?**

<details><summary>Model answer</summary>

`RUN` executes during the image build and saves the result as a layer (e.g.
installing packages). `CMD` sets the default command executed each time a
container starts.
</details>

**Q. How does layer caching work, and how does it affect Dockerfile order?**

<details><summary>Model answer</summary>

Each instruction creates a cached layer, reused if that instruction and all
previous ones are unchanged. Once a layer changes, all later layers rebuild, so
rarely changing steps (installing dependencies) go before frequently changing
ones (copying source code).
</details>

**Q. What is a multi-stage build?**

<details><summary>Model answer</summary>

A Dockerfile with several `FROM` stages: build in one stage with all the tools,
then copy only the result into a clean final stage. The final image is smaller
and more secure.
</details>

**Q. Why run containers as a non-root user?**

<details><summary>Model answer</summary>

Least privilege: if the app is compromised, an unprivileged user limits what an
attacker can change and makes escaping to the host harder.
</details>

**Q. How should configuration and secrets reach a container?**

<details><summary>Model answer</summary>

At run time, as environment variables (`-e`, env files, orchestrator config) or
from a secret manager, never baked into the image, because images are shared via
registries. One image can then run in every environment.
</details>

**Q. What does `-p 8080:80` mean?**

<details><summary>Model answer</summary>

Port mapping: connections to port 8080 on the host are forwarded to port 80
inside the container. The format is `HOST:CONTAINER`.
</details>

**Q. What is a volume and when do you need one?**

<details><summary>Model answer</summary>

Storage managed by Docker that lives outside a container's lifecycle. Container
filesystems are temporary; volumes keep data (e.g. a database's files) when
containers are removed or replaced.
</details>

**Q. What is Docker Compose for?**

<details><summary>Model answer</summary>

Defining and running one or more containers (with their ports, environment
variables, volumes and dependencies) from a single YAML file, so a whole local
stack starts with `docker compose up`.
</details>
