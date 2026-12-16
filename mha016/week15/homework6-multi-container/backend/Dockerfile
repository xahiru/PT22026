FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Dedicated non-root user that owns the application code.
RUN groupadd --gid 10001 appuser \
    && useradd --uid 10001 --gid appuser --create-home --shell /usr/sbin/nologin appuser

# Install dependencies first so Docker can cache this layer between code changes.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py ./
RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 5000

# Gunicorn is the production WSGI server. --preload runs the database startup
# retry once in the master process; the access log goes to stdout so it is
# visible through `docker compose logs backend`.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--threads", "2", "--preload", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
