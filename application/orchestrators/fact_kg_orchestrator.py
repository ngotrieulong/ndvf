from typing import List, Dict, Any
from ndvf_mvp.domain.interfaces.i_data_provider import IFinanceProvider
from ndvf_mvp.domain.interfaces.i_knowledge_graph import IKnowledgeGraph
from ndvf_mvp.domain.services.fact_kg_service import FactKGService
from ndvf_mvp.infrastructure.repositories.vnstock_mappers import VnstockMapper

class FactKGOrchestrator:
    def __init__(self, 
                 finance_repo: IFinanceProvider,
                 kg: IKnowledgeGraph):
        self.finance_repo = finance_repo
        self.kg = kg
        self.fact_service = FactKGService(kg)

    def populate(self, symbols: List[str]) -> Dict[str, Any]:
        """
        Orchestrates the population of Fact KG for given symbols.
        Returns statistics of the population run.
        """
        results = {"companies_added": 0, "metrics_added": 0, "errors": []}

        for symbol in symbols:
            try:
                # 1. Fetch Data
                profile_dict = self.finance_repo.get_company_profile(symbol)
                financials_df = self.finance_repo.get_financial_statements(symbol)

                # 2. Map to Domain
                company = VnstockMapper.to_company(profile_dict)
                metrics = VnstockMapper.to_metrics(financials_df, symbol)

                # 3. Update Graph
                self.fact_service.add_company(company)
                self.fact_service.add_metrics(metrics)

                results["companies_added"] += 1
                results["metrics_added"] += len(metrics)
                
            except Exception as e:
                results["errors"].append(f"{symbol}: {str(e)}")

        # 4. Return Stats
        results["graph_stats"] = self.kg.export_stats()
        return results
