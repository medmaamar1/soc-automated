# syntax=docker/dockerfile:1.4

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libgomp1 curl \
    && rm -rf /var/lib/apt/lists/*

COPY rag/kev/requirements.txt ./requirements.txt
COPY rag/kev/src ./src

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --upgrade pip setuptools wheel \
    && pip install --cache-dir /root/.cache/pip -r requirements.txt

VOLUME ["/app/data"]

CMD ["python", "src/download_kev.py", "--help"]
