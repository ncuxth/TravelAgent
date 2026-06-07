# Issue 008: 实现差旅需求解析 MVP

## Title

实现差旅需求解析 MVP

## Type

AFK

## Blocked by

- Issue 007: 定义 Pydantic Schema

## User Stories Covered

- 员工提交差旅需求。

## Background

PRD 的第一个 MVP 能力是从自然语言中提取差旅目的地、日期、天数、预算和出差目的。第一版不接 LLM，先用规则解析示例句，确保输出结构稳定、可测试。

## Scope

- 实现规则版差旅需求解析函数或 service。
- 支持示例输入：“我下周三要去北京出差两天，帮我规划行程，预算控制在 3000 元以内。”
- 返回 `TravelRequirement`。
- 对关键字段缺失返回明确错误。

## Non-goals

- 不接大模型。
- 不实现多轮对话。
- 不处理所有中文日期表达。
- 不接 FastAPI endpoint。
- 不进入 LangGraph 节点实现。

## Acceptance Criteria

- [ ] 示例句可以解析出目的地 `北京`。
- [ ] 示例句可以解析出天数 `2`。
- [ ] 示例句可以解析出预算 `3000`。
- [ ] 缺少目的地时返回明确错误。
- [ ] 缺少预算时返回明确错误。
- [ ] 解析器测试通过。

## Suggested Files

- `app/services/__init__.py`
- `app/services/travel_requirement_parser.py`
- `tests/services/test_travel_requirement_parser.py`

## Test Requirements

- 测试成功解析示例句。
- 测试缺少目的地。
- 测试缺少预算。
- 运行 `python -m pytest tests/services/test_travel_requirement_parser.py -q`。
- 运行 `python -m pytest -q`。

## Implementation Notes

- 优先规则实现，不要引入 LLM。
- 日期可以先保留为可解释字符串或基于当前日期的简单解析结果，但测试必须稳定。
- 如果使用当前日期，测试中要固定日期来源，避免测试随时间变化。

