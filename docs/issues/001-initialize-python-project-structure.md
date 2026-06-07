# Issue 001: 初始化 Python 项目结构

## Title

初始化 Python 项目结构

## Type

AFK

## Blocked by

None - can start immediately.

## User Stories Covered

- 工程验收标准：项目采用 FastAPI 分层组织。
- 工程验收标准：关键流程必须有 pytest 覆盖。

## Background

当前项目已有 `docs/prd.md`、`docs/architecture.md`、`docs/workflow.md` 和 `AGENTS.md`，但还没有 Python 包结构、依赖声明和基础工程文件。这个 issue 只建立最小可运行项目骨架，为后续 FastAPI、数据库、Agent 和 Tool 开发提供基础。

## Scope

- 创建最小 Python 项目结构。
- 添加 `pyproject.toml`。
- 添加 `pytest.ini`。
- 创建基础 `app/` 和 `tests/` 包。
- 声明 MVP 阶段需要的核心依赖。

## Non-goals

- 不实现 FastAPI 路由。
- 不连接数据库。
- 不实现 LangGraph 工作流。
- 不创建业务模型。
- 不实现差旅业务逻辑。

## Acceptance Criteria

- [ ] 项目根目录包含 `pyproject.toml`。
- [ ] 项目根目录包含 `pytest.ini`。
- [ ] 存在 `app/__init__.py`。
- [ ] 存在 `tests/__init__.py`。
- [ ] 依赖声明包含 FastAPI、pytest、SQLAlchemy、psycopg、pydantic-settings、langgraph。
- [ ] `python -m pytest` 可以执行并通过。

## Suggested Files

- `pyproject.toml`
- `pytest.ini`
- `app/__init__.py`
- `tests/__init__.py`

## Test Requirements

- 运行 `python -m pytest`。
- 如果当前还没有测试文件，应添加一个最小 smoke test，确保 pytest 能正常发现并运行测试。

## Implementation Notes

- 只创建必要的工程入口和配置文件。
- 不要一次性创建 `app/api/`、`app/db/`、`app/agent/` 下的大量空文件。
- 依赖版本可以先使用宽松但合理的兼容范围，避免过早锁死。

