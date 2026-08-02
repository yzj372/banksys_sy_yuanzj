# 03 — 编码规范

## 语言版本

Python 3.11

## 格式化

使用 **Ruff** 作为唯一 linter + formatter：

```bash
ruff check .        # lint 检查
ruff format --check .  # 格式检查
ruff format .        # 自动格式化
```

### Ruff 配置（`pyproject.toml`）

```toml
[tool.ruff]
target-version = "py311"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

## 命名规范

| 类型 | 规范 | 示例 |
|------|------|------|
| 模块 / 文件 | `snake_case` | `app.py`, `test_app.py` |
| 函数 | `snake_case` | `create_app()`, `test_health()` |
| 变量 | `snake_case` | `response`, `client` |
| 常量 | `UPPER_SNAKE` | `APP_VERSION` |

## 类型注解

不强制，保持简单。如需类型注解，使用 Python 3.11 原生语法。

## 代码组织

```python
# 1. imports（标准库 → 第三方 → 本地）
import json
from flask import Flask

# 2. 常量
APP_VERSION = "1.0.0"


# 3. 工厂函数
def create_app(): ...


# 4. 路由
@app.route("/")
def index(): ...


# 5. 入口
if __name__ == "__main__":
    ...
```
