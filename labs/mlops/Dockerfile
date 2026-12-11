FROM python:3.12-slim AS build
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY train.py .
RUN python train.py --out /build/artifacts

FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MODEL_PATH=/app/artifacts/model.json
WORKDIR /app
COPY requirements-serving.txt .
RUN pip install --no-cache-dir -r requirements-serving.txt && groupadd --gid 10001 mlapp && useradd --uid 10001 --gid 10001 --no-create-home mlapp
COPY --from=build --chown=10001:10001 /build/artifacts /app/artifacts
COPY service.py .
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=2).read()"]
CMD ["python","-m","uvicorn","service:create_app","--factory","--host","0.0.0.0","--port","8000"]
