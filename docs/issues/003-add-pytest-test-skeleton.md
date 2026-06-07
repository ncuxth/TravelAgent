# Issue 003: 添加 pytest 测试骨架

## Title

添加 pytest 测试骨架

## Type

AFK

## Blocked by

- Issue 001: 初始化 Python 项目结构
- Issue 002: 搭建 FastAPI 最小应用

## User Stories Covered

- 工程验收标准：关键流程必须有 pytest 覆盖。

## Background

`AGENTS.md` 要求每次改动后运行 pytest。为了让后续 issue 都能独立验证，需要一个稳定的测试骨架和可复用的 FastAPI client fixture。

## Scope

- 添加 pytest 公共配置。
- 添加 FastAPI `TestClient` fixture。
- 添加最小 smoke test。
- 确保测试命令稳定。

## Non-goals

- 不写数据库集成测试。
- 不写 Agent 工作流测试。
- 不引入真实 PostgreSQL。
- 不测试业务流程。

## Acceptance Criteria

- [ ] `tests/conftest.py` 提供可复用的 `client` fixture。
- [ ] smoke test 能证明测试环境可运行。
- [ ] health endpoint 测试继续通过。
- [ ] `python -m pytest -q` 通过。

## Suggested Files

- `tests/conftest.py`
- `tests/test_smoke.py`
- `tests/test_health.py`
- `pytest.ini`

## Test Requirements

- 运行 `python -m pytest -q`。

## Implementation Notes

- 如果 Issue 002 已经创建 `TestClient`，本 issue 应把重复 client 创建收敛到 fixture。
- 不要引入测试数据库 fixture；数据库测试在后续 issue 单独处理。

