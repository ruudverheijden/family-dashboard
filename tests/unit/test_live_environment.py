"""Private integration services must not inherit production storage settings."""

from tools.prepare_live import compose_environment


def test_live_services_ignore_exported_production_configuration(monkeypatch):
    variables = (
        "COMPOSE_PROJECT_NAME",
        "COMPOSE_FILE",
        "IMMICH_VERSION",
        "DB_PASSWORD",
        "DB_USERNAME",
        "DB_DATABASE_NAME",
        "UPLOAD_LOCATION",
        "DB_DATA_LOCATION",
    )
    for key in variables:
        monkeypatch.setenv(key, "fictitious-production-value")
    monkeypatch.setenv("PATH", "/fictitious/test/path")
    environment = compose_environment()
    assert all(key not in environment for key in variables)
    assert environment["PATH"] == "/fictitious/test/path"
