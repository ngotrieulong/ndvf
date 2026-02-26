# 3-Pillar Risk Model & IC Score (`ndvf_mvp/domain/services/risk/*`)

**Core Code Implementation**:
*   **Models**: [risk_assessment.py](../domain/models/risk_assessment.py)
*   **Aggregator**: [RiskAggregatorService](../domain/services/risk_aggregator_service.py)
*   **Verification Script**: [verify_risk_realtime.py](../scripts/verify_risk_realtime.py)

## 1. Philosophy: "Capital Preservation First"
The Risk Model is designed to detect **"Green Shell, Red Heart"** (Xanh vỏ đỏ lòng) scenarios—where surface metrics look good, but internal pressure (Flow, Macro) is dangerous. It prioritizes avoiding bad trades over finding high returns.

## 2. The 3 Pillars

### Pillar 1: Context (Weight: 40%)
*   **"Is the water safe to swim?"**
*   **Components**:
    *   **Macro Stress**: USD/VND Exchange Rate, SBV Interest Rates. (Source: `ContextRepo` via MBK/Fallback).
    *   **Market Regime**: VN-Index Trend (MA200), Market P/E Valuation. (Source: `ContextRepo` via VND).
*   **Logic**: High Macro Stress acts as a **Penalty Multiplier** to the final score. Validates if the broad market supports buying.

### Pillar 2: Sector (Weight: 20%)
*   **"Is the tide rising for this boat?"**
*   **Components**:
    *   **Relative Strength (RS)**: Sector Performance vs. VN-Index.
    *   **Market Breadth**: % of constituents advancing. (Source: `SectorRepo` via real-time aggregation).
*   **Logic**: Detects **Sector Distortion** (one large cap pulling the index while peers drop). Applie dispersion penalties.

### Pillar 3: Entity (Weight: 40%)
*   **"Is the boat leaking?"**
*   **Components**:
    *   **Fundamental (A)**: Financial Health (Z-Score, F-Score).
    *   **Flow (B) - Shark Radar**: **Order Size Imbalance (OSI)**. Uses `CafeF` order stats to detect Institutional Distribution (Shark Exit).
    *   **Network (C)**: Contagion risk from subsidiary defaults.
    *   **Fundamental (A)**: Financial Health (Z-Score, F-Score).
    *   **Flow (B) - Shark Radar**: **Order Size Imbalance (OSI)**. Uses `CafeF` order stats to detect Institutional Distribution (Shark Exit).
    *   **Network (C)**: Contagion risk from subsidiary defaults.
    *   **Event (D)**: Insider Trading (Net Sell) and Key Personnel changes.

**Implementation Services**:
*   **Pillar 1**: [ContextAssessmentService](../domain/services/context_assessment_service.py)
*   **Pillar 2**: [SectorAssessmentService](../domain/services/sector_assessment_service.py)
*   **Pillar 3**: [EntityAssessmentService](../domain/services/entity_assessment_service.py)

## 3. Integrated Confidence (IC) Score Framework

### The Master Equation
$$ IC_{Final} = ( w_C \cdot S_{Context} + w_S \cdot S_{Sector} + w_E \cdot S_{Entity} ) \times MacroPenalty \times (1 - Veto) $$

Where:
*   $w_C=0.4, w_S=0.2, w_E=0.4$
*   **MacroPenalty**: Reduces score (e.g., x0.8) if USD/VND spikes, regardless of how good the stock is.
*   **Veto = 1**: If any "Hard Stop" condition is met, IC becomes 0 immediately.

### Veto Triggers (The "Hard Stops")
1.  **Market Veto**: VN-Index < MA200 (Downtrend) AND P/E > 20 (Bubble).
2.  **Flow Veto**: OSI > 2.0 (Massive Institutional Selling).
3.  **Event Veto**: Key Personnel Exit + Insider Net Sell.
4.  **Network Veto**: Subsidiary Default confirmed.

### Verdict Thresholds
| IC Score | Verdict | Action |
| :--- | :--- | :--- |
| **0.7 - 1.0** | **SAFE** | BUY / HOLD |
| **0.4 - 0.7** | **CAUTION** | WATCH / REDUCE |
| **0.0 - 0.4** | **DANGER** | AVOID / SELL |
