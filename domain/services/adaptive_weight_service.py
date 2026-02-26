from typing import List
from dataclasses import dataclass
from ndvf_mvp.domain.models.claim import VerificationResult

@dataclass
class WeightedScore:
    verifier_name: str
    base_confidence: float
    data_availability: float
    source_credibility: float
    
    @property
    def weight(self) -> float:
        return 0.5 * self.data_availability + 0.5 * self.source_credibility
    
    @property
    def weighted_confidence(self) -> float:
        return self.base_confidence * self.weight

class AdaptiveWeightAggregator:
    def compute_ic_score(self, results: List[VerificationResult]) -> float:
        if not results: return 0.0
        
        weighted_scores = []
        for res in results:
            conf_mult = self._verdict_to_mult(res.verdict)
            ws = WeightedScore(
                verifier_name=res.method_used.value,
                base_confidence=res.confidence * conf_mult,
                data_availability=res.data_availability,
                source_credibility=res.source_credibility
            )
            weighted_scores.append(ws)
            
        total_w_conf = sum(ws.weighted_confidence for ws in weighted_scores)
        total_weight = sum(ws.weight for ws in weighted_scores)
        
        if total_weight == 0: return 0.0
        return max(0.0, min(1.0, total_w_conf / total_weight))

    def _verdict_to_mult(self, verdict: str) -> float:
        return {
            "VERIFIED": 1.0,
            "REFUTED": 0.0,
            "DISPUTED": 0.5,
            "INCONCLUSIVE": 0.3,
            "UNSUPPORTED": 0.1
        }.get(verdict, 0.3)

    def explain_ic_score(self, results: List[VerificationResult]) -> str:
        lines = ["IC Score Breakdown:"]
        for res in results:
            conf_mult = self._verdict_to_mult(res.verdict)
            ws = WeightedScore(
                verifier_name=res.method_used.value,
                base_confidence=res.confidence * conf_mult,
                data_availability=res.data_availability,
                source_credibility=res.source_credibility
            )
            lines.append(
                f"  - {ws.verifier_name}: "
                f"Conf={ws.base_confidence:.2f}, W={ws.weight:.2f}, "
                f"Contrib={ws.weighted_confidence:.2f}"
            )
        ic = self.compute_ic_score(results)
        lines.append(f"  Final IC Score: {ic:.3f}")
        return "\n".join(lines)
