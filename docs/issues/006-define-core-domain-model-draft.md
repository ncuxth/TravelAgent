# Issue 006: 定义核心领域模型草案

## Title

定义核心领域模型草案

## Type

AFK

## Blocked by

- Issue 005: 建立 SQLAlchemy 数据库连接骨架

## User Stories Covered

- 员工提交差旅需求。
- 员工查看政策约束。
- 工程验收标准：工作流状态、工具调用日志可审计。

## Background

架构文档列出多张表，但第一批 issue 不应一次性实现全部数据库模型。此 issue 只定义后续 MVP 链路必需的最小模型草案。

## Scope

- 定义 `User`。
- 定义 `TravelRequest`。
- 定义 `WorkflowRun`。
- 定义 `ToolCallLog`。
- 添加 metadata 创建测试。

## Non-goals

- 不定义全部 9 张表。
- 不实现审批、报销、人工确认表。
- 不写 Repository。
- 不写 Alembic 迁移。
- 不实现业务查询。

## Acceptance Criteria

- [ ] 四个模型都继承 `Base`。
- [ ] 每个模型有明确 `__tablename__`。
- [ ] `TravelRequest` 包含原始输入、目的地、日期、预算和状态相关字段。
- [ ] `WorkflowRun` 包含当前节点、状态、状态 JSON 和 trace id。
- [ ] `ToolCallLog` 包含工具名、输入输出 JSON、状态、耗时和错误字段。
- [ ] SQLite metadata 创建测试通过。

## Suggested Files

- `app/db/models/__init__.py`
- `app/db/models/user.py`
- `app/db/models/travel_request.py`
- `app/db/models/workflow_run.py`
- `app/db/models/tool_call_log.py`
- `tests/db/models/test_models.py`

## Test Requirements

- 使用 SQLite 内存库运行 `Base.metadata.create_all()`。
- 验证关键表名存在。
- 验证关键字段存在。
- 运行 `python -m pytest tests/db/models/test_models.py -q`。
- 运行 `python -m pytest -q`。

## Implementation Notes

- 状态字段先使用字符串，不要过早引入复杂状态机。
- JSON 字段使用 SQLAlchemy JSON 类型。
- 不要把模型和 Pydantic schema 混在同一个文件。

