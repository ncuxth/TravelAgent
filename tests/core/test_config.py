def test_get_settings_returns_default_configuration() -> None:
    from app.core.config import Settings, get_settings

    settings = get_settings()

    assert isinstance(settings, Settings)
    assert settings.app_env == "local"
    assert settings.database_url == "postgresql+psycopg://postgres:postgres@localhost:5432/travel_agent"
    assert settings.log_level == "INFO"


def test_get_settings_reads_environment_overrides(monkeypatch) -> None:
    from app.core.config import get_settings

    get_settings.cache_clear()
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://user:pass@db:5432/test_db")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    try:
        settings = get_settings()

        assert settings.app_env == "test"
        assert settings.database_url == "postgresql+psycopg://user:pass@db:5432/test_db"
        assert settings.log_level == "DEBUG"
    finally:
        get_settings.cache_clear()
