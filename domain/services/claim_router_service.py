from typing import Dict, Callable, List, Any
import numpy as np
from ndvf_mvp.domain.models.claim import (
    AtomicClaim, VerificationMethod, VerificationResult, 
    TrendDirection, ValuationJudgment
)
from ndvf_mvp.domain.models.causal import CausalDirection
from ndvf_mvp.domain.services.fact_kg_service import FactKGService
from ndvf_mvp.domain.services.causal_kg_service import CausalKGService
from ndvf_mvp.domain.services.semantic_bridge_service import SemanticBridgeService

class ClaimRouterService:
    def __init__(
        self,
        fact_kg: FactKGService,
        causal_kg: CausalKGService,
        bridge: SemanticBridgeService
    ):
        self.fact_kg = fact_kg
        self.causal_kg = causal_kg
        self.bridge = bridge
        
        self._strategies: Dict[VerificationMethod, Callable] = {
            VerificationMethod.FACT_KG_EXACT_MATCH: self._verify_metric_exact,
            VerificationMethod.FACT_KG_TIMESERIES: self._verify_trend,
            VerificationMethod.FACT_KG_PERCENTILE: self._verify_valuation,
            VerificationMethod.CAUSAL_KG_TRAVERSAL: self._verify_causal,
        }

    def route_and_verify(self, claim: AtomicClaim) -> VerificationResult:
        strategy = self._strategies.get(claim.verification_method)
        if not strategy:
            return self._create_result(claim, "UNSUPPORTED", 0.0, "Method not implemented")
        return strategy(claim)

    def _create_result(self, claim: AtomicClaim, verdict: str, conf: float, expl: str, data_availability: float=0.0, source_credibility: float=0.0) -> VerificationResult:
        return VerificationResult(
            claim_id=claim.id,
            claim_type=claim.type,
            verdict=verdict,
            confidence=conf,
            method_used=claim.verification_method,
            explanation=expl,
            supporting_facts=[],
            contradicting_facts=[],
            data_availability=data_availability,
            source_credibility=source_credibility
        )

    def _verify_metric_exact(self, claim: AtomicClaim) -> VerificationResult:
        return self._create_result(claim, "INCONCLUSIVE", 0.0, "FactKG Metric Lookup Pending Impl")

    def _verify_trend(self, claim: AtomicClaim) -> VerificationResult:
        return self._create_result(claim, "INCONCLUSIVE", 0.0, "FactKG History Lookup Pending Impl")

    def _verify_valuation(self, claim: AtomicClaim) -> VerificationResult:
        return self._create_result(claim, "INCONCLUSIVE", 0.0, "FactKG Percentile Lookup Pending Impl")

    def _verify_causal(self, claim: AtomicClaim) -> VerificationResult:
        if not claim.causal_cause_id or not claim.causal_effect_id:
             return self._create_result(claim, "UNSUPPORTED", 0.0, "Missing causal factors")
             
        # ENUM CONVERSION FIX:
        # AtomicClaim stores direction as string "POSITIVE"/"NEGATIVE"
        # Bridge/Causal Service expects CausalDirection Enum
        try:
            expected_dir = CausalDirection[claim.causal_direction]
        except (KeyError, ValueError):
            # Fallback or error
            try:
                expected_dir = CausalDirection.POSITIVE if claim.causal_direction == "POSITIVE" else CausalDirection.NEGATIVE
            except:
                expected_dir = CausalDirection.POSITIVE

        res = self.bridge.verify_causal_relationship_with_data(
            company_symbol=claim.entity,
            cause_id=claim.causal_cause_id,
            effect_id=claim.causal_effect_id,
            expected_direction=expected_dir
        )
        
        verdict = "VERIFIED" if res["overall_verdict"] == "VERIFIED" else (
            "REFUTED" if res["overall_verdict"] == "LOGIC_INVALID" else "INCONCLUSIVE"
        )
        
        # Mapping logic verified without data to VERIFIED for logic context
        if res["overall_verdict"] == "LOGIC_VERIFIED_DATA_UNAVAILABLE":
            verdict = "VERIFIED" 

        return self._create_result(
            claim, verdict, 0.8, 
            res.get("explanation", ""), 
            data_availability=1.0 if res.get("data_supports") is not None else 0.0,
            source_credibility=0.9
        )
