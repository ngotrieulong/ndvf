from datetime import datetime, timedelta
import pandas as pd
from typing import Dict, Any, List

try:
    from vnstock_data import Listing, Quote
    VNSTOCK_PRO_AVAILABLE = True
except ImportError:
    VNSTOCK_PRO_AVAILABLE = False

class VnstockSectorRepository:
    """
    Pillar 2 Data Provider.
    """
    
    def __init__(self):
        if not VNSTOCK_PRO_AVAILABLE:
            raise ImportError("vnstock_data required")
        # Listing might not need symbol, usually just source
        self.listing_api = Listing(source='VCI')
        
    def get_sector_data(self, sector_name: str) -> List[Dict[str, Any]]:
        """
        Returns list of peer performance.
        """
        try:
            # Mock peers
            peers = ['VCB', 'BID', 'CTG', 'TCB', 'MBB'] 
            
            results = []
            end_date = datetime.now().strftime("%Y-%m-%d")
            start_date = (datetime.now() - timedelta(days=35)).strftime("%Y-%m-%d")
            
            for p in peers:
                # Quote needs symbol
                quote_api = Quote(symbol=p, source='VCI')
                df = quote_api.history(start=start_date, end=end_date, interval='1D')
                if not df.empty:
                    prices = df['close'].values
                    # 1M return
                    curr = float(prices[-1])
                    prev = float(prices[0])
                    ret = (curr - prev) / prev if prev != 0 else 0
                    results.append({
                        'symbol': p,
                        'return_1m': ret,
                        'current_price': curr
                    })
            
            return results
            
        except Exception as e:
            print(f"Error fetching Sector Data: {e}")
            return []
