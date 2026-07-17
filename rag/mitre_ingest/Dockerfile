# syntax=docker/dockerfile:1.4

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install minimal system dependencies needed by some Python packages
RUN apt-get update \
	&& apt-get install -y --no-install-recommends gcc libgomp1 curl \
	&& rm -rf /var/lib/apt/lists/*

# Copy only the module requirements and source to keep build context small
COPY rag/mitre_ingest/requirements.txt ./requirements.txt
COPY rag/mitre_ingest/src ./src

# Use BuildKit pip cache mount to speed repeated builds. Enable BuildKit when building:
# DOCKER_BUILDKIT=1 docker build -t rag-mitre-ingest -f rag/mitre_ingest/Dockerfile .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --upgrade pip setuptools wheel \
    && pip install --cache-dir /root/.cache/pip -r requirements.txt

VOLUME ["/app/data"]

CMD ["python", "src/parse_enterprise_attack.py", "--help"]
