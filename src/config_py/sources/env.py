import os
from typing import Any


class EnvSource:
    """Load configuration from environment variables.

    Variables are lowercased and split by ``delimiter`` into nested dicts.
    An optional ``prefix`` filters variables (the prefix is stripped from keys).

    Examples::

        # Without prefix:
        # POSTGRES__HOST=localhost → {"postgres": {"host": "localhost"}}
        EnvSource()

        # With prefix:
        # APP_POSTGRES__HOST=localhost → {"postgres": {"host": "localhost"}}
        EnvSource(prefix="APP")

    Usage::

        config = AppConfig.load(
            TomlSource("config.toml"),
            EnvSource(prefix="APP"),
        )
    """

    def __init__(self, prefix: str = "", delimiter: str = "__") -> None:
        self.prefix = prefix.upper().rstrip("_") + "_" if prefix else ""
        self.delimiter = delimiter

    def load(self) -> dict[str, Any]:
        result: dict[str, Any] = {}

        for key, value in os.environ.items():
            if self.prefix and not key.startswith(self.prefix):
                continue

            clean_key = key[len(self.prefix) :] if self.prefix else key
            parts = clean_key.lower().split(self.delimiter)

            current = result
            for part in parts[:-1]:
                current = current.setdefault(part, {})
            current[parts[-1]] = value

        return result
