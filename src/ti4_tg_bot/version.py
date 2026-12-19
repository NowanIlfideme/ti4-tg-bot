"""Version."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("ti4_tg_bot")
except PackageNotFoundError:  # running from source without installing
    __version__ = "0.0.0+unknown"
