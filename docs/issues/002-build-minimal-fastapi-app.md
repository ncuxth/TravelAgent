# Issue 002: 搭建 FastAPI 最小应用

## Title

搭建 FastAPI 最小应用

## Type

AFK

## Blocked by

- Issue 001: 初始化 Python 项目结构

## User Stories Covered

- 工程验收标准：项目采用 FastAPI 分层组织。

## Background

架构文档要求 FastAPI 层只处理 HTTP 输入输出、依赖注入和状态码。当前阶段只需要一个最小应用证明 FastAPI 项目可以启动和测试，不进入差旅业务接口。

## Scope

- 创建 FastAPI app。
- 添加 `GET /health` 健康检查接口。
- 添加对应测试。

## Non-goals

- 不实现 `/api/v1/travel-requests`。
- 不创建 Service 层。
- 不接数据库 Session。
- 不编排 LangGraph。

## Acceptance Criteria

- [ ] `app/main.py` 中可以导入 FastAPI app。
- [ ] `GET /health` 返回 HTTP 200。
- [ ] `GET /health` 返回 `{"status": "ok"}`。
- [ ] FastAPI `TestClient` 测试通过。

## Suggested Files

- `app/main.py`
- `tests/test_health.py`

## Test Requirements

- 运行 `python -m pytest tests/test_health.py -q`。
- 运行 `python -m pytest -q`。

## Implementation Notes

- `main.py` 保持极简。
- 不要在 health endpoint 中读取数据库或配置。
- 不要提前创建复杂 API router 树。

