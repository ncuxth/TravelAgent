# Issue 004: 建立配置管理模块

## Title

建立配置管理模块

## Type

AFK

## Blocked by

- Issue 001: 初始化 Python 项目结构

## User Stories Covered

- 工程验收标准：权限、数据库和可观测性需要统一配置入口。

## Background

后续数据库连接、日志级别、运行环境和外部工具配置都需要统一管理。MVP 阶段只建立基础配置，不读取真实密钥，不引入复杂配置系统。

## Scope

- 使用 `pydantic-settings` 创建 `Settings`。
- 支持 `APP_ENV`、`DATABASE_URL`、`LOG_LEVEL`。
- 提供 `get_settings()`。
- 添加配置测试。

## Non-goals

- 不配置 OpenAI、LangSmith 或外部 API Key。
- 不实现密钥管理。
- 不读取 `.env` 之外的复杂配置源。
- 不配置数据库连接逻辑。

## Acceptance Criteria

- [ ] `Settings` 有默认 `app_env`。
- [ ] `Settings` 有默认 `database_url`。
- [ ] `Settings` 有默认 `log_level`。
- [ ] 环境变量可以覆盖默认值。
- [ ] `get_settings()` 可导入并返回 `Settings` 实例。
- [ ] 配置测试通过。

## Suggested Files

- `app/core/__init__.py`
- `app/core/config.py`
- `tests/core/test_config.py`

## Test Requirements

- 测试默认配置。
- 测试环境变量覆盖。
- 运行 `python -m pytest tests/core/test_config.py -q`。
- 运行 `python -m pytest -q`。

## Implementation Notes

- 可以用 `functools.lru_cache` 缓存 `get_settings()`。
- 测试中修改环境变量后要清理缓存，避免测试互相污染。

