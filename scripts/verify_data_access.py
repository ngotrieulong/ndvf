import sys
import os
sys.path.append(os.getcwd())

from ndvf_mvp.infrastructure.repositories.vnstock_context_repository import VnstockContextRepository
from ndvf_mvp.infrastructure.repositories.vnstock_entity_repository import VnstockEntityRepository
from ndvf_mvp.infrastructure.repositories.vnstock_sector_repository import VnstockSectorRepository

def main():
    print("🚀 Verifying Vnstock Pro Data Access...")
    
    # 1. Context
    print("\n[1] Testing Context Repository...")
    try:
        ctx_repo = VnstockContextRepository()
        macro = ctx_repo.get_macro_context()
        print(f"   Macro: {macro}")
        market = ctx_repo.get_market_regime()
        print(f"   Market: {market}")
    except Exception as e:
        print(f"   ❌ Context Error: {e}")

    # 2. Entity (VCB)
    print("\n[2] Testing Entity Repository (VCB)...")
    try:
        ent_repo = VnstockEntityRepository()
        fund = ent_repo.get_fundamental_data("VCB")
        print(f"   Fundamental: {fund}")
        flow = ent_repo.get_flow_data("VCB")
        print(f"   Flow (OSI): {flow}")
        evt = ent_repo.get_event_data("VCB")
        print(f"   Event: {evt}")
    except Exception as e:
         print(f"   ❌ Entity Error: {e}")

    # 3. Sector
    print("\n[3] Testing Sector Repository (Banking)...")
    try:
        sec_repo = VnstockSectorRepository()
        peers = sec_repo.get_sector_data("Banking")
        print(f"   Peers: {len(peers)} fetched.")
        if peers:
            print(f"   Sample: {peers[0]}")
    except Exception as e:
        print(f"   ❌ Sector Error: {e}")

if __name__ == "__main__":
    main()
