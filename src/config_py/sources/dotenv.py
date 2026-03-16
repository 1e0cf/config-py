from pathlib import Path
from typing import Any

from dotenv import dotenv_values


class DotEnvSource:
    """Load configuration from a .env file.

    Variables with ``__`` in the name are expanded into nested dicts::

        POSTGRES__HOST=localhost  →  {"postgres": {"host": "localhost"}}

    Usage::

        config = AppConfig.load(
            TomlSource("config.toml"),
            DotEnvSource(".env"),
        )
    """

    def __init__(self, path: str | Path = ".env", delimiter: str = "__") -> None:
        self.path = Path(path)
        self.delimiter = delimiter

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}

        raw = dotenv_values(self.path)
        return self._unflatten(raw)

    def _unflatten(self, flat: dict[str, str | None]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in flat.items():
            if value is None:
                continue
            parts = key.lower().split(self.delimiter)
            current = result
            for part in parts[:-1]:
                current = current.setdefault(part, {})
            current[parts[-1]] = value
        return result
