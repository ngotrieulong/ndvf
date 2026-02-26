from abc import ABC, abstractmethod
from typing import Any, Dict

class IGraphStorage(ABC):
    @abstractmethod
    def save(self, graph_data: Any, path: str) -> None:
        pass
        
    @abstractmethod
    def load(self, path: str) -> Any:
        pass

class IExporter(ABC):
    @abstractmethod
    def export(self, data: Any, format: str = "json") -> str:
        """Export data to string format."""
        pass
