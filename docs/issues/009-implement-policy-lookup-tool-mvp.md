# Issue 009: 实现政策查询 Tool MVP

## Title

实现政策查询 Tool MVP

## Type

AFK

## Blocked by

- Issue 007: 定义 Pydantic Schema

## User Stories Covered

- 员工查看政策约束。

## Background

Tool Calling 是差旅 Agent 的核心能力之一。MVP 阶段政策查询先使用本地模拟数据，不接 pgvector、不查真实数据库，重点是建立清晰的 Tool 输入输出边界。

## Scope

- 实现 `PolicyLookupTool`。
- 定义 Tool 输入 schema。
- 定义 Tool 输出 schema。
- 使用本地模拟政策数据返回政策摘要。
- 添加 Tool 单元测试。

## Non-goals

- 不接 pgvector。
- 不实现 RAG。
- 不读取真实数据库。
- 不写 Tool 调用日志持久化。
- 不实现审批逻辑。

## Acceptance Criteria

- [ ] Tool 输入包含城市、职级、费用类型。
- [ ] 北京普通员工住宿标准可以返回固定模拟结果。
- [ ] 未命中政策时返回结构化未命中结果。
- [ ] 非法输入有明确校验或错误返回。
- [ ] Tool 不修改工作流状态。
- [ ] Tool 测试通过。

## Suggested Files

- `app/agent/__init__.py`
- `app/agent/tools/__init__.py`
- `app/agent/tools/policy_tools.py`
- `tests/agent/tools/test_policy_tools.py`

## Test Requirements

- 测试政策命中。
- 测试政策未命中。
- 测试非法输入。
- 运行 `python -m pytest tests/agent/tools/test_policy_tools.py -q`。
- 运行 `python -m pytest -q`。

## Implementation Notes

- Tool 返回结构化数据，不返回长段自然语言。
- Tool 不直接读取当前用户权限。
- MVP 模拟数据应小而明确，不要建立复杂政策引擎。

