from copy import deepcopy
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class ConfigSource(Protocol):
    """Protocol for configuration sources.

    Any object implementing `load()` can be used as a source in `BaseConfig.load()`.
    Sources are applied in order — later sources override earlier ones via deep merge.
    """

    def load(self) -> dict[str, Any]: ...


def deep_merge(base: dict[str, Any], overrides: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge `overrides` into `base`. Returns a new dict."""
    result = deepcopy(base)
    for key, value in overrides.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result
