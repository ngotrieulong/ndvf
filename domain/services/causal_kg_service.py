from typing import List, Optional, Tuple
# CLEAN ARCHITECTURE: No networkx import here!
from ndvf_mvp.domain.models.causal import (
    CausalFactor, CausalLink, CausalPath, 
    CausalDirection, MarketRegime
)
from ndvf_mvp.domain.interfaces.i_knowledge_graph import IKnowledgeGraph

class CausalKGService:
    def __init__(self, kg: IKnowledgeGraph):
        self.kg = kg
        # Inherently using the graph capability of the IKnowledgeGraph implementation

    def add_factor(self, factor: CausalFactor) -> str:
        node_id = f"FACTOR:{factor.id}"
        self.kg.add_entity(node_id, "CAUSAL_FACTOR", factor.__dict__)
        return node_id

    def add_link(self, link: CausalLink) -> str:
        link_node_id = f"LINK:{link.id}"
        # 1. Add Link Node (Reified)
        self.kg.add_entity(link_node_id, "CAUSAL_LINK", link.__dict__)
        
        # 2. Add Relationships
        # Cause -> Link -> Effect
        # Note: Directions are strict to ensure traversal works as expected
        self.kg.add_relationship(f"FACTOR:{link.cause_id}", link_node_id, "IS_CAUSE_OF", {})
        self.kg.add_relationship(link_node_id, f"FACTOR:{link.effect_id}", "HAS_EFFECT_ON", {})
        
        return link_node_id

    def find_causal_path(self, start_factor_id: str, end_factor_id: str) -> Optional[CausalPath]:
        start_node = f"FACTOR:{start_factor_id}"
        end_node = f"FACTOR:{end_factor_id}"
        
        # 1. Delegate path finding to Infrastructure (via Interface)
        path_node_ids = self.kg.find_shortest_path(start_node, end_node)
        
        if not path_node_ids:
            return None

        # 2. Reconstruct Business Objects (Rehydration)
        links = []
        # Path structure is typically: FactorA -> LinkNode1 -> FactorB -> LinkNode2 -> FactorC
        # We assume the path contains the Link Nodes which hold the business logic attributes.
        
        for node_id in path_node_ids:
            if node_id.startswith("LINK:"):
                # Retrieve full object attrs from the 'Database' (Graph)
                attrs = self.kg.get_node_attributes(node_id)
                # Reconstruct Domain Object
                if attrs:
                    # Filter out internal graph keys if any (like node_type) before strict dataclass init
                    clean_attrs = {k: v for k, v in attrs.items() if k != "node_type"}
                    try:
                        # Convert string Enums back to Enum objects if needed, 
                        # but dataclasses usually handle string-enum matching or we rely on string values in MVP
                        # For now, let's trust the storage returned compatible dicts (strings for Enums)
                        
                        # Fix Enum Deserialization manually if they are strings
                        # (Dataclasses with Enums can be tricky if expecting objects but getting strings)
                        # Quick mixin to handle string-based Enums:
                        if isinstance(clean_attrs.get('direction'), str):
                            clean_attrs['direction'] = CausalDirection(clean_attrs['direction'])
                        # (Skipping others for brevity in MVP, but production would need full hydration)

                        link_obj = CausalLink(**clean_attrs)
                        links.append(link_obj)
                    except Exception as e:
                        print(f"Warning: Failed to hydrate link {node_id}: {e}")
                        continue
        
        if not links:
            return None

        # 3. Calculate Path Logic (Domain Pure Logic)
        return self._calculate_path_metrics(start_factor_id, end_factor_id, links)

    def _calculate_path_metrics(self, start_id: str, end_id: str, links: List[CausalLink]) -> CausalPath:
        total_strength = 1.0
        total_lag = 0
        neg_count = 0
        
        for link in links:
            total_strength *= link.strength
            total_lag += link.lag_days
            if link.direction == CausalDirection.NEGATIVE:
                neg_count += 1
        
        net_direction = CausalDirection.POSITIVE if neg_count % 2 == 0 else CausalDirection.NEGATIVE
        
        return CausalPath(
            start_factor_id=start_id,
            end_factor_id=end_id,
            links=links,
            total_strength=total_strength,
            total_lag_days=total_lag,
            net_direction=net_direction
        )

    def verify_causal_claim(self, cause_id: str, effect_id: str, claimed_direction: CausalDirection) -> Tuple[bool, Optional[CausalPath], str]:
        path = self.find_causal_path(cause_id, effect_id)
        
        if not path:
             return False, None, f"No causal path logic found between {cause_id} and {effect_id}."
             
        if path.net_direction != claimed_direction:
             return False, path, f"Logic Conflict: Path expects {path.net_direction.value}, Claim says {claimed_direction.value}. Path: {path.explanation}"
             
        return True, path, f"Logic Verified: {path.explanation}"
