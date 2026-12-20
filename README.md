# Poppy's Adventures

Poppy, a dog, explores platform courses. A father-daughter hobby project built to run in a
browser, and a sibling of Planet Protectors.

## Quickstart

The environment is created and managed using [uv](https://docs.astral.sh/uv/):

```commandline
uv sync
```

To play the desktop version:

```commandline
uv run main.py
```

LEFT and RIGHT walk Poppy, UP jumps. Each cat that touches her takes one of her five stars and
freezes her for a second; when they are all gone, press P to try again. Hop up to collect paw
coins, or jump on a cat to beat it and win its coin. The tenth coin brings the ice power: once
Poppy has it, SPACE throws ice balls, and three hits beat a cat.

To run formatting, linting and tests:

```commandline
uv run poe all
```

## Browser version

```commandline
uv sync --group web
uv run poe web
```

This serves the game at http://localhost:8000. Use `poe web-build` to build without serving.

**`main.py` must import every third-party module the game uses**, because pygbag reads
`main.py` alone to decide which WASM modules to fetch into the browser. The build fails with
an explanatory message if this is missed.

## How the code is laid out

- `src/poppy_adventures/course.py` — the platforms of each course, in screen pixels.
- `src/poppy_adventures/poppy.py` — how Poppy walks, jumps and lands. Imports no pygame, so
  it can be tested without a window.
- `src/poppy_adventures/game.py` — the rules: stars, coins, the ice power, landing on cats,
  losing and trying again. Also imports no pygame.
- `src/poppy_adventures/things.py` — cats, paw coins, the ice power and ice balls.
- `src/poppy_adventures/art.py` — draws the course and everything on it, the star bar and the
  coin count.
- `src/poppy_adventures/sprites.py` — paints the characters (with walking legs), coins, ice and
  grass, shaded to look rounded.
- `src/poppy_adventures/app.py` — the window and the arrow keys.
- `src/poppy_adventures/tuning.py` — every number worth tweaking during a playtest.
