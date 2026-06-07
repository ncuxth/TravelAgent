# Issue 007: 定义 Pydantic Schema

## Title

定义 Pydantic Schema

## Type

AFK

## Blocked by

- Issue 001: 初始化 Python 项目结构

## User Stories Covered

- 员工提交差旅需求。
- 员工进行预算校验。
- 员工确认申请单。

## Background

API、Service 和 Agent 状态需要稳定的结构化数据。此 issue 先定义差旅需求解析和申请草稿相关的基础 Pydantic schema，为后续解析器和工作流提供输入输出边界。

## Scope

- 定义差旅需求输入 schema。
- 定义解析后的差旅需求 schema。
- 定义政策摘要 schema。
- 定义预算结果 schema。
- 定义申请草稿 schema。
- 添加 schema 校验测试。

## Non-goals

- 不实现 FastAPI endpoint。
- 不实现差旅需求解析逻辑。
- 不实现数据库模型。
- 不定义完整审批和报销材料 schema。

## Acceptance Criteria

- [ ] `TravelRequestInput` 能表达自然语言输入。
- [ ] `TravelRequirement` 包含目的地、出发地、开始日期、天数、预算、出差目的。
- [ ] `PolicySummary` 能表达命中政策和限制。
- [ ] `BudgetResult` 能表达总费用、是否通过和原因。
- [ ] `TravelApplicationDraft` 能组合需求、政策和预算结果。
- [ ] 非法天数或预算会校验失败。
- [ ] schema 测试通过。

## Suggested Files

- `app/schemas/__init__.py`
- `app/schemas/travel_request.py`
- `tests/schemas/test_travel_request_schema.py`

## Test Requirements

- 测试合法样例。
- 测试非法天数。
- 测试非法预算。
- 运行 `python -m pytest tests/schemas/test_travel_request_schema.py -q`。
- 运行 `python -m pytest -q`。

## Implementation Notes

- 字段名应与 `docs/workflow.md` 的状态字段保持一致。
- schema 与 SQLAlchemy model 分开。
- 不要在 schema 中写业务解析逻辑。

