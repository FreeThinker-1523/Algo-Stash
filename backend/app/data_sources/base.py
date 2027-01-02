from abc import ABC, abstractmethod
import pandas as pd
STANDARD_COLUMNS: tuple[str, ...] = ("Open","High","Low", "Close", "Volume") #OHLCV 

class BaseDataSource(ABC):
    """Shared contract so CSV and yfinance return the exact same OHLCV shape."""

    @abstractmethod
    def load(self) -> pd.DataFrame:
        """ Returns a sorted DateTimeIndex DataFrame with Open, High, Low, Close, Volume"""
        pass 

    @staticmethod
    def _normalise(df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            raise ValueError("Data source returned no rows")

        df = df.copy()

         # Flattens MultiIndex / two level column header if a provider returns them
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Standardises the column names  
        df.columns = [str(col).strip().title() for col in df.columns]  

        # Raises error if columns are missing
        missing = [col for col in STANDARD_COLUMNS if col not in df.columns]
        if missing:
            raise ValueError(
                f"Missing required columns: {missing}. Expected: {list(STANDARD_COLUMNS)}."
            )

        df = df[list(STANDARD_COLUMNS)].apply(pd.to_numeric, errors="coerce")


        df.index = pd.to_datetime(df.index, errors="raise")
        if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None:
            df.index = df.index.tz_convert("UTC").tz_localize(None)
        df.index.name = "Date"

        df = df.dropna(subset = list(STANDARD_COLUMNS))
        df = df[~df.index.duplicated(keep="last")].sort_index()

        if df.empty:
            raise ValueError("No valid OHLCV rows remained after cleaning.")

        return df 


    