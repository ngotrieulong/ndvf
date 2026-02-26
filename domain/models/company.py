from dataclasses import dataclass, field
from typing import Optional, List
from .enums import NodeType

@dataclass
class Sector:
    name: str
    industry: str
    
    def __post_init__(self):
        self.node_type = NodeType.SECTOR

@dataclass
class Company:
    symbol: str
    name: str
    exchange: Optional[str] = None
    sector: Optional[Sector] = None
    
    def __post_init__(self):
        self.node_type = NodeType.COMPANY

    @property
    def node_id(self) -> str:
        return f"COMPANY:{self.symbol}"
