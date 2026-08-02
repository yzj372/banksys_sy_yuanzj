FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制源码
COPY app.py .
COPY src/ ./src/
COPY model/ ./model/
COPY data/ ./data/

EXPOSE 8888

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8888/_stcore/health')" || exit 1

CMD ["streamlit", "run", "app.py", "--server.port=8888", "--server.address=0.0.0.0"]
