# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this project is

**Poppy's Adventures** is a father-daughter platform game. Poppy, a dog, walks and jumps
around courses drawn on paper. Arrow keys only. A sibling of `../planet-protectors`, and
follows its conventions.

## Comments and docstrings

**Inside `src/`, keep them succinct.** State what the code does and how to use it. Do not
narrate development, justify design decisions, or explain past bugs.

**In `tests/` and `scripts/`, they can be more verbose.**

## Code map

- **`src/poppy_adventures/`** — the game.
  - `course.py` — `Course` and `Platform`; `STARTING_COURSE` traced from the concept art.
  - `poppy.py` — `Poppy`'s movement. Imports no pygame and reads no clock; `tick(dt)` takes
    the time step from its caller.
  - `game.py` — `Game`: Poppy, the one cat on screen, stars, being stunned, paw coins, the
    ice power, landing on cats, fading and trying again. Same rule as `poppy.py`: no pygame,
    no clock.
  - `things.py` — `Cat`, `PawCoin`, `CoinPop`, `IcePower`, `IceBall`, and hit boxes. No pygame.
  - `art.py` — draws the course (once, then cached), places everything on it, and draws the
    star bar and coin count. Caches each walking frame and tint of each character.
  - `sprites.py` — paints Poppy, Spitclaw, coins, ice and grass from
    `docs/untracked/characters.jpeg`: shaded pygame primitives, painted at 4x and shrunk
    smoothly. `paw_position` is the walk cycle.
  - `app.py` — the pygame window and keyboard.
  - `tuning.py` — every number worth changing during a playtest.
- **`tests/`** — mirrors the package layout.
- **`scripts/build_web.py`** — stages and builds the browser version.
- **`docs/untracked/`** — concept art scans. Intentionally untracked.

## Commands

This project uses `uv` and `poe` (poethepoet):

- `poe lint` — `ruff format`, `ruff check --fix`, `mypy`, `deptry`. (`poe lint-check` is the
  non-mutating version.)
- `poe test` — pytest under coverage.
- `poe all` — lint + test; the pre-push gate.
- `poe web` / `poe web-build` — build (and serve) the browser version.

Style: `ruff` with `line-length = 120` and `select = ["ALL"]`; `mypy` is enforced.

**Keyword arguments.** Pass an argument positionally only when it is really obvious what it
is — no more than 2 positional args, usually 1. Put a `*` in the signature so the rest are
keyword-only.

## The browser build

`main.py` must import every third-party module the game uses. pygbag parses `main.py` alone
to decide which WASM modules to fetch. Art must live inside `src/poppy_adventures/` and be
loaded relative to the module, or it is dropped from the browser bundle.

## Ground rules

- **Never perform git write actions.** Do not commit, create branches, push, tag, or open
  PRs. Read-only git is fine.
- **`docs/untracked/` stays untracked.** Read it for context, but never `git add` it or copy
  its contents into tracked files. Photos carry EXIF metadata, including location.
