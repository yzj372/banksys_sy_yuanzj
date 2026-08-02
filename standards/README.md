# Project Standards

本目录包含项目的完整规范文档体系。每个文件定义一类规范，按编号顺序阅读。

## 文件索引

| 文件 | 说明 |
|------|------|
| `00-project-context.md` | 项目上下文：背景、技术栈、架构概览 |
| `01-requirements.md` | 需求规格：用户故事 + 验收标准 |
| `02-architecture.md` | 架构设计：模块划分、路由、数据流 |
| `03-coding-standards.md` | 编码规范：命名、格式、Ruff 规则 |
| `04-testing.md` | 测试规范：pytest 策略、覆盖率要求 |
| `05-ci-cd.md` | CI/CD 规范：Pipeline 阶段、Docker 构建 |
| `06-deployment.md` | 部署规范：容器化、健康检查、日志 |
| `PROGRESS.md` | 进度跟踪：TODO / DOING / DONE |

## 使用方式

1. 新成员入职：按顺序阅读 00 → 06
2. 开发前：查阅对应规范文件
3. Code Review：对照 03 编码规范和 04 测试规范
4. 每日站会：更新 `PROGRESS.md`

## 维护原则

- 规范变更需 PR + Review
- 重大架构调整需更新 00 和 02
- 每次发版同步更新 PROGRESS.md
