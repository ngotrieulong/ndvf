from datetime import datetime, timedelta
import pandas as pd
from typing import Dict, Any

try:
    from vnstock_data import Macro as MacroPro, Market as MarketPro, Quote as QuotePro
    VNSTOCK_PRO_AVAILABLE = True
except ImportError:
    VNSTOCK_PRO_AVAILABLE = False
    print("Vnstock PRO libraries not found. Checking fallback...")

class VnstockContextRepository:
    """
    Pillar 1 Data Provider (Pro-First).
    Fetches Macro and Market Regime data.
    """
    
    def __init__(self):
        if not VNSTOCK_PRO_AVAILABLE:
            raise ImportError("vnstock_data library is required for this repository.")
        
        # Initialize Pro Adapters
        try:
            self.macro_api = MacroPro()
        except:
            print("   [ContextRepo] MacroPro failed init. Switching to fallback.")
            self.macro_api = None
            
        try:
            self.market_api = MarketPro()
        except:
             self.market_api = None

        self.quote_api = QuotePro(source='VCI', symbol='VNINDEX') 
    
    def get_macro_context(self) -> Dict[str, Any]:
        """
        Fetches: USD/VND, CPI, Interest Rate Proxies.
        """
        if self.macro_api is None:
             print("   [ContextFallback] Pro Macro API unavailable. Using Defaults.")
             return {
                 'usdvnd_rate': 25400.0,
                 'usdvnd_change_30d': 0.01,
                 'sbv_policy_rate': 4.5,
                 'sbv_rate_change_90d': 0.0,
                 'foreign_net_flow_30d': 0.0
            }

        try:
            # 1. Exchange Rate (USD/VND)
            # MBK: exchange_rate(code='USD', start=..., end=...)
            end_date = datetime.now().strftime("%Y-%m-%d")
            start_date = (datetime.now() - timedelta(days=40)).strftime("%Y-%m-%d")
            
            df_fx = self.macro_api.exchange_rate(code='USD', start=start_date, end=end_date)
            
            usdvnd_current = 25000.0 # Default
            change_30d = 0.0
            
            if not df_fx.empty:
                # Assuming 'by_date_value' or similar columns. MBK format varies.
                # Common structure: date, value
                # Sort by date
                if 'date' in df_fx.columns and 'value' in df_fx.columns:
                    df_fx = df_fx.sort_values('date')
                    usdvnd_current = float(df_fx.iloc[-1]['value'])
                    usdvnd_prev = float(df_fx.iloc[0]['value']) if len(df_fx) > 1 else usdvnd_current
                    change_30d = (usdvnd_current - usdvnd_prev) / usdvnd_prev
            
            # 2. SBV Rate Proxy (Using CPI or Money Supply as available)
            # Direct policy rate might not be in MBK Macro. Using default 4.5% or scraping elsewhere.
            # For now, mocking logic or falling back to a constant until scraped.
            sbv_rate = 4.5 
            
            return {
                'usdvnd_rate': usdvnd_current,
                'usdvnd_change_30d': change_30d,
                'sbv_policy_rate': sbv_rate,
                'sbv_rate_change_90d': 0.0, # Stub
                'foreign_net_flow_30d': 0.0 # Need Trading API for this
            }
            
        except Exception as e:
            print(f"   [ContextFallback] Pro Macro failed: {e}. Using Defaults.")
            return {
                 'usdvnd_rate': 25400.0,
                 'usdvnd_change_30d': 0.01,
                 'sbv_policy_rate': 4.5,
                 'sbv_rate_change_90d': 0.0,
                 'foreign_net_flow_30d': 0.0
            }

    def get_market_regime(self) -> Dict[str, Any]:
        """
        Fetches: Market P/E, VN-Index Trend.
        """
        try:
            # Common params
            end_date = datetime.now().strftime("%Y-%m-%d")
            
            # 1. Market Valuation (P/E)
            pe_current = 15.0
            
            if self.market_api:
                # Market.valuation gives PE/PB history.
                start_date = (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d") 
                
                df_val = self.market_api.evaluation(symbol='VNINDEX', period='1D', start=start_date, end=end_date)
                if not df_val.empty and 'pe' in df_val.columns:
                     pe_current = float(df_val.iloc[-1]['pe'])
                 
            # 2. Trend (OHLCV)
            # Quote.history
            trend_start = (datetime.now() - timedelta(days=300)).strftime("%Y-%m-%d")
            df_quote = self.quote_api.history(start=trend_start, end=end_date, interval='1D')
            
            vni_current = 1200.0
            ma200 = 1200.0
            volume_percentile = 0.5
            
            if not df_quote.empty:
                prices = df_quote['close'].values
                vni_current = float(prices[-1])
                if len(prices) >= 200:
                    ma200 = float(pd.Series(prices).rolling(200).mean().iloc[-1])
                
                # Volume check
                if 'volume' in df_quote.columns:
                    recent_vol = df_quote['volume'].iloc[-10:].mean()
                    hist_vol = df_quote['volume'].iloc[-60:].mean()
                    volume_percentile = recent_vol / hist_vol if hist_vol > 0 else 0.5
            
            return {
                'vni_current': vni_current,
                'vni_ma200': ma200,
                'market_pe_ratio': pe_current,
                'liquidity_percentile': volume_percentile
            }
            
        except Exception as e:
             print(f"Error fetching Market Regime: {e}")
             return {}
