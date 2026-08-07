FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DOCKER_CONTAINER=1 \
    GRADIO_SERVER_NAME=0.0.0.0 \
    GRADIO_SERVER_PORT=7870 \
    UV_PYTHON_INSTALL_DIR=/opt/uv-python \
    UV_CACHE_DIR=/tmp/uv-cache \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl git ffmpeg build-essential libsndfile1 libgl1 libgomp1 libportaudio2 \
    && rm -rf /var/lib/apt/lists/*

RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH=/root/.local/bin:$PATH

COPY pyproject.toml uv.lock* ./
COPY app ./app
COPY src ./src
COPY third_party ./third_party
COPY cosyvoice ./cosyvoice
COPY start-abus.py ./start-abus.py
COPY start-voice.py ./start-voice.py
COPY one_click.py ./one_click.py
COPY README.md ./README.md

RUN uv venv /opt/venv && uv sync --frozen --extra cpu --no-dev

EXPOSE 7870

CMD ["bash", "-lc", "/opt/venv/bin/python start-abus.py voice && /opt/venv/bin/python start-voice.py"]
