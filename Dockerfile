FROM python:3.11-slim

WORKDIR /app

# Install uv for fast dependency resolution
RUN pip install uv

# Copy dependency files first (cache layer)
COPY pyproject.toml .
RUN uv sync --no-dev

# Copy project code
COPY . .

# Create data directory for SQLite
RUN mkdir -p data logs

# Default to paper mode — override via Railway env var
ENV BOT_MODE=paper
ENV LOG_LEVEL=INFO

CMD ["uv", "run", "python", "-m", "src.main", "--mode", "paper"]
