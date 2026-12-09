FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
RUN mkdir /data && useradd --system --uid 10001 clarivest && chown clarivest /data
USER clarivest
ENV DATABASE_PATH=/data/clarivest.sqlite3
EXPOSE 8000
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]
