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

For running outside of docker, install `mamba` or `conda` (I recommend `mamba-forge`).

Run `mamba env create` / `conda env create` to create the environment.

You can run the bot with `ti4tg` or `python -m ti4_tg_bot.main`

## Game Content

When a game starts, the bot asks which content to play with:
the base game, Prophecy of Kings, Thunder's Edge, or both expansions.

Faction and tile data lives in `src/ti4_tg_bot/data/` (one YAML file per content pack),
and tile images in `data/tiles/`.
The expansion data was generated from the [AsyncTI4 bot's data](https://github.com/AsyncTI4/TI4_map_generator_bot),
and the expansion tile images come from [KeeganW/ti4](https://github.com/KeeganW/ti4).

Not included: hyperlanes, the Wormhole Nexus, the Fracture, and the Council Keleres (Codex).
