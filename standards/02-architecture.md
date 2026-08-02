# 02 — 架构设计

## 系统架构

```
Client (Browser / curl / K8s Probe)
        │
        ▼
┌───────────────────┐
│   Flask (8003)    │
│  ┌─────────────┐  │
│  │ GET /       │──┼──► {"message":"Hello, Flask!","version":"1.0.0"}
│  │ GET /health │──┼──► {"status":"ok"}
│  └─────────────┘  │
└───────────────────┘
```

## 路由表

| 方法 | 路径 | 状态码 | 响应体 |
|------|------|--------|--------|
| GET | `/` | 200 | `{"message": "Hello, Flask!", "version": "1.0.0"}` |
| POST/PUT/DELETE | `/` | 405 | `{"error": "Method Not Allowed"}` |
| GET | `/health` | 200 | `{"status": "ok"}` |
| POST/PUT/DELETE | `/health` | 405 | `{"error": "Method Not Allowed"}` |

## 模块划分

单文件架构，无需拆分模块：

```
app.py
├── create_app()          # Flask 应用工厂
├── @app.route("/")       # 欢迎接口
├── @app.route("/health") # 健康检查
└── if __name__ == "__main__"  # 启动入口
```

## 设计决策

| 决策 | 理由 |
|------|------|
| 应用工厂模式 `create_app()` | 便于测试时创建独立实例 |
| 单文件 `app.py` | 项目极简，拆分反而增加复杂度 |
| `0.0.0.0:8003` | 容器内必须监听 0.0.0.0 才能被外部访问 |
| 无配置文件 | 项目最小化，端口硬编码在 app.py |
