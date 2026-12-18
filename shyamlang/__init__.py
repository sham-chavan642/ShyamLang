"""ShyamLang public package API."""

__version__ = "0.4.0"

try:
    from main import ShyamLangError, run_source
except ModuleNotFoundError:
    from ShyamLang.main import ShyamLangError, run_source

__all__ = ["ShyamLangError", "run_source", "__version__"]
