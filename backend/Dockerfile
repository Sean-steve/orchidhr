FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends clamav && rm -rf /var/lib/apt/lists/* && useradd --system --uid 10001 --create-home orchid
COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY . /app
RUN python scripts/build_site.py && python scripts/check_site.py && chown -R orchid:orchid /app
USER orchid
WORKDIR /app/backend
EXPOSE 8000
CMD ["gunicorn","orchid.wsgi:application","--bind","0.0.0.0:8000","--workers","2","--timeout","65"]
