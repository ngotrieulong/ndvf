import sys
import os
sys.path.append(os.getcwd())

from ndvf_mvp.infrastructure.repositories.vnstock_finance_repository import VnstockFinanceRepository
from ndvf_mvp.infrastructure.repositories.vnstock_company_repository import VnstockCompanyRepository

def main():
    print("🚀 Verifying KG Data Connectors (Pro)...")
    
    # 1. Fact KG Data
    print("\n[1] Testing Finance Repository (Fact KG)...")
    try:
        fin_repo = VnstockFinanceRepository()
        symbol = "VCB"
        
        # Profile
        profile = fin_repo.get_company_profile(symbol)
        print(f"   Profile: {profile}")
        
        # Ratios
        ratios = fin_repo.get_financial_ratios(symbol)
        print(f"   Ratios: {ratios}")
        
        # Financials
        stmts = fin_repo.get_financial_statements(symbol, years=1)
        print(f"   Financials (Rows): {len(stmts)}")
        
    except Exception as e:
        print(f"   ❌ Finance Repo Error: {e}")

    # 2. Causal KG Data
    print("\n[2] Testing Company Repository (Causal KG)...")
    try:
        comp_repo = VnstockCompanyRepository()
        target = "VIC" # Conglomerate with many subs
        
        print(f"   Fetching network for {target}...")
        subs = comp_repo.get_subsidiaries(target)
        print(f"   Subsidiaries Found: {len(subs)}")
        if subs:
            print(f"   Sample: {subs[0]}")
            
        officers = comp_repo.get_officers(target)
        print(f"   Officers Found: {len(officers)}")
            
    except Exception as e:
         print(f"   ❌ Company Repo Error: {e}")

if __name__ == "__main__":
    main()
