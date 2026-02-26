from typing import Dict, List, Any, Optional
import networkx as nx
from ndvf_mvp.domain.interfaces.i_knowledge_graph import IKnowledgeGraph

class NetworkXKnowledgeGraph(IKnowledgeGraph):
    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def add_entity(self, node_id: str, node_type: str, attrs: Dict[str, Any]) -> None:
        self.graph.add_node(node_id, node_type=node_type, **attrs)

    def add_relationship(self, source_id: str, target_id: str, edge_type: str, attrs: Dict[str, Any]) -> None:
        self.graph.add_edge(source_id, target_id, edge_type=edge_type, **attrs)

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        if self.graph.has_node(node_id):
            return dict(self.graph.nodes[node_id])
        return None
    
    def get_node_attributes(self, node_id: str) -> Dict[str, Any]:
        if self.graph.has_node(node_id):
            return dict(self.graph.nodes[node_id])
        return {}

    def get_neighbors(self, node_id: str, edge_type: Optional[str] = None) -> List[str]:
        if not self.graph.has_node(node_id):
            return []
        
        if edge_type:
            # Filter neighbors by edge type
            neighbors = []
            for neighbor in self.graph.successors(node_id):
                # Check all edges between node_id and neighbor
                edge_data = self.graph.get_edge_data(node_id, neighbor)
                for key, attrs in edge_data.items():
                    if attrs.get("edge_type") == edge_type:
                        neighbors.append(neighbor)
                        break
            return neighbors
        
        return list(self.graph.successors(node_id))
    
    def find_shortest_path(self, start_node_id: str, end_node_id: str) -> List[str]:
        try:
            if not self.graph.has_node(start_node_id) or not self.graph.has_node(end_node_id):
                return []
            return nx.shortest_path(self.graph, start_node_id, end_node_id)
        except nx.NetworkXNoPath:
            return []
        except Exception as e:
            print(f"Graph Infra Error: {e}")
            return []

    def export_stats(self) -> Dict[str, Any]:
        return {
            "num_nodes": self.graph.number_of_nodes(),
            "num_edges": self.graph.number_of_edges(),
            "density": nx.density(self.graph),
            "node_types": self._count_node_types()
        }

    def _count_node_types(self) -> Dict[str, int]:
        counts = {}
        for _, attrs in self.graph.nodes(data=True):
            ntype = attrs.get("node_type", "UNKNOWN")
            counts[ntype] = counts.get(ntype, 0) + 1
        return counts
