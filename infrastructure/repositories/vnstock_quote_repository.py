from typing import Dict, Any, Optional
import pandas as pd
from datetime import datetime
from ndvf_mvp.domain.interfaces.i_data_provider import IQuoteProvider

try:
    from vnstock_data import Quote
    VNSTOCK_PRO_AVAILABLE = True
except ImportError:
    VNSTOCK_PRO_AVAILABLE = False

class VnstockQuoteRepository(IQuoteProvider):
    """
    Price Data Provider using Vnstock Pro.
    Source: VCI (Quote).
    """
    
    def __init__(self):
        if not VNSTOCK_PRO_AVAILABLE:
            raise ImportError("vnstock_data library required.")

    def get_price_history(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Fetches OHLCV history.
        Dates format: YYYY-MM-DD
        """
        try:
            # Init per symbol
            quote_api = Quote(symbol=symbol, source='VCI')
            
            df = quote_api.history(start=start_date, end=end_date, interval='1D')
            
            if not df.empty:
                return df
                
            return pd.DataFrame()
            
        except Exception as e:
            print(f"[QuoteRepo] Error fetching history for {symbol}: {e}")
            return pd.DataFrame()

    def get_latest_price(self, symbol: str) -> float:
        """
        Fetches latest close price.
        """
        try:
            quote_api = Quote(symbol=symbol, source='VCI')
            
            # Fetch just today/yesterday
            end = datetime.now().strftime("%Y-%m-%d")
            # Go back enough to ensure a trading day
            # (simple approach: fetch last 5 days, take tail)
            df = quote_api.history(start="2024-01-01", end=end, interval='1D') 
            # Note: start date optimization needed later, but VCI history is fast.
            # Ideally fetch last 5 candles.
            
            if not df.empty and 'close' in df.columns:
                return float(df.iloc[-1]['close'])
                
            return 0.0
            
        except Exception as e:
             print(f"[QuoteRepo] Error fetching latest price for {symbol}: {e}")
             return 0.0
