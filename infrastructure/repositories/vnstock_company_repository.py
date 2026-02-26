from typing import List, Dict, Any
import pandas as pd

try:
    from vnstock_data import Company
    VNSTOCK_PRO_AVAILABLE = True
except ImportError:
    VNSTOCK_PRO_AVAILABLE = False

class VnstockCompanyRepository:
    """
    Causal KG Data Provider.
    Fetches Network/Graph Nodes (Subsidiaries, Officers).
    Source: VCI.
    """
    
    def __init__(self):
        if not VNSTOCK_PRO_AVAILABLE:
            raise ImportError("vnstock_data required")

    def get_subsidiaries(self, symbol: str) -> List[Dict[str, Any]]:
        """
        Returns list of subsidiaries: [{name, ownership_pct, relation}]
        """
        try:
            comp = Company(symbol=symbol, source='VCI')
            df = comp.subsidiaries()
            
            subs = []
            if not df.empty:
                # VCI Subsidiaries cols: 'ticker', 'share_holder', 'share_own_percent'
                # Or 'symbol', 'company_name', 'ownership_percentage'
                # Let's try broad extraction
                # print(f"DEBUG Subs Cols: {df.columns}") 
                for _, row in df.iterrows():
                    name = row.get('share_holder', row.get('company_name', 'Unknown'))
                    sym = row.get('ticker', row.get('symbol', ''))
                    own = row.get('share_own_percent', row.get('ownership_percentage', 0.0))
                    
                    subs.append({
                        'name': name,
                        'symbol': sym,
                        'ownership': float(own) if own else 0.0,
                        'relation': 'SUBSIDIARY'
                    })
            return subs
            
        except Exception as e:
            print(f"[CompanyRepo] Error fetching subs for {symbol}: {e}")
            return []

    def get_officers(self, symbol: str) -> List[Dict[str, Any]]:
        """
        Returns Key Personnel.
        """
        try:
            comp = Company(symbol=symbol, source='VCI')
            df = comp.officers()
            
            officers = []
            if not df.empty:
                for _, row in df.iterrows():
                    officers.append({
                        'name': row.get('officer_name', 'Unknown'),
                        'position': row.get('position', 'Unknown')
                    })
            return officers
            
        except Exception as e:
             print(f"[CompanyRepo] Error fetching officers for {symbol}: {e}")
             return []
