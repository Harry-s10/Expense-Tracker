FROM python:3.12-slim
RUN apt-get update && apt-get install -y curl unzip && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app
USER app
COPY uv.lock .
RUN uv pip install --system reflex
COPY . .
RUN reflex init
RUN mkdir -p /app/data
EXPOSE 3000 8000
CMD [ "sh", "-c", "reflex db migrate && reflex run --env prod"]
