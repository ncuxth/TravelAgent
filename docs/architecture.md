# 差旅 Agent 架构设计

## 1. 设计假设

- 第一版只做后端 API 和 Agent 工作流，不做前端页面。
- 外部交通、酒店、审批、报销系统在 MVP 中都使用本地模拟 Tool。
- 差旅政策先支持结构化查询，后续再接入 pgvector 做政策 RAG。
- 人工确认必须是工作流中的显式暂停节点，而不是接口层的普通参数。
- 权限控制从第一版开始建模，但不实现复杂企业 SSO。

## 2. Python 项目架构

建议目录结构：

```text
travel-agent/
  app/
    __init__.py
    main.py
    api/
      __init__.py
      deps.py
      routers/
        __init__.py
        travel_requests.py
        approvals.py
        workflows.py
    core/
      __init__.py
      config.py
      security.py
      observability.py
    db/
      __init__.py
      base.py
      session.py
      models/
        __init__.py
        user.py
        travel_request.py
        policy.py
        approval.py
        workflow_run.py
        tool_call_log.py
      repositories/
        __init__.py
        travel_requests.py
        policies.py
        approvals.py
    schemas/
      __init__.py
      travel_request.py
      approval.py
      workflow.py
      reimbursement.py
    services/
      __init__.py
      travel_request_service.py
      policy_service.py
      approval_service.py
      reimbursement_service.py
      permission_service.py
    agent/
      __init__.py
      state.py
      graphs/
        __init__.py
        travel_application_graph.py
      nodes/
        __init__.py
        parse_request.py
        query_policy.py
        plan_itinerary.py
        validate_budget.py
        generate_application.py
        human_confirmation.py
        simulate_approval.py
        generate_reimbursement_checklist.py
      tools/
        __init__.py
        base.py
        policy_tools.py
        itinerary_tools.py
        budget_tools.py
        approval_tools.py
    rag/
      __init__.py
      policy_loader.py
      policy_retriever.py
      embeddings.py
    tests/
      ...
  docs/
    prd.md
    architecture.md
    workflow.md
  alembic/
  pyproject.toml
  pytest.ini
  AGENTS.md
```

分层原则：

- `api/` 只处理 HTTP 输入输出、依赖注入和状态码。
- `services/` 处理业务用例、事务边界和权限检查。
- `agent/` 处理 LangGraph 状态、节点、图编排和 Tool 调用。
- `db/` 处理 SQLAlchemy 模型、Session 和 Repository。
- `rag/` 处理政策文档加载、切分、向量化和检索。
- `schemas/` 处理 Pydantic 请求 / 响应模型。

## 3. FastAPI 层设计

FastAPI 层暴露面向用例的 API，不暴露内部 Agent 节点细节。

建议接口：

- `POST /api/v1/travel-requests/parse`：解析自然语言差旅需求。
- `POST /api/v1/travel-requests`：创建差旅申请工作流。
- `GET /api/v1/travel-requests/{request_id}`：查询申请单详情。
- `POST /api/v1/travel-requests/{request_id}/confirm`：人工确认申请单。
- `POST /api/v1/travel-requests/{request_id}/submit-approval`：提交模拟审批。
- `GET /api/v1/travel-requests/{request_id}/workflow`：查询工作流状态。
- `GET /api/v1/travel-requests/{request_id}/reimbursement-checklist`：查询报销材料清单。

FastAPI 只做：

- 请求体验证。
- 当前用户解析。
- 调用 Service。
- 将领域错误映射为 HTTP 状态码。
- 注入 trace id / request id。

FastAPI 不做：

- 直接调用 LangGraph 节点。
- 直接访问 SQLAlchemy Session 做复杂业务。
- 直接拼接政策查询逻辑。
- 直接决定审批规则。

## 4. Service 层设计

Service 层是业务用例入口。

### 4.1 TravelRequestService

职责：

- 创建差旅申请工作流。
- 查询申请单详情。
- 协调 Agent 图执行。
- 在人工确认前阻止审批提交。
- 维护申请单状态。

### 4.2 PolicyService

职责：

- 查询结构化差旅政策。
- 后续接入 RAG 检索政策片段。
- 返回政策命中依据，不只返回结论。

### 4.3 ApprovalService

职责：

- 执行模拟审批规则。
- 写入审批记录。
- 返回审批结果和原因。

### 4.4 ReimbursementService

职责：

- 根据已批准申请单生成报销材料清单。
- 根据交通、住宿、餐补、会议等类型生成不同材料要求。

### 4.5 PermissionService

职责：

- 判断当前用户能否读取、确认、提交或审批某个申请单。
- 判断 Agent 节点能否调用某个 Tool。
- 将应用层授权和 Agent 工具授权分开表达。

## 5. Agent 层设计

Agent 层使用 LangGraph 建模工作流。

### 5.1 状态模型

核心状态建议包含：

- `user_id`
- `request_id`
- `raw_input`
- `parsed_requirement`
- `policy_result`
- `itinerary_plan`
- `budget_result`
- `application_draft`
- `human_confirmation`
- `approval_result`
- `reimbursement_checklist`
- `workflow_status`
- `errors`
- `trace_id`

状态必须可序列化，便于持久化、回放和测试。

### 5.2 节点边界

建议节点：

- `parse_request`：解析自然语言需求。
- `query_policy`：查询结构化政策或政策 RAG。
- `plan_itinerary`：调用行程规划 Tool。
- `validate_budget`：调用预算校验 Tool。
- `generate_application`：生成申请单草稿。
- `human_confirmation`：进入等待人工确认状态。
- `simulate_approval`：执行模拟审批。
- `generate_reimbursement_checklist`：生成报销材料清单。

每个节点只做一类事情。节点可以调用 Tool，但不能把多个业务阶段混在一起。

### 5.3 图编排原则

- 使用 LangGraph 表达节点和边。
- 预算不通过时进入 `needs_revision` 或 `rejected_by_policy` 分支。
- 申请单生成后必须进入 `waiting_for_human_confirmation`。
- 只有确认完成后才能进入审批节点。
- 审批通过后生成报销材料清单。
- 审批驳回时保留驳回原因，不生成正式报销材料清单。

## 6. RAG 层设计

MVP 阶段先用结构化政策表查询，后续接 pgvector：

### 6.1 MVP 结构化政策查询

适合存储：

- 城市级别。
- 职级。
- 住宿上限。
- 交通舱等 / 座席标准。
- 餐补标准。
- 是否需要高管审批。
- 超预算说明要求。

### 6.2 后续 pgvector 政策 RAG

后续新增：

- `policy_documents`：原始政策文档。
- `policy_chunks`：切分后的政策片段。
- `embedding`：pgvector 向量字段。
- `metadata`：城市、职级、政策类型、版本、有效期。

RAG 查询返回：

- 命中的政策片段。
- 相似度分数。
- 政策版本。
- 可引用的政策依据。

RAG 不直接决定审批结论。审批结论由预算结果、政策命中结果和审批规则共同决定。

## 7. 数据库表设计草案

### 7.1 users

- `id`
- `email`
- `name`
- `role`
- `department`
- `job_level`
- `created_at`

### 7.2 travel_requests

- `id`
- `user_id`
- `raw_input`
- `destination`
- `origin`
- `start_date`
- `end_date`
- `days`
- `purpose`
- `budget_limit`
- `status`
- `created_at`
- `updated_at`

### 7.3 travel_application_drafts

- `id`
- `travel_request_id`
- `itinerary_json`
- `budget_json`
- `policy_summary_json`
- `draft_status`
- `created_at`
- `updated_at`

### 7.4 travel_policies

- `id`
- `policy_type`
- `city_level`
- `job_level`
- `limit_amount`
- `currency`
- `rule_json`
- `effective_from`
- `effective_to`

### 7.5 workflow_runs

- `id`
- `travel_request_id`
- `graph_name`
- `current_node`
- `status`
- `state_json`
- `trace_id`
- `created_at`
- `updated_at`

### 7.6 human_confirmations

- `id`
- `travel_request_id`
- `confirmed_by`
- `confirmation_status`
- `comment`
- `confirmed_at`

### 7.7 approvals

- `id`
- `travel_request_id`
- `approver_id`
- `approval_status`
- `reason`
- `created_at`

### 7.8 reimbursement_checklists

- `id`
- `travel_request_id`
- `items_json`
- `generated_at`

### 7.9 tool_call_logs

- `id`
- `travel_request_id`
- `workflow_run_id`
- `tool_name`
- `input_json`
- `output_json`
- `status`
- `duration_ms`
- `error_message`
- `created_at`

## 8. Tool Calling 设计

MVP Tool 先做本地模拟，不直接接真实外部系统。

建议 Tool：

- `PolicyLookupTool`：按城市、职级、费用类型查询政策。
- `ItineraryPlanningTool`：生成交通、住宿和日程建议。
- `BudgetValidationTool`：计算预算并输出是否合规。
- `ApprovalSimulationTool`：根据规则模拟审批结果。
- `ReimbursementChecklistTool`：生成报销材料清单。

Tool 设计要求：

- 每个 Tool 有明确输入 schema 和输出 schema。
- Tool 调用必须写入 `tool_call_logs`。
- Tool 不直接读取当前用户权限，由 Service 或 Agent Tool Gateway 注入授权结果。
- Tool 不能自行改变工作流状态。
- Tool 返回结构化数据，不返回只能展示给人的长文本。

## 9. 人工确认节点设计

人工确认是工作流的显式暂停点。

状态流：

1. Agent 生成申请单草稿。
2. 工作流进入 `waiting_for_human_confirmation`。
3. API 返回申请单草稿和确认入口。
4. 用户调用确认接口。
5. Service 校验当前用户是否是申请人或有代理权限。
6. 写入 `human_confirmations`。
7. 工作流从确认节点恢复，进入审批流。

安全规则：

- 未确认不能审批。
- 不能由 Agent 自动替用户确认。
- 确认动作必须记录确认人、时间、申请单版本和可选备注。
- 确认后的申请单如果被修改，必须重新确认。

## 10. 权限与安全边界

权限设计分四层：

### 10.1 身份认证 Authentication

确认请求来自哪个用户。MVP 可用简化的开发 Token 或测试用户注入，后续再接 SSO / OAuth2。

### 10.2 业务授权 Authorization

判断用户能否执行业务动作：

- 员工只能查看和确认自己的申请。
- 审批人只能审批自己权限范围内的申请。
- 管理员可以维护政策数据。

### 10.3 Agent 工具访问边界

Agent 只能调用被授权的 Tool：

- 差旅规划图可以调用政策、行程、预算、报销材料 Tool。
- 审批节点只能调用审批模拟 Tool。
- 任何节点不能调用未注册 Tool。

### 10.4 执行环境边界

Tool 在后端受控环境运行：

- 不允许 Tool 任意执行系统命令。
- 不允许 Tool 直接访问未注入的数据库 Session。
- 不允许 Tool 读取任意文件。
- 外部 API Key 只能从配置读取，不能进入日志。

## 11. 可观测性设计

第一版至少记录：

- HTTP request id。
- LangGraph workflow run id。
- 当前节点名称。
- Tool 调用输入输出摘要。
- Tool 执行耗时。
- 节点失败原因。
- 人工确认和审批动作审计日志。

后续可接入 OpenTelemetry、结构化日志、LangSmith 或兼容追踪平台。

