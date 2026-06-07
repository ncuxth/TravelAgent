# Issue 005: 建立 SQLAlchemy 数据库连接骨架

## Title

建立 SQLAlchemy 数据库连接骨架

## Type

AFK

## Blocked by

- Issue 001: 初始化 Python 项目结构
- Issue 004: 建立配置管理模块

## User Stories Covered

- 工程验收标准：PostgreSQL 表设计能表达核心差旅流程。

## Background

架构文档要求 PostgreSQL + SQLAlchemy。MVP 基础阶段先建立可测试的 SQLAlchemy Base、engine 和 session factory，不要求真实 PostgreSQL 服务已经运行。

## Scope

- 创建 SQLAlchemy Declarative Base。
- 创建 engine factory。
- 创建 session factory。
- 提供 FastAPI 可用的 session dependency 或基础 session provider。
- 添加不依赖真实 PostgreSQL 的测试。

## Non-goals

- 不创建业务表。
- 不写 Alembic 迁移。
- 不要求连接真实 PostgreSQL。
- 不实现 Repository。

## Acceptance Criteria

- [ ] `Base` 可被 SQLAlchemy model 继承。
- [ ] 可基于配置创建 engine。
- [ ] 可创建 session factory。
- [ ] 测试中可用 SQLite 内存库创建 metadata。
- [ ] 数据库骨架测试通过。

## Suggested Files

- `app/db/__init__.py`
- `app/db/base.py`
- `app/db/session.py`
- `tests/db/test_session.py`

## Test Requirements

- 使用 SQLite 内存库测试 engine 和 session。
- 运行 `python -m pytest tests/db/test_session.py -q`。
- 运行 `python -m pytest -q`。

## Implementation Notes

- 生产默认配置可以保留 PostgreSQL URL。
- 测试不要依赖本机 PostgreSQL。
- 不要把模型定义塞进 `session.py`。

