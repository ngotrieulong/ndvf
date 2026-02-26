# Numerical Data Verification Framework (NDVF) - MVP

## Overview
**NDVF** is an automated framework designed to verify financial claims and assess market risks using a **Knowledge Graph (KG)** and a **3-Pillar Risk Model**. It combines structured financial data (from `vnstock`) with causal reasoning to provide an "Integrated Confidence Score" for investment decisions.

## 🏗 Architecture (Domain-Driven Design)

The project follows a strict **Clean Architecture**:

*   **`domain/`**: The Core. Contains Entities (`Metric`, `Claim`), Business Logic (`RiskAggregator`, `CausalKG`), and Interfaces.
*   **`infrastructure/`**: The Bridge. Implements interfaces to fetch real data (`VnstockRepositories`) and store graphs (`NetworkX`).
*   **`application/`**: The Orchestrator. Coordinates services to fulfill use cases (`FactKGOrchestrator`, `PipelineOrchestrator`).
*   **`interfaces/`**: The Entry Points (CLI, API, Notebooks).

## ✅ Implemented Checkpoints (Current Status)

### 1. 3-Pillar Risk Model (Phase 1-2)
A comprehensive risk assessment engine covering:
*   **Pillar 1: Context**: Macro Stress (USD/VND, Rates) & Market Regime (P/E, Trend).
*   **Pillar 2: Sector**: Market Breadth & Relative Strength vs Index.
*   **Pillar 3: Entity**:
    *   **Fundamental**: Financial Health (Z-Score, F-Score).
    *   **Flow (Shark Radar)**: Buy/Sell Imbalance (OSI) using `CafeF` order stats.
    *   **Event**: Insider Trading & Key Personnel changes.
    *   **Network**: Contagion risk from subsidiaries.
*   **Output**: An **Integrated Confidence (IC) Score** with "Safe", "Caution", or "Danger" verdict.

### 2. Knowledge Graph Engine (Phase 3)
*   **Fact KG**: Verifies hard numbers (e.g., "Revenue 5000 billion").
*   **Causal KG**: Verifies logic (e.g., "Rate Hike -> Profit Drop").
*   **Semantic Bridge**: Maps loose text terms to concrete KG nodes.

### 3. Verification Pipeline (Phase 4)
*   **Decomposer (Rule-Based)**: Breaks complex text into Atomic Claims (`Metric`, `Trend`, `Causal`).
*   **Claim Router**: Routes claims to the correct verification engine.

### 4. Data Integration (Phase 6 - Pro First)
*   **Vnstock Pro**: Fully integrated with `vnstock_data` and `vnstock_ta`.
*   **Repositories**:
    *   `VnstockContextRepository`: Macro/Market data.
    *   `VnstockEntityRepository`: Real-time Flow & Fundamentals.
    *   `VnstockSectorRepository`: Peer comparison.
    *   `VnstockQuoteRepository`: OHLCV data.
*   **Fallback**: Automatic fallback to safe defaults if Pro endpoints fail.

## 🚀 Future Work (Roadmap)

### Phase 7: Agentic Orchestrator (The "Brain")
*   Implement an autonomous agent that uses the Risk Model and KG tools to investigate a stock recursively.
*   *Why?* To simulate a human analyst's workflow (Observation -> Hypothesis -> Verification).

### Phase 8: LLM Integration
*   Replace the Rule-Based Decomposer with a Large Language Model (e.g., Gemini/GPT-4o) for deeper text understanding.
*   Use LLM to generate narrative explanations for the Risk Verdict.

### Phase 9: Interface & Deployment
*   **FastAPI**: Expose the pipeline as a REST Service.
*   **Streamlit UI**: Build a dashboard for interactive stock analysis.

---

## 📂 Key Directories
*   `ndvf_mvp/domain/services/`: Business Logic (Decomposer, Risk Services). [Browse](domain/services/)
*   `ndvf_mvp/infrastructure/repositories/`: Real Data Connectors. [Browse](infrastructure/repositories/)
*   `ndvf_mvp/scripts/`: Verification scripts (e.g., `verify_risk_realtime.py`). [Browse](scripts/)
*   `ndvf_mvp/application/orchestrators/`: Pipelines. [Code](application/orchestrators/ndvf_pipeline_orchestrator.py)
