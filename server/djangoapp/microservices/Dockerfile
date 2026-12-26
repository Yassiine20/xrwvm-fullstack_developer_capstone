FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY sentiment sentiment
USER 10001:10001
EXPOSE 5050
HEALTHCHECK --interval=10s --timeout=5s --start-period=15s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5050/')"
CMD ["gunicorn", "--no-control-socket", "--bind", "0.0.0.0:5050", "--threads", "4", "app:app"]
