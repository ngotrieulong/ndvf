from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import pandas as pd

class IFinanceProvider(ABC):
    @abstractmethod
    def get_financial_statements(self, symbol: str, years: int = 3) -> pd.DataFrame:
        """Fetch balance sheet/income statement/cash flow data."""
        pass
        
    @abstractmethod
    def get_company_profile(self, symbol: str) -> Dict[str, Any]:
        """Fetch basic company info (name, sector, exchange)."""
        pass

class IQuoteProvider(ABC):
    @abstractmethod
    def get_price_history(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch OHLCV data."""
        pass
        
    @abstractmethod
    def get_latest_price(self, symbol: str) -> float:
        """Fetch current realtime price."""
        pass
