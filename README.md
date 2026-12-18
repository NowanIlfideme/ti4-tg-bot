# ti4-tg-bot

Telegram bot for TI4.

## Getting Started

### Telegram Token

You need to create a new bot for yourself.

Get a Telegram bot token from [BotFather](https://t.me/BotFather)
and save it as a plain-text file to `secret/tg_token`.

### Docker

You will need `docker` installed to run the dockerized version.

Just run `docker compose up --build -d` to build and let it run.
It should work on Linux x86 and ARM environments.

### Native

For running outside of docker, install [`uv`](https://docs.astral.sh/uv/).

Run `uv sync --all-extras` to create the environment,
then run the bot with `uv run ti4tg`.

## Development

- Lint and format with `uv run ruff check --fix` and `uv run ruff format`.
- Type check with `uv run ty check`.
- Git hooks are managed by [prek](https://prek.j178.dev): run `uv run prek install` once.

The package version comes from git tags (via `hatch-vcs`), e.g. tag `v0.2.0` to release `0.2.0`.

## Game Content

When a game starts, the bot asks which content to play with:
the base game, Prophecy of Kings, Thunder's Edge, or both expansions.

Faction and tile data lives in `src/ti4_tg_bot/data/` (one YAML file per content pack),
and tile images in `data/tiles/`.
The expansion data was generated from the [AsyncTI4 bot's data](https://github.com/AsyncTI4/TI4_map_generator_bot),
and the expansion tile images come from [KeeganW/ti4](https://github.com/KeeganW/ti4).

The Council Keleres (Codex III) comes with Prophecy of Kings.
It has no home tile of its own: once factions are picked, the Keleres player chooses the home system
of the Argent Flight, the Mentak Coalition or the Xxcha Kingdom, whichever is not in play.

Not included: hyperlanes, the Wormhole Nexus, and the Fracture.
