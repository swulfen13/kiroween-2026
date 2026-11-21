# Sandbox für fremden Code: Projekt-venv entsteht zur Laufzeit in /work/.pg-venv,
# die Analyse-Werkzeuge leben getrennt in /opt/tools (sonst crasht pip-audit bei alten urllib3).
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* \
 && python -m venv /opt/tools \
 && /opt/tools/bin/pip install --no-cache-dir pip-audit vulture \
 && useradd -m ghost
USER ghost
WORKDIR /work
