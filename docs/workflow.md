# 差旅 Agent Workflow 设计

## 1. 总体状态模型

LangGraph 工作流围绕一个可序列化状态对象流转。建议状态字段：

```text
TravelWorkflowState
  user_id
  request_id
  raw_input
  parsed_requirement
  policy_result
  itinerary_plan
  budget_result
  application_draft
  human_confirmation
  approval_result
  reimbursement_checklist
  workflow_status
  current_node
  errors
  trace_id
```

状态流转原则：

- 每个节点只读取自己需要的状态字段。
- 每个节点只写入自己负责的结果字段。
- 分支判断必须依赖结构化状态，不依赖自然语言文本。
- 人工确认是显式中断和恢复点。
- 所有 Tool 调用都记录到日志。

## 2. 差旅申请 Workflow

### 2.1 目标

把自然语言差旅需求转换为可审批的申请单草稿，并在提交审批前等待人工确认。

### 2.2 节点

1. `parse_request`
   - 输入：`raw_input`
   - 输出：`parsed_requirement`
   - 失败状态：`parse_failed`

2. `query_policy`
   - 输入：`parsed_requirement`
   - 输出：`policy_result`
   - 失败状态：`policy_lookup_failed`

3. `plan_itinerary`
   - 输入：`parsed_requirement`、`policy_result`
   - 输出：`itinerary_plan`
   - 失败状态：`itinerary_failed`

4. `validate_budget`
   - 输入：`parsed_requirement`、`itinerary_plan`、`policy_result`
   - 输出：`budget_result`
   - 分支状态：`budget_passed`、`budget_exceeded`、`policy_violation`

5. `generate_application`
   - 输入：`parsed_requirement`、`policy_result`、`itinerary_plan`、`budget_result`
   - 输出：`application_draft`
   - 成功状态：`waiting_for_human_confirmation`

6. `human_confirmation`
   - 输入：`application_draft`
   - 输出：`human_confirmation`
   - 成功状态：`confirmed`
   - 未确认状态：`waiting_for_human_confirmation`

### 2.3 状态流

```text
START
  -> parse_request
  -> query_policy
  -> plan_itinerary
  -> validate_budget
  -> generate_application
  -> human_confirmation
  -> END(waiting_for_human_confirmation)
```

预算或政策异常分支：

```text
validate_budget
  -> budget_passed -> generate_application
  -> budget_exceeded -> generate_application(needs_budget_explanation)
  -> policy_violation -> END(rejected_by_policy)
```

说明：

- `budget_exceeded` 不一定直接失败，可以生成带超预算说明要求的申请草稿。
- `policy_violation` 表示违反硬性政策，例如职级不允许某类交通标准，此时不进入人工确认。

## 3. 行程规划 Workflow

### 3.1 目标

根据需求和政策生成可解释的交通、住宿、日程建议。

### 3.2 节点

1. `normalize_trip_context`
   - 标准化城市、日期、天数和预算。

2. `select_transport_options`
   - 根据城市距离、政策和预算生成交通建议。

3. `select_lodging_options`
   - 根据城市等级、住宿标准和天数生成住宿建议。

4. `build_daily_schedule`
   - 生成每日行程安排。

5. `compose_itinerary_plan`
   - 汇总交通、住宿、日程和预估费用。

### 3.3 状态流

```text
START
  -> normalize_trip_context
  -> select_transport_options
  -> select_lodging_options
  -> build_daily_schedule
  -> compose_itinerary_plan
  -> END(itinerary_planned)
```

MVP 可以把这些子节点先封装在 `plan_itinerary` 节点内部，但文档层面保留拆分边界，便于后续扩展和测试。

## 4. 预算校验 Workflow

### 4.1 目标

校验行程预算是否满足用户预算和公司政策。

### 4.2 输入

- 用户预算上限。
- 公司政策预算上限。
- 交通预估费用。
- 住宿预估费用。
- 餐补 / 市内交通等其他费用。

### 4.3 节点

1. `calculate_estimated_cost`
   - 输出交通、住宿、餐补、其他费用和总费用。

2. `compare_user_budget`
   - 判断是否超过用户输入预算。

3. `compare_policy_limit`
   - 判断是否超过公司政策。

4. `build_budget_result`
   - 生成结构化预算结论和原因。

### 4.4 状态流

```text
START
  -> calculate_estimated_cost
  -> compare_user_budget
  -> compare_policy_limit
  -> build_budget_result
  -> END
```

预算结果：

- `passed`：用户预算和公司政策均通过。
- `exceeded_user_budget`：超过用户预算，但不一定违反公司政策。
- `requires_explanation`：超过软性政策，需要说明。
- `hard_policy_violation`：违反硬性政策，不能进入申请单确认。

## 5. 审批 Workflow

### 5.1 目标

在人工确认后执行模拟审批，并记录审批结果。

### 5.2 前置条件

- `application_draft` 已存在。
- `human_confirmation.confirmation_status = confirmed`。
- 当前用户有提交审批权限。

### 5.3 节点

1. `load_confirmed_application`
   - 加载已确认申请单。

2. `check_approval_preconditions`
   - 校验人工确认、预算结果、政策结果。

3. `simulate_approval`
   - 调用审批模拟 Tool。

4. `persist_approval_result`
   - 写入审批记录。

5. `route_after_approval`
   - 根据审批结果进入后续节点。

### 5.4 状态流

```text
START
  -> load_confirmed_application
  -> check_approval_preconditions
  -> simulate_approval
  -> persist_approval_result
  -> route_after_approval
```

分支：

```text
route_after_approval
  -> approved -> generate_reimbursement_checklist
  -> rejected -> END(approval_rejected)
  -> need_more_info -> END(waiting_for_more_information)
```

审批模拟规则建议：

- 总预算在政策内：通过。
- 超过用户预算但未超过政策：要求补充说明。
- 超过硬性政策：驳回。
- 出差目的为空：要求补充信息。

## 6. 报销材料整理 Workflow

### 6.1 目标

根据已批准申请单生成员工需要准备的报销材料清单。

### 6.2 前置条件

- 审批结果为 `approved`。
- 行程计划和预算明细存在。

### 6.3 节点

1. `load_approved_application`
   - 加载已审批通过的申请单。

2. `classify_expense_types`
   - 识别交通、住宿、餐饮、市内交通等费用类型。

3. `match_reimbursement_policy`
   - 匹配每类费用需要的凭证要求。

4. `generate_reimbursement_checklist`
   - 生成材料清单。

5. `persist_reimbursement_checklist`
   - 保存清单。

### 6.4 状态流

```text
START
  -> load_approved_application
  -> classify_expense_types
  -> match_reimbursement_policy
  -> generate_reimbursement_checklist
  -> persist_reimbursement_checklist
  -> END(reimbursement_checklist_ready)
```

材料清单示例：

- 出差申请审批单。
- 交通票据或行程单。
- 酒店发票和水单。
- 市内交通发票。
- 会议通知或客户拜访说明。
- 超预算说明材料。

## 7. LangGraph 编排建议

第一版可以采用一个主图：

```text
travel_application_graph
  parse_request
  query_policy
  plan_itinerary
  validate_budget
  generate_application
  human_confirmation
  simulate_approval
  generate_reimbursement_checklist
```

主图中使用条件边：

- `validate_budget` 后按预算结果分支。
- `human_confirmation` 是中断点。
- `simulate_approval` 后按审批结果分支。

当项目复杂度上升后，再拆为多个子图：

- `trip_requirement_graph`
- `itinerary_planning_graph`
- `budget_validation_graph`
- `approval_graph`
- `reimbursement_graph`

第一版不要过早拆太细。只有当节点测试、状态复用或业务流程明显变复杂时，再引入子图。

