import tomllib
from pathlib import Path
from typing import Any


class TomlSource:
    """Load configuration from a TOML file.

    Usage::

        config = AppConfig.load(
            TomlSource("config.toml"),
            TomlSource("config.local.toml"),
        )
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        with self.path.open("rb") as f:
            return tomllib.load(f)
