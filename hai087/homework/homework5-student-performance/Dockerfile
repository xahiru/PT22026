FROM python:3.11-slim

WORKDIR /app

# Optional: pass a PyPI mirror at build time with --build-arg PIP_INDEX_URL=...
ARG PIP_INDEX_URL=https://pypi.org/simple

COPY requirements.txt .
RUN pip install --no-cache-dir -i $PIP_INDEX_URL -r requirements.txt

COPY train.py app.py ./
RUN python train.py

ENV PYTHONUNBUFFERED=1
EXPOSE 5000
CMD ["python", "app.py"]
