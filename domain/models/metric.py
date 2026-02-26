from dataclasses import dataclass
from typing import Optional, Union, Any
from datetime import datetime, date
from .enums import NodeType

@dataclass
class TimePoint:
    value: Union[date, str]  # e.g., "2023-Q3" or date(2023, 1, 1) or "2023"
    year: int
    quarter: Optional[int] = None
    
    def __post_init__(self):
        self.node_type = NodeType.TIME_POINT

    def __str__(self):
        if self.quarter:
            return f"{self.year}-Q{self.quarter}"
        return str(self.value)

@dataclass
class MetricValue:
    value: float
    unit: str = "VND"
    currency: str = "VND"

@dataclass
class Metric:
    name: str
    metric_value: MetricValue
    time_point: TimePoint
    company_symbol: str
    source_id: Optional[str] = None
    
    def __post_init__(self):
        self.node_type = NodeType.METRIC

    @property
    def node_id(self) -> str:
        return f"METRIC:{self.company_symbol}:{self.name}:{self.time_point}"
