import pytest
from pydantic import ValidationError

from backend.app.core.config import Settings, get_settings


@pytest.fixture(autouse=True)
def isolate_settings(monkeypatch, tmp_path):
    """Isolate tests from local configuration and cached settings."""

    monkeypatch.chdir(tmp_path)

    for field_name in Settings.model_fields:
        monkeypatch.delenv(field_name.upper(), raising=False)
        monkeypatch.delenv(field_name.lower(), raising=False)

    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


def test_default_settings():
    settings = Settings()

    assert settings.app_name == "EnterpriseRAG"
    assert settings.app_version == "0.1.0"
    assert settings.environment == "development"
    assert settings.debug is False
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.log_level == "INFO"


def test_environment_variable_override(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")

    settings = Settings()

    assert settings.environment == "production"


def test_boolean_conversion(monkeypatch):
    monkeypatch.setenv("DEBUG", "true")

    settings = Settings()

    assert settings.debug is True


def test_invalid_environment(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "invalid")

    with pytest.raises(ValidationError):
        Settings()


def test_invalid_log_level(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "INVALID")

    with pytest.raises(ValidationError):
        Settings()


def test_settings_caching():
    first_settings = get_settings()
    second_settings = get_settings()

    assert first_settings is second_settings


def test_cache_invalidation():
    first_settings = get_settings()

    get_settings.cache_clear()

    second_settings = get_settings()

    assert first_settings is not second_settings
