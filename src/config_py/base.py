from typing import Self, override

from pydantic import ConfigDict
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource

from .merge import ConfigSource, deep_merge


class BaseConfig(BaseSettings):
    """Base configuration class with composable source loading.

    Subclass this and define your config schema using Pydantic models,
    then load from any combination of sources::

        from config_py import BaseConfig, TomlSource, EnvSource

        class AppConfig(BaseConfig):
            common: CommonConfig
            postgres: PostgresConfig

        config = AppConfig.load(
            TomlSource("config.toml"),
            TomlSource("config.local.toml"),
            EnvSource(prefix="APP"),
        )

    Sources are applied in order — later sources override earlier ones.
    """

    # Allow extra fields to be ignored during intermediate merge steps,
    # and disable BaseSettings' built-in env/dotenv parsing entirely —
    # all source loading is handled explicitly through .load() sources.
    model_config = ConfigDict(extra="ignore")

    @classmethod
    @override
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        # only use init_settings (the kwargs passed to __init__),
        # disable all automatic env/dotenv/secrets loading
        return (init_settings,)

    @classmethod
    def load(cls, *sources: ConfigSource) -> Self:
        """Load configuration by merging sources in order.

        Each source's ``load()`` method returns a ``dict[str, Any]``.
        Dicts are deep-merged left to right (last source wins).
        The merged result is validated against the Pydantic schema.

        Args:
            *sources: Configuration sources to merge.

        Returns:
            A validated config instance.
        """
        merged: dict = {}
        for source in sources:
            data = source.load()
            merged = deep_merge(merged, data)

        return cls(**merged)
