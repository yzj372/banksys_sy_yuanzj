# 05 — CI/CD 规范

## Pipeline 工具

**GitHub Actions** — `.github/workflows/ci-cd.yml`

## Pipeline 阶段

```
Push / PR to main
      │
      ▼
┌──────────────┐
│  1. Lint     │  ruff check + ruff format --check
│     (~30s)   │
└──────┬───────┘
       │ ✅
       ▼
┌──────────────┐
│  2. Test     │  pytest -v --tb=short
│     (~30s)   │
└──────┬───────┘
       │ ✅
       ▼
┌──────────────┐
│  3. Build    │  docker build -t flask-web-service .
│     (~60s)   │
└──────────────┘
```

## 触发条件

| 事件 | 行为 |
|------|------|
| Push to `main` | 运行 Lint → Test → Build |
| PR to `main` | 运行 Lint → Test（不 Build） |

## 环境

```yaml
runs-on: ubuntu-latest
python-version: "3.11"
```

## 产物

Build 阶段成功后，Docker 镜像 tagged 为 `flask-web-service:latest`（本地仓库或后续扩展推送至 Registry）。
