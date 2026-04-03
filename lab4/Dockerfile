# -------- Builder Stage --------
FROM python:3.13-slim AS builder

WORKDIR /app

# Install Poetry + export plugin (export is often a plugin in Poetry 2.x)
RUN pip install --no-cache-dir poetry==2.3.2 poetry-plugin-export==1.8.0

ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false

# Copy dependency files
COPY pyproject.toml poetry.lock ./

# Export only main deps to requirements.txt (no hashes keeps it simple)
RUN poetry export -f requirements.txt --only main --without-hashes -o requirements.txt


# -------- Runtime Stage --------
FROM python:3.13-slim AS runtime

WORKDIR /app

# Install runtime deps with pip (NO Poetry in runtime)
COPY --from=builder /app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt \
    && python -c "import os,shutil; site='/usr/local/lib/python3.13/site-packages'; \
    [shutil.rmtree(os.path.join(r,d), ignore_errors=True) for r,ds,fs in os.walk(site) for d in list(ds) if d == '__pycache__']; \
    [os.remove(os.path.join(r,f)) for r,ds,fs in os.walk(site) for f in fs if f.endswith(('.pyc','.pyo'))]" || true

# Copy app code + model artifact
COPY src ./src
COPY model_pipeline.pkl ./model_pipeline.pkl

EXPOSE 8000

# Healthcheck must hit /lab/health
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/lab/health').read()" || exit 1

CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]