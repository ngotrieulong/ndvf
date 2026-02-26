import sys
import os
sys.path.append(os.getcwd())

from ndvf_mvp.domain.services.risk_aggregator_service import RiskAggregatorService

def print_result(name, res):
    print(f"Entities: {name}")
    print(f"VERDICT: {res.safety_verdict.value} (IC: {res.ic_final:.2f})")
    print(f"Action: {res.recommended_action}")
    if res.veto_trigger_reasons:
        print(f"⛔ VETO TRIGGERED: {res.veto_trigger_reasons}")
    if res.secondary_concerns:
        print(f"⚠️ Concerns: {res.secondary_concerns}")
    # Inspect Pillar Scores
    print(f"  Pillars: Context={res.s_context:.2f}, Sector={res.s_sector:.2f}, Entity={res.s_entity:.2f}")
    print("-" * 30)

def main():
    aggregator = RiskAggregatorService()
    
    # Common Context
    macro_safe = {'usdvnd_change_30d': 0.1, 'sbv_rate_change_90d': 0.0}
    market_safe = {'vni_current': 1250, 'vni_ma200': 1200, 'market_pe_ratio': 14.0}
    
    # 1. SAFE CASE
    print("🧪 TEST 1: SAFE CASE")
    # Sector: Strong Breadth
    # Entity: OSI = 100/1000 = 0.1 (Safe)
    res1 = aggregator.assess_risk(
        "SAFE_BANK", macro_safe, market_safe, 
        sector_data=[{'symbol': 'A', 'return_1m': 0.05}] * 5, # 5 Advancing
        entity_fundamental={'z_score': 3.0},
        entity_flow={'buy_vol': 10000, 'buy_count': 100, 'sell_vol': 1000, 'sell_count': 100}, # AvgBuy=100, AvgSell=10, OSI=0.1
        entity_network={}, entity_event={}
    )
    print_result("SAFE_BANK", res1)

    # 2. OSI DISTRIBUTION (Shark Exit)
    print("\n🧪 TEST 2: OSI SHARK EXIT")
    # Entity: OSI = AvgSell(100) / AvgBuy(20) = 5.0 (> 2.0)
    res2 = aggregator.assess_risk(
        "OSI_DANGER_BANK", macro_safe, market_safe,
        sector_data=[{'symbol': 'A', 'return_1m': 0.05}] * 5,
        entity_fundamental={'z_score': 3.0},
        entity_flow={'buy_vol': 2000, 'buy_count': 100, 'sell_vol': 10000, 'sell_count': 100}, # OSI=5.0
        entity_network={}, entity_event={}
    )
    print_result("OSI_DANGER_BANK", res2)
    
    # 3. SECTOR DISTORTION (Breadth)
    print("\n🧪 TEST 3: SECTOR DISTORTION (GREEN SHELL RED HEART)")
    # Sector: Return +5% (High), but Breadth 1/5 Advancing (0.2 < 0.3)
    # 1 Stock UP 30%, 4 Stocks DOWN -1% -> Avg > 0 but Breadth Bad.
    peers = [{'symbol': 'A', 'return_1m': 0.30}] + [{'symbol': 'B', 'return_1m': -0.01}] * 4
    
    res3 = aggregator.assess_risk(
        "DISTORTED_SECTOR_BANK", macro_safe, market_safe,
        sector_data=peers,
        entity_fundamental={'z_score': 3.0},
        entity_flow={'buy_vol': 100, 'buy_count': 1, 'sell_vol': 100, 'sell_count': 100}, # Safe Flow
        entity_network={}, entity_event={}
    )
    print_result("DISTORTED_SECTOR_BANK", res3)

if __name__ == "__main__":
    main()
