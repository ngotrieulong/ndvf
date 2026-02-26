import sys
import os
sys.path.append(os.getcwd())

from ndvf_mvp.domain.services.risk_aggregator_service import RiskAggregatorService
from ndvf_mvp.infrastructure.repositories.vnstock_context_repository import VnstockContextRepository
from ndvf_mvp.infrastructure.repositories.vnstock_entity_repository import VnstockEntityRepository
from ndvf_mvp.infrastructure.repositories.vnstock_sector_repository import VnstockSectorRepository

def print_result(symbol, res):
    print(f"\n📊 ASSESSMENT FOR: {symbol}")
    print(f"VERDICT: {res.safety_verdict.value} (IC: {res.ic_final:.2f})")
    print(f"Action: {res.recommended_action}")
    
    if res.veto_trigger_reasons:
        print(f"⛔ VETO TRIGGERED: {res.veto_trigger_reasons}")
    
    print(f"  Pillars:")
    print(f"    Context: {res.s_context:.2f} (Macro Penalty: {res.macro_penalty_multiplier:.2f})")
    print(f"    Sector:  {res.s_sector:.2f}")
    print(f"    Entity:  {res.s_entity:.2f}")
    
    if res.secondary_concerns:
        print(f"⚠️ Concerns: {res.secondary_concerns}")
    print("-" * 40)

def main():
    print("🚀 STARTED 3-PILLAR RISK MODEL (LIVE DATA)...")
    
    # 1. Initialize Repos
    try:
        ctx_repo = VnstockContextRepository()
        ent_repo = VnstockEntityRepository()
        sec_repo = VnstockSectorRepository()
        aggregator = RiskAggregatorService()
    except Exception as e:
        print(f"❌ Failed to init repositories: {e}")
        return

    # 2. Fetch Shared Context
    print("Fetching Context (Macro/Market)...")
    macro_data = ctx_repo.get_macro_context()
    market_data = ctx_repo.get_market_regime()
    print(f"   Context Ready. Market PE: {market_data.get('market_pe_ratio', 'N/A')}")

    # 3. Test Cases
    targets = ['VCB', 'NVL'] # Safe Bank vs Risky Property
    
    for symbol in targets:
        print(f"\nAnalyzing {symbol}...")
        try:
            # Fetch Entity Data
            fund = ent_repo.get_fundamental_data(symbol)
            flow = ent_repo.get_flow_data(symbol)
            evt = ent_repo.get_event_data(symbol)
            net = ent_repo.get_network_data(symbol)
            
            # Fetch Sector Data
            # Naive sector mapping for MVP
            sector = "Banking" if symbol == 'VCB' else "Real Estate"
            sector_peers = sec_repo.get_sector_data(sector)
            
            # Run Assessment
            result = aggregator.assess_risk(
                symbol, macro_data, market_data, sector_peers,
                fund, flow, net, evt
            )
            
            print_result(symbol, result)
            
        except Exception as e:
            print(f"❌ Error analyzing {symbol}: {e}")

if __name__ == "__main__":
    main()
