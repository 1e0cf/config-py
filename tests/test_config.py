import os
from pathlib import Path

from pydantic import BaseModel

from config_py import BaseConfig, DotEnvSource, EnvSource, TomlSource

FIXTURES = Path(__file__).parent / "fixtures"


class PostgresConfig(BaseModel):
    host: str = "localhost"
    port: int = 5432
    db: str = "test"


class CommonConfig(BaseModel):
    project_name: str = "test"
    environment: str = "local"


class AppConfig(BaseConfig):
    common: CommonConfig
    postgres: PostgresConfig


class TestTomlSource:
    def test_load_from_toml(self):
        config = AppConfig.load(TomlSource(FIXTURES / "config.toml"))

        assert config.common.project_name == "My App"
        assert config.postgres.host == "db.example.com"
        assert config.postgres.port == 5432
        assert config.postgres.db == "mydb"

    def test_missing_file_raises_validation_error(self):
        import pytest

        with pytest.raises(Exception):  # noqa: B017
            AppConfig.load(TomlSource("nonexistent.toml"))


class TestMultipleSources:
    def test_later_source_overrides_earlier(self):
        config = AppConfig.load(
            TomlSource(FIXTURES / "config.toml"),
            TomlSource(FIXTURES / "config.local.toml"),
        )

        # config.local.toml overrides only postgres.host
        assert config.postgres.host == "localhost"
        # rest preserved from config.toml
        assert config.common.project_name == "My App"
        assert config.postgres.db == "mydb"


class TestDotEnvSource:
    def test_load_from_dotenv(self):
        config = AppConfig.load(
            TomlSource(FIXTURES / "config.toml"),
            DotEnvSource(FIXTURES / ".env"),
        )

        assert config.postgres.host == "env-host"

    def test_missing_dotenv_returns_empty(self):
        config = AppConfig.load(
            TomlSource(FIXTURES / "config.toml"),
            DotEnvSource("nonexistent.env"),
        )

        assert config.postgres.host == "db.example.com"


class TestEnvSource:
    def test_env_overrides_all(self):
        os.environ["POSTGRES__HOST"] = "from-env"
        try:
            config = AppConfig.load(
                TomlSource(FIXTURES / "config.toml"),
                EnvSource(),
            )
            assert config.postgres.host == "from-env"
        finally:
            del os.environ["POSTGRES__HOST"]

    def test_env_with_prefix(self):
        os.environ["MYAPP_POSTGRES__DB"] = "prefixed-db"
        try:
            config = AppConfig.load(
                TomlSource(FIXTURES / "config.toml"),
                EnvSource(prefix="MYAPP"),
            )
            assert config.postgres.db == "prefixed-db"
            # non-prefixed should not leak
            assert config.postgres.host == "db.example.com"
        finally:
            del os.environ["MYAPP_POSTGRES__DB"]

    def test_full_chain(self):
        os.environ["COMMON__ENVIRONMENT"] = "prod"
        try:
            config = AppConfig.load(
                TomlSource(FIXTURES / "config.toml"),
                TomlSource(FIXTURES / "config.local.toml"),
                DotEnvSource(FIXTURES / ".env"),
                EnvSource(),
            )
            # env overrides
            assert config.common.environment == "prod"
            # dotenv overrides toml
            assert config.postgres.host == "env-host"
            # config.toml base
            assert config.common.project_name == "My App"
        finally:
            del os.environ["COMMON__ENVIRONMENT"]
