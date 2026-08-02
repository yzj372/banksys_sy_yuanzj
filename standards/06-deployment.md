# 06 — 部署规范

## 容器化

### Dockerfile 规范

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8003
CMD ["python", "app.py"]
```

### .dockerignore

```
__pycache__/
*.pyc
.env
.git/
tests/
standards/
PROGRESS.md
```

## 本地运行

```bash
# 直接运行
python app.py

# Docker 运行
docker build -t flask-web-service .
docker run -p 8003:8003 flask-web-service
```

## 健康检查

容器内健康检查使用 `/health` 接口：

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8003/health')" || exit 1
```

## 端口

| 环境 | 端口 |
|------|------|
| 本地开发 | `8003` |
| Docker 容器内 | `8003` |
| 宿主机映射 | `8003:8003` |

## 日志

Flask 默认输出到 stdout/stderr，Docker 通过 `docker logs` 收集。
