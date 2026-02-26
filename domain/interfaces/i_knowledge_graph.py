from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional

class IKnowledgeGraph(ABC):
    @abstractmethod
    def add_entity(self, node_id: str, node_type: str, attrs: Dict[str, Any]) -> None:
        pass
        
    @abstractmethod
    def add_relationship(self, source_id: str, target_id: str, edge_type: str, attrs: Dict[str, Any]) -> None:
        pass
        
    @abstractmethod
    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_node_attributes(self, node_id: str) -> Dict[str, Any]:
        """Return all attributes of a node."""
        pass
        
    @abstractmethod
    def get_neighbors(self, node_id: str, edge_type: Optional[str] = None) -> List[str]:
        pass
        
    @abstractmethod
    def find_shortest_path(self, start_node_id: str, end_node_id: str) -> List[str]:
        """
        Finds the shortest path between two nodes.
        Returns a list of node IDs in the path.
        """
        pass

    @abstractmethod
    def export_stats(self) -> Dict[str, Any]:
        """Return statistics about the graph (node count, edge count by type)."""
        pass
