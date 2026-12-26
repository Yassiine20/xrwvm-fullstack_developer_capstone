FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/public public
COPY frontend/src src
RUN npm run build

FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 SQLITE_PATH=/data/db.sqlite3
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY manage.py ./
COPY djangoproj djangoproj
COPY djangoapp djangoapp
COPY database/data/car_records.json database/data/
COPY frontend/static frontend/static
COPY --from=ui /ui/build frontend/build
RUN python manage.py collectstatic --noinput && mkdir /data && chown 10001:10001 /data
ENV DJANGO_DEBUG=0
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=5s --start-period=15s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/djangoapp/health')"
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn --no-control-socket --bind 0.0.0.0:8000 --threads 4 --timeout 90 djangoproj.wsgi:application"]
