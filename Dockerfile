FROM ghcr.io/astral-sh/uv:python3.10-bookworm-slim

# git lets hatch-vcs derive the version from the copied .git directory
RUN apt-get update -y && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /ti4-tg-bot

# Install dependencies first, for better layer caching
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --all-extras --no-install-project

COPY . .
RUN uv sync --locked --no-dev --all-extras

ENTRYPOINT ["uv", "run", "--no-sync", "ti4tg"]
