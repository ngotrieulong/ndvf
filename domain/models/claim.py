from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List, Dict, Any

class ClaimType(str, Enum):
    METRIC = "METRIC"           # "VCB lãi 15,000 tỷ Q3"
    TREND = "TREND"             # "Lãi suất đang giảm mạnh"
    CAUSAL = "CAUSAL"           # "Rate giảm -> Valuation tăng"
    VALUATION = "VALUATION"     # "VCB đang undervalued"
    SIGNAL = "SIGNAL"           # "SAB buy khi P/E < 15"
    EVENT = "EVENT"             # "VCB vừa mua lại cổ phiếu"

class TrendDirection(str, Enum):
    UP = "UP"
    DOWN = "DOWN"
    FLAT = "FLAT"
    VOLATILE = "VOLATILE"

class TrendIntensity(str, Enum):
    WEAK = "WEAK"           # < 2% change
    MODERATE = "MODERATE"   # 2-5% change
    STRONG = "STRONG"       # > 5% change

class ValuationJudgment(str, Enum):
    UNDERVALUED = "UNDERVALUED"
    FAIRLY_VALUED = "FAIRLY_VALUED"
    OVERVALUED = "OVERVALUED"

class VerificationMethod(str, Enum):
    FACT_KG_EXACT_MATCH = "fact_kg_exact"
    FACT_KG_TIMESERIES = "fact_kg_timeseries"
    FACT_KG_PERCENTILE = "fact_kg_percentile"
    CAUSAL_KG_TRAVERSAL = "causal_kg_traversal"
    SECTOR_TREND_PROXY = "sector_trend_proxy"
    SIGNAL_BACKTEST = "signal_backtest"

@dataclass
class AtomicClaim:
    """
    An atomic claim that cannot be split further. Output of Decomposer.
    """
    id: str
    type: ClaimType
    entity: str                     # Ticker symbol
    text: str                       # Original text segment
    extracted_from: str             # Source sentence
    
    # Type-specific fields (nullable)
    metric_name: Optional[str] = None
    metric_value: Optional[float] = None
    metric_unit: Optional[str] = None
    
    trend_direction: Optional[TrendDirection] = None
    trend_intensity: Optional[TrendIntensity] = None
    trend_timeframe: Optional[str] = None
    
    causal_cause_id: Optional[str] = None
    causal_effect_id: Optional[str] = None
    causal_direction: Optional[str] = None
    
    valuation_judgment: Optional[ValuationJudgment] = None
    valuation_metric: Optional[str] = None
    
    # Routing
    verification_method: VerificationMethod = VerificationMethod.FACT_KG_EXACT_MATCH
    priority: int = 1

@dataclass
class VerificationResult:
    """Result of verifying an atomic claim"""
    claim_id: str
    claim_type: ClaimType
    
    verdict: str  # "VERIFIED", "REFUTED", "INCONCLUSIVE", "DISPUTED", "UNSUPPORTED"
    confidence: float  # [0, 1]
    
    method_used: VerificationMethod
    explanation: str
    
    supporting_facts: List[Dict[str, Any]]
    contradicting_facts: List[Dict[str, Any]]
    
    data_availability: float  # [0, 1]
    source_credibility: float # [0, 1]

@dataclass
class DecomposedClaims:
    """Output of Decomposer"""
    source_text: str
    entity: str
    atomic_claims: List[AtomicClaim]
    confidence: float

    @property
    def num_claims(self) -> int:
        return len(self.atomic_claims)
