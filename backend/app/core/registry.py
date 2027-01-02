import importlib
import json
import pkgutil
from pathlib import Path
from typing import Any

from .base_strategy import BaseStrategy

class StrategyRegistry:
    """Stores registered strategy blueprints and exports catalog.json."""

    _strategies: dict[str, type[BaseStrategy]] = {}

    @classmethod # Built-In Decorator, read decorator module to understand.
    def register(cls, strategy_cls: type[BaseStrategy]) -> type[BaseStrategy]: # cls means class
        if not issubclass(strategy_cls, BaseStrategy) or strategy_cls is BaseStrategy:
            raise TypeError(f"{strategy_cls.__name__} must subclass BaseStrategy.")

        slug = strategy_cls.meta.slug
        existing = cls._strategies.get(slug)
        if existing is not None and existing is not strategy_cls:
            raise ValueError(f"Duplicate strategy slug: '{slug}'.")

        cls._strategies[slug] = strategy_cls
        return strategy_cls

    @classmethod
    def discover(cls, package_name:str = "app.strategies") -> None:
        """Imports every module under app.strategies so decorators run."""
        package = importlib.import_module(package_name)
        for module_info in pkgutil.walk_packages( 
            package.__path__, prefix = f"{package.__name__}."
        ):
            importlib.import_module(module_info.name)

    @classmethod
    def create(cls, slug: str, config: dict[str, Any] | None = None) -> BaseStrategy:
        """Returns a fresh strategy instance with validated user fields."""
        if slug not in cls._strategies:
           raise KeyError(f"Unkown strategy slug: '{slug}'")
        return cls._strategies[slug](config)

    @classmethod
    def export_catalog(cls) -> dict[str, Any]:
        """Builds the JSON payload for the repo and simulator pages."""
        items = [
            {
                **strat.meta.model_dump(),
                "fields_schema": strat.config_model.model_json_schema(),
            }
            for strat in sorted(cls._strategies.values(), key=lambda s: s.meta.slug)
        ]
        return {"strategies": items}

    @classmethod
    def write_catalog(cls, output_path: str | Path) -> Path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cls.export_catalog(), indent=2), encoding="utf-8")
        return path
       
    
    
