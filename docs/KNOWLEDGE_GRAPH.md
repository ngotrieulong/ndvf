# Knowledge Graph Engine (`ndvf_mvp/domain/services/*_kg_service.py`)

**Core Code Implementation**:
*   **Fact Service**: [FactKGService](../domain/services/fact_kg_service.py)
*   **Causal Service**: [CausalKGService](../domain/services/causal_kg_service.py)
*   **Semantic Bridge**: [SemanticBridgeService](../domain/services/semantic_bridge_service.py)
*   **Verification Script**: [verify_kg_data.py](../scripts/verify_kg_data.py)

## 1. Overview
The Knowledge Graph (KG) is the "Reasoning Engine" of the NDVF. It allows the system to verify claims not just by looking up a number, but by understanding the *logic* behind market movements. It consists of two distinct components:

1.  **Fact KG**: Verifies *What Happened* (Hard Data).
2.  **Causal KG**: Verifies *Why it Happened* (Logic/Relationships).

## 2. Fact Knowledge Graph (Fact KG)
*   **Purpose**: Validates quantitative claims (metrics, trends, valuations).
*   **Source**: `VnstockFinanceRepository`, `VnstockQuoteRepository`.
*   **Structure**:
    *   **Nodes**: Entities (Stock Symbols), Metrics (`P/E`, `Revenue`, `NetProfit`).
    *   **Edges**: `HAS_METRIC` (with properties: value, timestamp, unit).

### Verification Support
*   **Exact Match**: Verifies "Revenue is 5000 billion".
*   **Trend verification**: Verifies "Price increased" by checking historical OHLCV slopes.
*   **Percentile/Ranking**: Verifies "Valuation is cheap" by comparing P/E against historical distribution (Z-Score).

## 3. Causal Knowledge Graph (Causal KG)
*   **Purpose**: Validates qualitative logic and "If-Then" claims.
*   **Source**:
    *   **Seed Data**: `config/causal_seeds_banking.yaml` (Domain Expert Knowledge).
    *   **Real Network**: `VnstockCompanyRepository` (Subsidiaries, Ownership).
*   **Structure**:
    *   **Nodes**: `Factor` (e.g., `InterestRate`, `NetProfit`), `Entity` (e.g., `VCB`).
    *   **Edges**: `CAUSES` (Weighted, Directional).
        *   *Example*: `InterestRate` --(negative)--> `NetProfit` (for Banks).

### Semantic Bridge
To make the Causal KG usable, we implemented a **Semantic Bridge** service:
*   **Role**: Maps loose text input (e.g., "Lãi suất", "Room tín dụng") to standard KG Node IDs ( `sbv_policy_rate`, `credit_growth_quota`).
*   **Mechanism**: Uses fuzzy matching (Levenshtein distance) and dictionary lookups to resolve ambiguity.

## 4. Graph Implementation
*   **Engine**: `networkx` (In-memory graph).
    *   **Code**: [networkx_kg.py](../infrastructure/graph_engines/networkx_kg.py)
*   **Storage Interface**: `IKnowledgeGraph`.
*   **Traversal**: Supports BFS/DFS to find paths between Cause and Effect nodes to validate if a claimed relationship exists in the expert model.
