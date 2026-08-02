# 00 — 项目上下文

## 项目名称

`banksys_sy_yuanzj`

## 项目简介

一个基于 Streamlit 的银行营销数据分析与认购预测 Web 应用。包含两大功能模块：(1) 交互式数据分析看板，(2) 基于离线训练的机器学习模型，通过用户点选输入特征，实时预测客户是否会认购定期存款。

## 业务背景

葡萄牙某银行通过电话营销推广定期存款产品。营销团队需要了解哪些因素影响客户认购决策，并希望在新一轮营销活动前，能够对目标客户进行预判。本系统基于历史营销数据（`train.csv`，含 `subscribe` 标签），提供数据探索分析和在线预测两大能力，帮助营销团队做出数据驱动的决策。

### 数据集字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `age` | 数值 | 年龄 |
| `job` | 类别 | 职业（admin. / blue-collar / entrepreneur / ...） |
| `marital` | 类别 | 婚姻状况（married / single / divorced） |
| `education` | 类别 | 教育水平（basic.4y ~ university.degree） |
| `default` | 类别 | 是否有信用违约（yes / no / unknown） |
| `housing` | 类别 | 是否有住房贷款（yes / no / unknown） |
| `loan` | 类别 | 是否有个人贷款（yes / no / unknown） |
| `contact` | 类别 | 联系方式（cellular / telephone） |
| `month` | 类别 | 最后联系月份 |
| `day_of_week` | 类别 | 最后联系星期 |
| `duration` | 数值 | 最后联系通话时长（秒） |
| `campaign` | 数值 | 本次营销活动期间联系次数 |
| `pdays` | 数值 | 上次营销活动后间隔天数（999 = 之前未联系过） |
| `previous` | 数值 | 本次活动前联系次数 |
| `poutcome` | 类别 | 上次营销活动结果（success / failure / nonexistent） |
| `emp_var_rate` | 数值 | 就业变化率（季度指标） |
| `cons_price_index` | 数值 | 消费者物价指数（月度指标） |
| `cons_conf_index` | 数值 | 消费者信心指数（月度指标） |
| `lending_rate3m` | 数值 | 银行间 3 个月拆借利率（日指标） |
| `nr_employed` | 数值 | 雇员人数（季度指标） |
| `subscribe` | 二分类 | 是否认购定期存款（yes / no）— **目标变量** |

## 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 语言 | Python | 3.11 |
| Web 框架 | Streamlit | latest stable |
| 数据处理 | pandas, numpy | latest stable |
| 可视化 | plotly / matplotlib | latest stable |
| 机器学习 | scikit-learn | latest stable |
| 测试 | pytest | latest stable |
| Lint / 格式化 | Ruff | latest stable |
| 容器化 | Docker | latest stable |
| CI/CD | GitHub Actions | — |

## 架构概览

```
┌──────────────────────────────────────────────────────┐
│              Streamlit App (8888)                     │
│                                                       │
│  ┌─────────────────────┐  ┌────────────────────────┐ │
│  │  数据分析页面 (Tab 1) │  │  在线预测页面 (Tab 2)    │ │
│  │                      │  │                        │ │
│  │  • 数据概览          │  │  • 特征输入表单          │ │
│  │  • 分布可视化        │  │  • 模型预测结果          │ │
│  │  • 相关性分析        │  │  • 预测概率展示          │ │
│  │  • 交互式筛选        │  │  • 批量预测（可选）       │ │
│  └─────────────────────┘  └────────────────────────┘ │
│                                                       │
│  ┌──────────────────────────────────────────────────┐ │
│  │               共享层                               │ │
│  │  • 数据加载模块 (src/data_loader.py)               │ │
│  │  • 模型管理模块 (src/model.py)                     │ │
│  │  • 预测服务模块 (src/predictor.py)                 │ │
│  └──────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────┘
```

## 端口

所有环境统一使用 **8888** 端口。

## 项目结构（规划）

```
banksys_sy_yuanzj/
├── app.py                     # Streamlit 应用入口
├── src/
│   ├── __init__.py
│   ├── data_loader.py         # 数据加载与预处理
│   ├── model.py               # 模型训练、保存、加载
│   └── predictor.py           # 预测服务接口
├── model/
│   └── model.pkl              # 训练好的模型文件（离线训练产出）
├── data/
│   ├── train.csv              # 训练数据
│   └── test.csv               # 测试数据（无标签，批量预测用）
├── requirements.txt           # Python 依赖
├── Dockerfile                 # Docker 构建文件
├── .dockerignore
├── .github/
│   └── workflows/
│       └── ci-cd.yml          # GitHub Actions CI/CD
├── tests/
│   ├── __init__.py
│   ├── test_data_loader.py    # 数据加载测试
│   ├── test_model.py          # 模型训练测试
│   └── test_predictor.py      # 预测服务测试
├── notebooks/
│   └── train_model.ipynb      # 离线训练 Notebook（可选）
├── standards/                 # 项目规范（本目录）
│   ├── README.md
│   ├── 00-project-context.md
│   ├── 01-requirements.md
│   ├── 02-architecture.md
│   ├── 03-coding-standards.md
│   ├── 04-testing.md
│   ├── 05-ci-cd.md
│   └── 06-deployment.md
└── PROGRESS.md
```

## 两大功能概述

### 功能一：交互式数据分析

- 数据总览：行数、列数、缺失值、数据类型
- 目标变量分布：认购 vs 未认购占比
- 数值特征分布直方图 / 箱线图
- 类别特征柱状图与认购率对比
- 相关性热力图
- 交互式筛选：按职业、年龄、月份等维度切片查看

### 功能二：在线预测系统

- **离线训练**：使用 `train.csv` 训练二分类模型（逻辑回归 / 随机森林 / XGBoost 等），模型保存至 `model/model.pkl`
- **在线预测**：用户在 Streamlit 页面通过下拉菜单、滑块、单选按钮等形式输入客户特征，点击"预测"按钮后展示：
  - 是否会认购（是 / 否）
  - 认购概率（置信度百分比）
  - 关键影响因素（特征重要性或 SHAP 解释，可选）

## 仓库与容器

| 属性 | 值 |
|------|-----|
| 仓库名称 | `banksys_sy_yuanzj` |
| Docker 镜像名称 | `banksys_sy_yuanzj` |
| Docker 容器名称 | `banksys_sy_yuanzj` |
| 仓库性质 | 开源 |

## 约束条件

1. **Python 3.11** — 必须与此版本兼容
2. **端口固定** — 8888，不可配置
3. **Streamlit** — Web 框架使用 Streamlit（非 Flask）
4. **模型离线训练** — 模型训练不放在 Web 应用中，训练脚本独立运行，模型文件作为产物加载
5. **表单点选输入** — 预测页面必须使用下拉菜单、滑块等交互组件，不允许自由文本输入
