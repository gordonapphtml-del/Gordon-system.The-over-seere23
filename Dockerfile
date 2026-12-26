FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

RUN groupadd --system app && useradd --system --gid app --uid 10001 app
COPY app_server.py index.html gordon-radar.html maes-exchange.html ./

ENV PYTHONDONTWRITEBYTECODE=1
USER 10001:10001

EXPOSE 8000
CMD ["sh", "-c", "exec python -m uvicorn app_server:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
