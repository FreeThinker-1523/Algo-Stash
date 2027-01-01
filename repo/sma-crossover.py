#medium.com/@pulsepointfx/simple-moving-average-crossover-strategy-using-python-45691c9b12c1


import pandas as pd
import numpy as np
import yfinance as yf
from dataclasses import dataclass

#==================
# 1. Fields Only
#==================

@dataclass
class StrategyConfig:
# Python follows PascalCase(UpperCamelCase) for Classes & Exception. 
# All changeable fields are here. Bcoz i believe in seperation of data and behaviour
    ticker : str = 'AAPL'
    short_window: int = 20 # syntax--> variable: type = value , type annotation is optional in python.
    long_window: int = 50
    start_date: str = "2020-01-01"
    end_date: str = "2025-01-01"
    initial_capital: float = 10000.0
    commission : float = 0.001 # 0.1% per trade

    def __post_init__(self):
        if self.short_window >= self.long_window:
            raise ValueError("Short Window must be less that Long Window :( ")

@dataclass
class BacktestResult:
    # Output fields of Backtest Result

    # This(below syntax) is part of python type-annotation. No new variable is created.
    # This is not variable Declarartion, python is dynamically typed.
    # It means a new variable is created only at type of assignment.
    # Python Interpreter ignores the type at runtime
    # Python annotation is optional syntax to specify expected data type
    config: StrategyConfig 
    final_equity: float
    sharpe_ratio: float
    max_drawdown_pct: float #pct means percent
    strategy_return_pct: float
    buy_hold_return_pct: float # Holding Period Return: Like return of the asset in the time period
    data: pd.DataFrame

    #===================
    # Functions ( Logic & Execution)
    #===================

    class MarketDataLoader:
        # Job: Fetch Market Data
        @staticmethod
        # SYNTAX: def fetch(..) defines a new function named fetch
        # config: StrategyConfig specifies a paramter named 'config' with a type hint indicating it expects an instance of class 'StrategyConfig'.
        # ->pd.DataFrame: A return type annotation indicating function is 'expected' to output a Pandas Dataframe(which we named pd).
        # As before Python interpreter ignores '-> int' this at runtime, i.e. a function will still run and return a mismatched type without throwing an error. 
        def fetch(config : StrategyConfig) -> pd.DataFrame:
            df = yf.download(
                config.ticker,
                start = config.start_date,
                end= config.end_date,
                progress = False,   
            )
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            if df.empty:
                raise ValueError(f"No data found for {config.ticker}")
            return df[["Close"]].copy()
        # Make a seperate file for their meaning? or explain here if-raise block.

    class SMASignalGenerator:
        # Job: Indicator & Signal Math  
        @staticmethod
        def apply(data: pd.DataFrame, config: StrategyConfig) -> pd.DataFrame:
            df = data.copy()
            df["SMA_Short"]= df["Close"].rolling(window=config.short_window).mean()
            df["SMA_Long"]= df["Close"].rolling(window=config.long_window).mean()
            df["Signal"] = np.where(df["SMA_Short"]>df["SMA_Long"],1,0)
            df["Position"] = df["Signal"].diff()
            return df
        