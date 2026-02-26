# Infrastructure Layer Documentation (`ndvf_mvp/infrastructure`)

## Overview
The `infrastructure` layer is responsible for all external communications, data persistence, and concrete implementations of the abstract interfaces defined in the `domain` layer. Following Domain-Driven Design (DDD) principles, this layer ensures that the core business logic remains decoupled from specific technology choices (e.g., `vnstock` version, graph database type).

## Directory Structure

### 1. `data_providers/vnstock_adapter`
This module acts as the **Anti-Corruption Layer (ACL)** between our domain and the external `vnstock` library.

| File | Purpose | Source (vnstock) | Key Functions |
| :--- | :--- | :--- | :--- |
| [`vnstock_quote_repository.py`](../infrastructure/repositories/vnstock_quote_repository.py) | **Market Data**<br>(OHLCV, Latest Price) | `Quote`<br>(Source: VCI) | `get_price_history`<br>`get_latest_price` |
| [`vnstock_finance_repository.py`](../infrastructure/repositories/vnstock_finance_repository.py) | **Financials**<br>(Ratios, Statements) | `Finance`<br>(Source: VCI/MAS) | `get_financial_ratios`<br>`get_financial_statements` |
| [`vnstock_mappers.py`](../infrastructure/repositories/vnstock_mappers.py) | **Data Mapping** | N/A | DataFrame -> Entity Conversion |

### 2. `repositories/`
Specialized repositories for the **3-Pillar Risk Model** and **Knowledge Graph**.

| Repository | Pillar | Data Sources | Feature |
| :--- | :--- | :--- | :--- |
| [`vnstock_context_repository.py`](../infrastructure/repositories/vnstock_context_repository.py) | **Context**<br>(Pillar 1) | `Macro` (MBK)<br>`Market` (VND) | **Macro Stress** (USD/VND)<br>**Market Regime** (P/E) |
| [`vnstock_sector_repository.py`](../infrastructure/repositories/vnstock_sector_repository.py) | **Sector**<br>(Pillar 2) | `Listing`<br>`Quote` | **Relative Strength**<br>**Market Breadth** |
| [`vnstock_entity_repository.py`](../infrastructure/repositories/vnstock_entity_repository.py) | **Entity**<br>(Pillar 3) | `Trading` (CafeF)<br>`Finance` (VCI) | **Shark Radar** (Flow/OSI)<br>**Insider Events** |
| [`vnstock_company_repository.py`](../infrastructure/repositories/vnstock_company_repository.py) | **Causal KG**| `Company` (VCI) | **Network Nodes**<br>(Subsidiaries) |

### 3. `graph_engines/`
Concrete implementations of the Knowledge Graph interfaces.

*   `networkx_kg.py`: Implements `IKnowledgeGraph`.
    *   **Technology**: NetworkX (In-memory graph).
    *   **Purpose**: Stores nodes (Entities, Claims, Factors) and edges (Relationships) for the Causal reasoning engine.

## Key Design Principles
*   **Pro-First Strategy**: All repositories are configured to prioritize `vnstock` Pro libraries (`vnstock_data`, `vnstock_ta`) for reliability, with internal error handling.
*   **Dependency Injection**: Domain services receive these repositories as interfaces (`IQuoteProvider`), allowing easy mocking for tests.
