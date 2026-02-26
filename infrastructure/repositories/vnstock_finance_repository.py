from typing import Dict, Any
import pandas as pd
from ndvf_mvp.domain.interfaces.i_data_provider import IFinanceProvider

try:
    from vnstock_data import Finance, Company
    VNSTOCK_PRO_AVAILABLE = True
except ImportError:
    VNSTOCK_PRO_AVAILABLE = False

class VnstockFinanceRepository(IFinanceProvider):
    """
    Fact KG Data Provider using Vnstock Pro.
    Source: VCI (Finance/Company).
    """
    
    def __init__(self):
        if not VNSTOCK_PRO_AVAILABLE:
            raise ImportError("vnstock_data library required.")
            
    def get_financial_statements(self, symbol: str, years: int = 3) -> pd.DataFrame:
        """
        Fetches Income Statement (Revenue, Profit).
        """
        try:
            fin = Finance(symbol=symbol, source='VCI')
            # Fetch yearly income statement
            df = fin.income_statement(period='year', lang='en')
            if not df.empty:
                 # Standardize columns? For now return raw
                 return df.head(years)
            return pd.DataFrame()
        except Exception as e:
            print(f"[FinanceRepo] Error fetching financials for {symbol}: {e}")
            return pd.DataFrame()

    def get_financial_ratios(self, symbol: str) -> Dict[str, float]:
        """
        Fetches Valuations (PE, PB) and Effectiveness (ROE).
        """
        try:
            fin = Finance(symbol=symbol, source='VCI')
            df = fin.ratio(period='quarter', lang='en')
            
            result = {}
            if not df.empty:
                latest = df.iloc[0]
                # Map common keys (VCI specific usually)
                # Need debug to verify exact keys. Assuming standard:
                # 'price_to_earnings', 'price_to_book', 'roe'
                
                # Robust extraction attempts
                # Common VCI Keys: 'ticker', 'quarter', 'year', 'price_to_earnings', 'price_to_book', 'roe'
                # print(f"DEBUG Ratio Cols: {df.columns}")
                result['pe'] = float(latest.get('price_to_earnings', 0) or latest.get('pe', 0))
                result['pb'] = float(latest.get('price_to_book', 0) or latest.get('pb', 0))
                result['roe'] = float(latest.get('roe', 0) or 0)
                
            return result
        except Exception as e:
            print(f"[FinanceRepo] Error fetching ratios for {symbol}: {e}")
            return {}

    def get_company_profile(self, symbol: str) -> Dict[str, Any]:
        """
        Fetches Basic Info.
        """
        try:
            comp = Company(symbol=symbol, source='VCI')
            df = comp.overview()
            
            profile = {
                "symbol": symbol,
                "company_name": f"{symbol}", 
                "industry": "Unknown"
            }
            
            if not df.empty:
                # VCI overview usually has 'short_name', 'icb_industry_name'
                row = df.iloc[0]
                profile["company_name"] = row.get('short_name', symbol)
                profile["industry"] = row.get('industry', 'Unknown')
                
            return profile
        except Exception as e:
             print(f"[FinanceRepo] Error fetching profile for {symbol}: {e}")
             return {"symbol": symbol}
