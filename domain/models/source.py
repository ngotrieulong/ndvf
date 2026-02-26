from dataclasses import dataclass
from enum import Enum
from typing import Optional
from .enums import NodeType

class SourceTier(str, Enum):
    TIER_1_OFFICIAL = "TIER_1"      # SSC, CafeF, HSX
    TIER_2_REPUTABLE = "TIER_2"     # Major newspapers
    TIER_3_COMMUNITY = "TIER_3"     # Forums, social media

@dataclass
class Source:
    name: str
    url: Optional[str] = None
    tier: SourceTier = SourceTier.TIER_3_COMMUNITY
    reliability_score: float = 0.5
    
    def __post_init__(self):
        self.node_type = NodeType.SOURCE

    @property
    def node_id(self) -> str:
        # Simple normalization for ID
        clean_name = self.name.upper().replace(" ", "_")
        return f"SOURCE:{clean_name}"
