FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
USER 10001:10001
EXPOSE 8768
HEALTHCHECK --interval=5s --timeout=2s --start-period=10s CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8768/ready',timeout=1).close()"]
ENTRYPOINT ["python","app.py","--host","0.0.0.0","--port","8768","--model","/model/model.onnx"]
CMD ["--batch","1","--wait-ms","0"]
