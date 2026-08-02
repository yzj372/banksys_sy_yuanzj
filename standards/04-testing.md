# 04 — 测试规范

## 测试框架

**pytest** — Python 标准测试框架。

## 测试结构

```
tests/
├── __init__.py        # 空文件，使 tests 成为 package
└── test_app.py        # 所有测试用例
```

## 测试策略

| 层级 | 工具 | 覆盖内容 |
|------|------|----------|
| 单元测试 | pytest + Flask test client | 路由响应、状态码、响应体 |
| 集成测试 | pytest + Flask test client | 完整请求-响应链 |

> 项目极简，无需 mock 或 fixture 工厂，直接使用 `app.test_client()`。

## 必须覆盖的测试用例

```python
# test_app.py


def test_index_returns_200():
    """GET / → 200 + JSON 欢迎消息"""


def test_index_returns_correct_json():
    """GET / → 验证 message 和 version 字段"""


def test_index_method_not_allowed():
    """POST / → 405"""


def test_health_returns_200():
    """GET /health → 200 + {"status":"ok"}"""


def test_health_method_not_allowed():
    """POST /health → 405"""
```

## 运行测试

```bash
pytest -v                    # 详细输出
pytest --cov=app --cov-report=term  # 覆盖率（可选）
```

## 覆盖率要求

- 行覆盖率 ≥ 90%
- 分支覆盖率 ≥ 80%

## CI 中的测试

```bash
pytest -v --tb=short
```

失败时非零退出码，阻塞 Pipeline 后续阶段。
