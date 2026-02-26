from typing import List, Optional
from ndvf_mvp.domain.interfaces.i_knowledge_graph import IKnowledgeGraph
from ndvf_mvp.domain.models.company import Company
from ndvf_mvp.domain.models.metric import Metric
from ndvf_mvp.domain.models.enums import EdgeType, NodeType

class FactKGService:
    def __init__(self, kg: IKnowledgeGraph):
        self.kg = kg

    def add_company(self, company: Company) -> str:
        """
        Adds a company node and its sector node (if exists) to the KG.
        Returns the company node_id.
        """
        # 1. Add Company Node
        self.kg.add_entity(
            node_id=company.node_id,
            node_type=NodeType.COMPANY,
            attrs={
                "name": company.name,
                "symbol": company.symbol,
                "exchange": company.exchange
            }
        )

        # 2. Add Sector Node & Edge if exists
        if company.sector:
            sector_id = f"SECTOR:{company.sector.industry}"
            self.kg.add_entity(
                node_id=sector_id,
                node_type=NodeType.SECTOR,
                attrs={
                    "name": company.sector.name,
                    "industry": company.sector.industry
                }
            )
            # Create Edge: Company -> Sector
            self.kg.add_relationship(
                source_id=company.node_id,
                target_id=sector_id,
                edge_type=EdgeType.BELONGS_TO,
                attrs={}
            )
            
        return company.node_id

    def add_metrics(self, metrics: List[Metric]) -> int:
        """
        Adds a list of metrics to the KG and links them to their companies.
        Returns number of metrics added.
        """
        count = 0
        for metric in metrics:
            # 1. Add Metric Node
            self.kg.add_entity(
                node_id=metric.node_id,
                node_type=NodeType.METRIC,
                attrs={
                    "name": metric.name,
                    "value": metric.metric_value.value,
                    "unit": metric.metric_value.unit,
                    "year": metric.time_point.year,
                    "quarter": metric.time_point.quarter
                }
            )

            # 2. Link to Company (HAS_METRIC)
            company_id = f"COMPANY:{metric.company_symbol}"
            # Note: We assume company node might already exist or will be added. 
            # If strict consistency is needed, we could check self.kg.get_node(company_id)
            
            self.kg.add_relationship(
                source_id=company_id,
                target_id=metric.node_id,
                edge_type=EdgeType.HAS_METRIC,
                attrs={"time_point": str(metric.time_point)}
            )
            count += 1
            
        return count
