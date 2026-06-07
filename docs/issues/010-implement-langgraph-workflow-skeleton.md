# Issue 010: 实现 LangGraph 工作流骨架

## Title

实现 LangGraph 工作流骨架

## Type

AFK

## Blocked by

- Issue 008: 实现差旅需求解析 MVP
- Issue 009: 实现政策查询 Tool MVP

## User Stories Covered

- 员工提交差旅需求。
- 员工查看政策约束。
- 员工确认申请单。

## Background

`docs/workflow.md` 定义了差旅申请主链路。第一批 MVP 基础阶段只实现最小 LangGraph 骨架，让自然语言输入经过解析和政策查询后进入 `waiting_for_human_confirmation`，暂不实现完整行程规划、预算校验、审批和报销材料。

## Scope

- 定义可序列化 `TravelWorkflowState`。
- 实现 `parse_request` 节点。
- 实现 `query_policy` 节点。
- 实现 `human_confirmation` 等待节点。
- 创建 `travel_application_graph`。
- 添加工作流骨架测试。

## Non-goals

- 不实现完整行程规划。
- 不实现预算校验。
- 不实现审批流。
- 不实现报销材料生成。
- 不做数据库持久化。
- 不接 RAG。

## Acceptance Criteria

- [ ] 图可以接收 `raw_input`。
- [ ] 图执行后包含 `parsed_requirement`。
- [ ] 图执行后包含 `policy_result`。
- [ ] 图最终状态为 `waiting_for_human_confirmation`。
- [ ] 未确认前不会进入审批节点。
- [ ] 工作流状态可序列化。
- [ ] 工作流测试通过。

## Suggested Files

- `app/agent/state.py`
- `app/agent/graphs/__init__.py`
- `app/agent/graphs/travel_application_graph.py`
- `app/agent/nodes/__init__.py`
- `app/agent/nodes/parse_request.py`
- `app/agent/nodes/query_policy.py`
- `app/agent/nodes/human_confirmation.py`
- `tests/agent/graphs/test_travel_application_graph.py`

## Test Requirements

- 测试正常执行到 `waiting_for_human_confirmation`。
- 测试状态可 JSON 序列化。
- 测试未确认前不存在审批结果。
- 运行 `python -m pytest tests/agent/graphs/test_travel_application_graph.py -q`。
- 运行 `python -m pytest -q`。

## Implementation Notes

- 这是工作流骨架 issue，不要扩大到审批、RAG 或数据库持久化。
- 节点输入输出必须结构化。
- 如果 LangGraph 的中断机制还不需要真实接入，可以先用显式状态值表达等待人工确认。

