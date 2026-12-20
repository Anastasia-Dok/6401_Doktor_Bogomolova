FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY notification_service/requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY notification_service ./notification_service

EXPOSE 8001

CMD ["python", "-m", "notification_service.main"]