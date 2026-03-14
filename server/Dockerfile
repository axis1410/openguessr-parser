FROM python:3.12-slim

WORKDIR /app

RUN pip install uv

COPY pyproject.toml .
RUN uv sync --no-dev

COPY main.py parser.py db.py config.py ./

ENV HOST=0.0.0.0
ENV PORT=8000
ENV CORS_ORIGINS="*"

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
