FROM python:3.13.11-slim

###Use UV instead of PIP (quicker)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

WORKDIR /app

ENV PATH="/app/.venv/bin:$PATH"

COPY "taxi_zone_lookup.csv" "pyproject.toml" "uv.lock" ".python-version" ./

RUN uv sync --locked
COPY pipeline.py pipeline.py

ENTRYPOINT ["uv", "run", "python", "pipeline.py"]

