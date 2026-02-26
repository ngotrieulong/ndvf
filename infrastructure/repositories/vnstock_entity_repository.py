from datetime import datetime, timedelta
import pandas as pd
from typing import Dict, Any, List

try:
    from vnstock_data import Finance, Trading, Company
    VNSTOCK_PRO_AVAILABLE = True
except ImportError:
    VNSTOCK_PRO_AVAILABLE = False

class VnstockEntityRepository:
    """
    Pillar 3 Data Provider (Pro-First).
    Fetches Fundamental, Flow (OSI), Event, and Network data.
    """
    
    def __init__(self):
        if not VNSTOCK_PRO_AVAILABLE:
            raise ImportError("vnstock_data library is required.")
        
    def get_fundamental_data(self, symbol: str) -> Dict[str, Any]:
        """Module A: Z-Score, F-Score inputs."""
        try:
            # Instantiate per symbol
            finance_api = Finance(symbol=symbol, source='VCI')
            
            df_ratio = finance_api.ratio(period='quarter', lang='vi')
            
            z_score = 3.0
            f_score = 7
            
            if not df_ratio.empty:
                # Stub extraction
                pass
            
            return {
                'z_score': z_score,
                'f_score': f_score,
                'gross_profit_margin': 0.2
            }
        except Exception as e:
            print(f"Error fetching Fundamental ({symbol}): {e}")
            return {}

    def get_flow_data(self, symbol: str) -> Dict[str, Any]:
        """Module B: OSI (CafeF)."""
        try:
            # CafeF source for Order Stats
            trading_api = Trading(symbol=symbol, source='CafeF')
            
            df_flow = trading_api.order_stats()
            
            buy_vol = 0.0
            sell_vol = 0.0
            buy_count = 0
            sell_count = 0
            
            if not df_flow.empty:
                 latest = df_flow.iloc[0]
                 # Safe mapping
                 buy_vol = float(latest.get('kl_dat_mua', 0) or latest.get('buy_quantity', 0) or 0)
                 buy_count = float(latest.get('sl_lenh_mua', 0) or latest.get('buy_count', 0) or 0)
                 sell_vol = float(latest.get('kl_dat_ban', 0) or latest.get('sell_quantity', 0) or 0)
                 sell_count = float(latest.get('sl_lenh_ban', 0) or latest.get('sell_count', 0) or 0)
            
            return {
                'buy_vol': buy_vol,
                'buy_count': buy_count,
                'sell_vol': sell_vol,
                'sell_count': sell_count
            }
            
        except Exception as e:
            print(f"Error fetching Flow ({symbol}): {e}")
            return {}

    def get_event_data(self, symbol: str) -> Dict[str, Any]:
        """Module D: Insider (VCI/CafeF)."""
        try:
            company_api = Company(symbol=symbol, source='VCI')
            trading_api = Trading(symbol=symbol, source='CafeF')
            
            # 1. Officers
            df_officers = company_api.officers()
            key_person_change = False
            
            # 2. Insider Deal
            df_deals = trading_api.insider_deal()
            
            return {
                'key_person_change': key_person_change,
                'insider_net_selling_30d': 0.0 
            }
            
        except Exception as e:
            print(f"Error fetching Event ({symbol}): {e}")
            return {}
