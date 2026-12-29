FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY templates ./templates
# Copied last, so a changed delay rebuilds in seconds
COPY RESPONSE_DELAY .

USER nobody
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--threads", "8", "--worker-tmp-dir", "/dev/shm", "app:app"]
