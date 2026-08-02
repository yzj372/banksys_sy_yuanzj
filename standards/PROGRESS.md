# PROGRESS — 进度跟踪

> 状态：🟡 规划中 | 🟢 进行中 | ✅ 完成 | ❌ 阻塞

---

## TODO（待开始）

_暂无_

---

## DOING（进行中）

_暂无_

---

## DONE（已完成）

| # | 任务 | 关联 US | 验证结果 |
|---|------|---------|----------|
| 1 | 搭建项目骨架（目录结构、`pyproject.toml`、`requirements.txt`、`app.py` 入口） | US-10 | ✅ 项目结构就绪 |
| 2 | 实现 `src/data_loader.py`：加载 train.csv + test.csv，数据预处理、统计函数 | US-01, US-06 | ✅ 13 条测试通过 |
| 3 | 实现数据分析页面 — 数据总览 + 缺失值 + 目标变量分布 + 数值特征分布 + 类别特征分析 + 相关性热力图 + 交互筛选 | US-01~06 | ✅ 全部图表渲染正常 |
| 4 | 实现 `src/model.py`：预处理管道 + RandomForest 训练 + 评估 + 保存/加载 | US-07 | ✅ 9 条测试通过 |
| 5 | 实现 `src/train.py`：离线训练脚本，输出 `model/model.pkl` | US-07 | ✅ Accuracy 0.859, ROC AUC 0.891 |
| 6 | 实现 `src/predictor.py`：模型加载 + 单条预测 + 批量预测接口 | US-08, US-09 | ✅ 8 条测试通过 |
| 7 | 实现在线预测页面 — 特征输入表单 + 预测结果 + 批量预测上传/下载 | US-08, US-09 | ✅ Streamlit 两 Tab 渲染正常 |
| 8 | 编写测试：`test_data_loader.py` (13) + `test_model.py` (11) + `test_predictor.py` (9) | US-12 | ✅ 33 条测试全部通过 (6.92s) |
| 9 | 配置 Ruff：`pyproject.toml`，`ruff check` 零错误 + `ruff format` 通过 | US-13 | ✅ All checks passed; 19 files formatted |
| 10 | 编写 `Dockerfile` + `.dockerignore` | US-11 | ✅ 文件已创建 |
| 11 | 编写 `.github/workflows/ci-cd.yml`（lint → test → build） | US-14 | ✅ 文件已创建 |
| 12 | 全链路验证：ruff → pytest → model training → Docker build | US-11, US-14 | ✅ CI/CD 全链路绿 (Run #30729092112) |

---

## 阻塞项

_暂无_

---

## 里程碑

| 里程碑 | 目标日期 | 状态 |
|--------|----------|------|
| M1 — 数据分析页面可用（US-01 ~ US-06） | 2026-08-02 | ✅ |
| M2 — 模型训练 + 在线预测可用（US-07, US-08） | 2026-08-02 | ✅ |
| M3 — 批量预测可用（US-09） | 2026-08-02 | ✅ |
| M4 — 测试全部通过（US-12） | 2026-08-02 | ✅ — 33 passed |
| M5 — Docker 构建 + CI/CD 全链路绿（US-11, US-14） | 2026-08-02 | ✅ |

---

_最后更新：2026-08-02_
