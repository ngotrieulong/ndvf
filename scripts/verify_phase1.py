import sys
import os

# Ensure the project root is in python path
sys.path.append(os.getcwd())

try:
    from ndvf_mvp.domain.models.company import Company, Sector
    from ndvf_mvp.domain.models.metric import Metric, MetricValue, TimePoint
    from ndvf_mvp.domain.interfaces.i_knowledge_graph import IKnowledgeGraph
    
    print("✅ Imports successful!")
    
    # Test Instantiation
    sector = Sector(name="Banking", industry="Financials")
    company = Company(symbol="VCB", name="Vietcombank", sector=sector)
    print(f"✅ Created Company: {company.node_id}")
    
    tp = TimePoint(value="2023-Q1", year=2023, quarter=1)
    mv = MetricValue(value=100.0, unit="Billion VND")
    metric = Metric(name="Revenue", metric_value=mv, time_point=tp, company_symbol="VCB")
    print(f"✅ Created Metric: {metric.node_id}")
    
    print("🚀 Phase 1 Verification Passed!")
    
except ImportError as e:
    print(f"❌ ImportError: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
