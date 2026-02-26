from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List

class CausalDirection(str, Enum):
    POSITIVE = "POSITIVE"      # A increases -> B increases
    NEGATIVE = "NEGATIVE"      # A increases -> B decreases
    CONDITIONAL = "CONDITIONAL" 
    NONLINEAR = "NONLINEAR"

class EvidenceType(str, Enum):
    TEXTBOOK = "TEXTBOOK"
    EMPIRICAL = "EMPIRICAL"
    EXPERT_CONSENSUS = "EXPERT"
    REGULATORY = "REGULATORY"

class MarketRegime(str, Enum):
    NORMAL = "NORMAL"
    CRISIS = "CRISIS"
    EXPANSION = "EXPANSION"
    ALL = "ALL"

@dataclass
class CausalFactor:
    id: str
    name: str
    category: str  # macro, company, market
    description: str
    measurable: bool
    fact_kg_metric_type: Optional[str] = None

@dataclass
class CausalLink:
    id: str
    cause_id: str
    effect_id: str
    direction: CausalDirection
    strength: float
    lag_days: int
    evidence: EvidenceType
    confidence: float
    valid_regimes: List[MarketRegime]
    rationale: str
    source_reference: Optional[str] = None

@dataclass
class CausalPath:
    start_factor_id: str
    end_factor_id: str
    links: List[CausalLink]
    total_strength: float
    total_lag_days: int
    net_direction: CausalDirection

    @property
    def explanation(self) -> str:
        steps = []
        for link in self.links:
            steps.append(
                f"{link.cause_id} -> {link.effect_id} "
                f"({link.direction.value}, Ls={link.strength:.2f})"
            )
        return " -> ".join(steps)
