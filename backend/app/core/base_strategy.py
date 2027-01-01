from abc import ABC, abstractmethod
from typing import Any, ClassVar

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

class StrategyMeta(BaseModel):
    """Read-only info for the repo page and catalog.json."""

    model_config = ConfigDict(frozen=True)

    slug:str = Field(pattern=r"^[a-z0-9_]+$")
    name:str 
    category: str 
    summary: str
    tags: list[str] = Field(default_factory=list)

class BaseStrategy(ABC):
    """Shared contract every strategy in algo-stash follows."""

    meta: ClassVar[StrategyMeta]
    config_model: ClassVar[type[BaseModel]]

    def __init__(self, config:BaseModel | dict[str,Any] | None = None) -> None:
        if config is None:
            self.config=self.config_model()
        else:
            self.config = self.config_model.model_validate(config)

    @abstractmethod
    def generate_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Input: standardized OHLCV DataFrame.
        Output: copy of df with:
          - 'Signal': 1 (long), 0 (flat), -1 (short)
          - 'Position': Signal.diff() to mark entries/exits
        """
        pass