"""Module initialization"""

from importlib.metadata import PackageNotFoundError, version

from .pyargs import ArgumentParser, ConfigFileParser, DeprecateAction, YAMLParser

# module version
try:
    __version__ = version("pyargs")
except PackageNotFoundError:  # pragma: no cover - fallback for editable/local use
    __version__ = "0.0.0"

__all__ = [
    "ArgumentParser",
    "ConfigFileParser",
    "DeprecateAction",
    "YAMLParser",
    "__version__",
]
