import yaml
import sys
import os
from pathlib import Path

# Ensure root path
sys.path.append(os.getcwd())

from ndvf_mvp.domain.models.causal import CausalFactor, CausalLink, CausalDirection, EvidenceType, MarketRegime
from ndvf_mvp.domain.services.causal_kg_service import CausalKGService
from ndvf_mvp.infrastructure.graph_engines.networkx_kg import NetworkXKnowledgeGraph

def seed_banking_causal_kg():
    print("🚀 Initializing Causal KG Seeding...")
    
    # Init
    kg_engine = NetworkXKnowledgeGraph()
    causal_service = CausalKGService(kg=kg_engine)
    
    # Load Config
    config_path = Path("ndvf_mvp/config/causal_seeds_banking.yaml")
    if not config_path.exists():
        print(f"❌ Config not found at {config_path}")
        return

    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
        
    # Factors
    print(f"📦 Loading {len(config['factors'])} factors...")
    for f_data in config['factors']:
        factor = CausalFactor(**f_data)
        causal_service.add_factor(factor)
        
    # Links
    print(f"🔗 Loading {len(config['causal_links'])} links...")
    for l_data in config['causal_links']:
        # Manual enum conversion
        l_data['direction'] = CausalDirection[l_data['direction']]
        l_data['evidence'] = EvidenceType[l_data['evidence']]
        l_data['valid_regimes'] = [MarketRegime[r] for r in l_data['valid_regimes']]
        
        link = CausalLink(**l_data)
        causal_service.add_link(link)
        
    print("✅ Seeding Complete!")
    
    # Verification Test
    print("\n🧪 Verifying Logic Path: Policy Rate -> Stock Valuation")
    path = causal_service.find_causal_path("sbv_policy_rate", "bank_stock_valuation")
    
    if path:
        print(f"   ✓ Path Found!")
        print(f"   ✓ Net Direction: {path.net_direction.value}")
        print(f"   ✓ Explanation: {path.explanation}")
    else:
        print("   ❌ No path found.")

if __name__ == "__main__":
    seed_banking_causal_kg()
