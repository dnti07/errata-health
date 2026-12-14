FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ERRATA_DB=/state/errata.db
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --requirement requirements.txt \
    && groupadd --gid 10001 exercise && useradd --uid 10001 -g exercise --no-create-home exercise \
    && mkdir /state && chown exercise:exercise /state
COPY backend ./backend
COPY services ./services
COPY frontend/dist ./frontend/dist
USER 10001:10001
EXPOSE 8000
CMD ["python","-m","uvicorn","backend.app.main:create_app","--factory","--host","0.0.0.0","--port","8000","--no-proxy-headers","--no-access-log"]

