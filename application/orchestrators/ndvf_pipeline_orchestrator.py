from typing import Dict, Any, List
from ndvf_mvp.domain.services.decomposer_service import RuleBasedDecomposerService
from ndvf_mvp.domain.services.claim_router_service import ClaimRouterService
from ndvf_mvp.domain.services.adaptive_weight_service import AdaptiveWeightAggregator

class NDVFVerificationPipeline:
    def __init__(
        self,
        decomposer: RuleBasedDecomposerService,
        router: ClaimRouterService,
        aggregator: AdaptiveWeightAggregator
    ):
        self.decomposer = decomposer
        self.router = router
        self.aggregator = aggregator

    def verify_claim(self, claim_text: str) -> Dict[str, Any]:
        print(f"🔧 STEP 1: Decomposition of '{claim_text}'")
        decomposed = self.decomposer.decompose(claim_text)
        print(f"   Found {decomposed.num_claims} atomic claims")
        
        verification_results = []
        print("\n🔍 STEP 2: Verification")
        for claim in decomposed.atomic_claims:
            res = self.router.route_and_verify(claim)
            verification_results.append(res)
            print(f"   - {claim.type.value}: {res.verdict} (Conf={res.confidence:.2f})")
            
        print("\n📊 STEP 3: IC Score")
        ic_score = self.aggregator.compute_ic_score(verification_results)
        explanation = self.aggregator.explain_ic_score(verification_results)
        print(f"   IC: {ic_score:.3f}")
        
        return {
            "entity": decomposed.entity,
            "ic_score": ic_score,
            "ic_explanation": explanation,
            "atomic_claims": [
                {
                    "text": c.text,
                    "type": c.type.value,
                    "verdict": r.verdict,
                    "confidence": r.confidence,
                    "explanation": r.explanation
                }
                for c, r in zip(decomposed.atomic_claims, verification_results)
            ]
        }
