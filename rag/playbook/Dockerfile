# syntax=docker/dockerfile:1.4

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install minimal system dependencies needed by some Python packages
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libgomp1 curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and source
COPY rag/playbook/requirements.txt ./requirements.txt
COPY rag/playbook/src ./src

# Install Python deps (use BuildKit cache if available)
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --upgrade pip setuptools wheel \
    && pip install --cache-dir /root/.cache/pip -r requirements.txt

VOLUME ["/app/data"]

CMD ["python", "src/download_playbooks.py", "--help"]
