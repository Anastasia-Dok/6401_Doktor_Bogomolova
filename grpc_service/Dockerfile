FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# gRPC-сервис импортирует и app.*, и grpc_service.*
COPY app ./app
COPY grpc_service ./grpc_service

EXPOSE 50051

CMD ["python", "-m", "grpc_service.server"]