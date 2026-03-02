FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir "requests==2.31.0"

COPY trap_listener/ .

CMD ["python", "listener.py"]
