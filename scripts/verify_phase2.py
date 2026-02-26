import sys
import os
import pandas as pd

# Ensure the project root is in python path
sys.path.append(os.getcwd())

from ndvf_mvp.infrastructure.graph_engines.networkx_kg import NetworkXKnowledgeGraph
from ndvf_mvp.infrastructure.repositories.vnstock_finance_repository import VnstockFinanceRepository
from ndvf_mvp.infrastructure.repositories.vnstock_mappers import VnstockMapper

def verify_infrastructure():
    print("🚀 Starting Phase 2 Verification...")

    # 1. Test NetworkX KG
    print("\n[1] Testing NetworkXKnowledgeGraph...")
    try:
        kg = NetworkXKnowledgeGraph()
        kg.add_entity("COMPANY:VCB", "COMPANY", {"name": "Vietcombank"})
        kg.add_entity("SECTOR:BANK", "SECTOR", {"name": "Banking"})
        kg.add_relationship("COMPANY:VCB", "SECTOR:BANK", "BELONGS_TO", {})
        
        node = kg.get_node("COMPANY:VCB")
        neighbors = kg.get_neighbors("COMPANY:VCB")
        
        if node and "SECTOR:BANK" in neighbors:
            print(f"✅ Graph operations working. Node: {node['name']}, Neighbors: {neighbors}")
        else:
            print("❌ Graph operations failed.")
            return
    except Exception as e:
        print(f"❌ Graph Engine Error: {e}")
        return

    # 2. Test Repository (Mock)
    print("\n[2] Testing VnstockFinanceRepository (Mock)...")
    try:
        repo = VnstockFinanceRepository()
        profile = repo.get_company_profile("VCB")
        print(f"✅ Repository returned profile: {profile['company_name']}")
    except Exception as e:
        print(f"❌ Repository Error: {e}")
        return

    # 3. Test Mapper
    print("\n[3] Testing Mapper...")
    try:
        # Mock DataFrame
        data = {
            "year": [2023],
            "quarter": [1],
            "revenue": [1000.0],
            "net_profit": [200.0]
        }
        df = pd.DataFrame(data)
        metrics = VnstockMapper.to_metrics(df, "VCB")
        
        if len(metrics) == 2:
            print(f"✅ Mapper created {len(metrics)} metrics. Sample: {metrics[0].node_id}")
        else:
            print(f"❌ Mapper failed. Expected 2 metrics, got {len(metrics)}")
            return
            
        # Test Company Map
        prof_data = {"symbol": "ACB", "company_name": "Asia Commercial Bank", "industry": "Banking"}
        company = VnstockMapper.to_company(prof_data)
        if company.symbol == "ACB":
            print(f"✅ Mapper created company: {company.name}")
        else:
             print("❌ Mapper failed to create company.")
             
    except Exception as e:
         print(f"❌ Mapper Error: {e}")
         return

    print("\n🎉 Phase 2 Verification Passed!")

if __name__ == "__main__":
    verify_infrastructure()
