import sys
import os
import yaml
from pathlib import Path

sys.path.append(os.getcwd())

from ndvf_mvp.infrastructure.graph_engines.networkx_kg import NetworkXKnowledgeGraph
from ndvf_mvp.domain.services.fact_kg_service import FactKGService
from ndvf_mvp.domain.services.causal_kg_service import CausalKGService
from ndvf_mvp.domain.services.semantic_bridge_service import SemanticBridgeService
from ndvf_mvp.domain.services.decomposer_service import RuleBasedDecomposerService
from ndvf_mvp.domain.services.claim_router_service import ClaimRouterService
from ndvf_mvp.domain.services.adaptive_weight_service import AdaptiveWeightAggregator
from ndvf_mvp.application.orchestrators.ndvf_pipeline_orchestrator import NDVFVerificationPipeline
# Seeding
from ndvf_mvp.domain.models.causal import CausalFactor, CausalLink, CausalDirection, EvidenceType, MarketRegime

def setup_e2e_pipeline():
    print("⚙️ Setting up NDVF Pipeline...")
    kg = NetworkXKnowledgeGraph()
    fact_service = FactKGService(kg)
    causal_service = CausalKGService(kg)
    bridge_service = SemanticBridgeService(fact_service, causal_service)
    
    decomposer = RuleBasedDecomposerService()
    router = ClaimRouterService(fact_service, causal_service, bridge_service)
    aggregator = AdaptiveWeightAggregator()
    
    pipeline = NDVFVerificationPipeline(decomposer, router, aggregator)
    
    # SEEDING CAUSAL KG
    config_path = Path("ndvf_mvp/config/causal_seeds_banking.yaml")
    if config_path.exists():
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        for f_data in config.get('factors', []):
            causal_service.add_factor(CausalFactor(**f_data))
        for l_data in config.get('causal_links', []):
            l_data['direction'] = CausalDirection[l_data['direction']]
            l_data['evidence'] = EvidenceType[l_data['evidence']]
            l_data['valid_regimes'] = [MarketRegime[r] for r in l_data['valid_regimes']]
            causal_service.add_link(CausalLink(**l_data))
        print("✅ Seeding Complete.")
    else:
        print("⚠️ Warning: Seeds not found.")
        
    return pipeline

def verify_and_print(pipeline, text):
    print(f"🔧 Verifying: '{text}'")
    result = pipeline.verify_claim(text)
    
    # print detailed explanation
    for i, res in enumerate(result["atomic_claims"]):
        print(f"   [{i}] Type: {res['type']}, Verdict: {res['verdict']}")
        print(f"       Expl: {res['explanation']}")
    
    print(f"   IC Score: {result['ic_score']:.3f}")
    if "ic_explanation" in result:
        print(result["ic_explanation"])
    print("-" * 30)

if __name__ == "__main__":
    pipeline = setup_e2e_pipeline()
    
    verify_and_print(pipeline, "Lãi suất tăng làm lợi nhuận giảm")
    verify_and_print(pipeline, "VCB lãi 15000 tỷ")
    verify_and_print(pipeline, "VCB undervalued vì lãi suất giảm")
