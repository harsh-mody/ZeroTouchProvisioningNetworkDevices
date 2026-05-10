FROM python:3.11-slim

WORKDIR /app

COPY backend/pyproject.toml .
RUN pip install -e "."

COPY backend .
COPY deploy/entrypoint.sh /app/entrypoint.sh

RUN chmod +x /app/entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
