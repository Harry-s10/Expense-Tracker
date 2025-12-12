FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs \
    npm \
    curl \
    unzip \
    # Add more packages here
    && rm -rf /var/lib/apt/lists/*
ENV UV_NO_DEV=1
WORKDIR /app
COPY . /app
RUN uv sync --locked
RUN uv run reflex init
EXPOSE 3000
CMD ["uv", "run", "reflex", "run"]
