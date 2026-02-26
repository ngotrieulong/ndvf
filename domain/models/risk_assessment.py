from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime

# ============================================================================
# ENUMS - Risk Classifications
# ============================================================================

class TrendRegime(str, Enum):
    """Market trend classification"""
    STRONG_UPTREND = "STRONG_UPTREND"      # VNI > MA200 + 5%
    WEAK_UPTREND = "WEAK_UPTREND"          # VNI > MA200
    DISTRIBUTION = "DISTRIBUTION"           # VNI < MA200 but > -5%
    DOWNTREND = "DOWNTREND"                # VNI < MA200 - 5%

class ValuationLevel(str, Enum):
    """Market valuation regime"""
    UNDERVALUED = "UNDERVALUED"    # P/E < 12
    FAIR = "FAIR"                  # P/E 12-16
    ELEVATED = "ELEVATED"          # P/E 16-18
    BUBBLE = "BUBBLE"              # P/E > 18 (VETO trigger)

class LiquidityRegime(str, Enum):
    """Market liquidity conditions"""
    ABUNDANT = "ABUNDANT"          # Volume > 75th percentile
    NORMAL = "NORMAL"              # Volume 25-75th percentile
    THIN = "THIN"                  # Volume < 25th percentile (warning)

class RiskSeverity(str, Enum):
    """Risk flag severity levels"""
    INFO = "INFO"                  # Informational, no action
    WARNING = "WARNING"            # Caution, reduce position
    CRITICAL = "CRITICAL"          # Hard veto, abstain
    FATAL = "FATAL"               # Immediate exit, do not enter

class SafetyVerdict(str, Enum):
    """Final investment verdict"""
    SAFE = "SAFE"                  # Green light - Buy/Hold
    CAUTION = "CAUTION"            # Yellow - Observe/Reduce
    DANGER = "DANGER"              # Red - Sell/Avoid

# ============================================================================
# PILLAR 1: S_CONTEXT MODELS
# ============================================================================

@dataclass
class MacroStressMetrics:
    """
    Slow-moving macro indicators (update: weekly/monthly).
    Operates as penalty multiplier on final score.
    """
    # Exchange rate risk
    usdvnd_rate: float                      # Current USD/VND rate
    usdvnd_change_30d: float                # % change over 30 days
    dxy_index: float                        # US Dollar Index
    dxy_change_30d: float                   # DXY momentum
    
    # Interest rate environment
    sbv_policy_rate: float                  # SBV benchmark rate (%)
    sbv_rate_change_90d: float              # Rate change over quarter
    commercial_lending_rate: float          # Avg commercial rate
    
    # Foreign capital flows
    foreign_net_flow_30d: float             # Cumulative net foreign (billion VND)
    foreign_flow_zscore: float              # Z-score vs historical
    
    # Computed stress score
    macro_stress_score: float               # [0, 1] - 0=stress, 1=healthy
    penalty_multiplier: float               # [0.5, 1.0] - caps max score
    
    # Metadata
    last_updated: datetime
    data_freshness_days: int                # How old is data

@dataclass
class MarketRegimeMetrics:
    """
    Fast-moving market structure (update: daily).
    Operates as circuit breaker with veto power.
    """
    # Trend analysis
    vni_current: float                      # VN-Index current level
    vni_ma200: float                        # 200-day moving average
    trend_regime: TrendRegime               # Classification
    days_in_regime: int                     # Regime stability
    
    # Valuation analysis
    market_pe_ratio: float                  # Market-wide P/E
    market_pe_percentile: float             # Historical percentile (5Y)
    valuation_level: ValuationLevel         # Classification
    
    # Liquidity analysis
    avg_daily_value_10d: float              # 10-day avg value (billion VND)
    volume_percentile: float                # vs 60-day distribution
    liquidity_regime: LiquidityRegime       # Classification
    
    # Circuit breaker flags
    is_bubble_veto: bool                    # P/E > 18 → HARD VETO
    is_trend_broken: bool                   # VNI < MA200 for 3+ days
    is_liquidity_crisis: bool               # Volume < 20th percentile
    
    # Computed regime score
    market_regime_score: float              # [0, 1]
    has_veto: bool                          # Any veto condition active
    
    # Metadata
    assessment_date: datetime

@dataclass
class ContextAssessment:
    """Combined S_context pillar output"""
    macro_stress: MacroStressMetrics
    market_regime: MarketRegimeMetrics
    
    # Combined score (weighted 60% regime, 40% macro)
    s_context_score: float                  # [0, 1]
    
    # Penalty and veto effects
    effective_penalty: float                # Macro penalty multiplier
    active_vetoes: List[str]                # List of veto reasons
    
    # Context verdict
    context_status: str                     # "HEALTHY", "STRESSED", "CRISIS"
    explanation: str

# ============================================================================
# PILLAR 2: S_SECTOR MODELS
# ============================================================================

@dataclass
class SectorMetrics:
    """Sector health assessment for ICB industry group"""
    sector_name: str                        # e.g., "Banking"
    icb_code: str
    
    # Relative strength analysis
    sector_return_1m: float                 # Sector avg return (1 month)
    market_return_1m: float                 # VN-Index return (1 month)
    
    relative_strength_1m: float             # (R_sec - Rf) / (R_mkt - Rf) ~ R_sec/R_mkt
    rs_percentile: float
    
    # Dispersion analysis (Breadth)
    market_breadth_ratio: float             # N_advancing / N_total
    returns_std_dev: float
    
    # Computed scores
    relative_strength_score: float          # [0, 1]
    dispersion_penalty: float               # [0, 0.5] if Breadth < 0.3 but Index UP
    s_sector_score: float                   # Final sector score [0, 1]
    
    # Metadata
    assessment_date: datetime
    sector_verdict: str                     # "LEADING", "INLINE", "LAGGING"


# ============================================================================
# PILLAR 3: S_ENTITY MODELS (4 Sub-Modules)
# ============================================================================

@dataclass
class FundamentalRiskMetrics:
    """Module A: Financial Health"""
    symbol: str
    altman_z_score: float
    piotroski_f_score: int
    r_fundamental: float
    is_bankruptcy_risk: bool
    last_updated: datetime
    z_score_classification: str = "UNKNOWN"

@dataclass
class FlowRiskMetrics:
    """
    Module B: Microstructure Analysis (Flow Risk).
    Now uses Order Size Imbalance (OSI).
    """
    symbol: str
    
    # Order Size Imbalance (OSI) / Shark Ratio
    avg_buy_vol: float                      # V_buy / N_buy
    avg_sell_vol: float                     # V_sell / N_sell
    order_size_imbalance: float             # Avg Sell / Avg Buy
    
    shark_regime: str                       # "ACCUMULATION", "DISTRIBUTION"
    
    # Computed risk score
    r_flow: float                           # [0, 1] - risk deduction
    
    # Critical flags
    is_institutional_exit: bool             # OSI > 2.0
    
    # Metadata
    assessment_date: datetime

@dataclass
class NetworkNode:
    """Single node in company relationship graph"""
    symbol: str
    company_name: str
    relationship_type: str                  # "SUBSIDIARY", "AFFILIATE", "PARENT"
    ownership_percentage: Optional[float]   # If known
    graph_distance: int                     # Hops from target entity
    
    # Node health signals
    has_distress_signals: bool
    distress_score: float                   # [0, 1]
    distress_reasons: List[str]

@dataclass
class NetworkRiskMetrics:
    """
    Module C: Contagion risk from relationship graph.
    Update frequency: Event-driven
    """
    target_symbol: str
    
    # Graph structure
    total_nodes: int                        # Size of knowledge graph
    subsidiaries: List[NetworkNode]         # Child companies
    affiliates: List[NetworkNode]           # Related companies
    parent_entities: List[NetworkNode]      # Parent companies
    
    # Contagion propagation
    nodes_in_distress: int                  # Count of troubled nodes
    weighted_contagion_score: float         # Σ(ownership × distress)
    max_single_exposure: float              # Largest single risk
    
    # Critical exposure flags
    has_material_subsidiary_risk: bool      # Major subsidiary failing
    has_parent_contagion: bool              # Parent in trouble
    
    # Computed risk score
    r_network: float                        # [0, 1] - risk deduction
    
    # Propagation details
    contagion_paths: List[Dict[str, Any]]   # Detailed risk transmission
    
    # Metadata
    graph_built_date: datetime
    last_scan_date: datetime

@dataclass
class InsiderEvent:
    """Single insider radar event"""
    event_type: str                         # "PERSONNEL", "OWNERSHIP", "TRANSACTION"
    severity: RiskSeverity                  # Severity classification
    event_date: datetime
    description: str
    
    # Personnel events
    position_changed: Optional[str]         # "CEO", "CFO", "Chief_Accountant"
    is_sudden_departure: bool
    
    # Ownership events
    shareholder_type: Optional[str]         # "MAJOR", "FOREIGN", "INSIDER"
    net_change_shares: Optional[float]
    net_change_value: Optional[float]
    
    # Timing analysis
    days_before_earnings: Optional[int]     # If near earnings release

@dataclass
class EventRiskMetrics:
    """
    Module D: Insider Radar - Information asymmetry detection.
    Update frequency: Real-time / Daily
    Highest priority module due to leading indicator nature.
    """
    symbol: str
    
    # Personnel changes (from officers endpoint)
    recent_personnel_events: List[InsiderEvent]
    has_critical_departure: bool            # CFO/Accountant/Chairman left
    executive_turnover_6m: int              # Count in last 6 months
    
    # Insider trading (from insider_deal endpoint)
    recent_insider_trades: List[InsiderEvent]
    insider_net_selling_30d: float          # Net insider sales (billion VND)
    is_sustained_selling: bool              # Selling for 3+ consecutive periods
    
    # Foreign institutional activity
    foreign_net_position_change_30d: float  # Change in foreign ownership %
    foreign_selling_intensity: float        # Z-score of recent selling
    
    # Timing red flags
    suspicious_timing_events: List[str]     # Events near earnings/filings
    
    # Computed risk score (HIGHEST WEIGHT in S_entity)
    r_event: float                          # [0, 1] - risk deduction
    
    # Critical flags (VETO power)
    is_insider_panic: bool                  # Multiple critical signals
    is_pre_announcement_dump: bool          # Selling surge before news
    
    # Metadata
    monitoring_start_date: datetime
    last_event_date: Optional[datetime]

@dataclass
class EntityAssessment:
    """
    Combined S_entity pillar output.
    Formula: S_entity = 1.0 - (R_fundamental + R_flow + R_network + R_event)
    """
    symbol: str
    
    # Four risk modules
    fundamental_risk: FundamentalRiskMetrics
    flow_risk: FlowRiskMetrics
    network_risk: NetworkRiskMetrics
    event_risk: EventRiskMetrics
    
    # Individual risk contributions
    r_fundamental_weighted: float           # Weighted risk
    r_flow_weighted: float
    r_network_weighted: float
    r_event_weighted: float                 # Highest weight
    
    # Combined entity score
    total_risk: float                       # Sum of all risks [0, 1]
    s_entity_score: float                   # 1 - total_risk
    
    # Critical flags aggregation
    has_critical_flags: bool
    critical_flag_list: List[str]
    veto_reasons: List[str]                 # Event/Network vetoes
    
    # Metadata
    assessment_date: datetime

# ============================================================================
# FINAL IC SCORE AND VERDICT
# ============================================================================

@dataclass
class IntegratedConfidenceScore:
    """
    NEW IC Score based on 3-Pillar Risk Model.
    
    Formula:
    S_total = (0.40 × S_context) + (0.20 × S_sector) + (0.40 × S_entity)
    IC_final = S_total × MacroPenalty × (1 - VetoFlags)
    
    Where VetoFlags ∈ {0, 1} and any veto drops IC to 0.
    """
    symbol: str
    
    # Three pillar scores
    s_context: float                        # [0, 1] - 40% weight
    s_sector: float                         # [0, 1] - 20% weight
    s_entity: float                         # [0, 1] - 40% weight
    
    # Pre-penalty total
    s_total_raw: float                      # Weighted sum before penalties
    
    # Penalty and veto applications
    macro_penalty_multiplier: float         # From MacroStress
    has_market_veto: bool                   # Circuit breaker active
    has_entity_veto: bool                   # Critical entity flags
    veto_trigger_reasons: List[str]         # All active vetoes
    
    # Final IC score
    ic_final: float                         # [0, 1] - after all adjustments
    
    # Verdict classification
    safety_verdict: SafetyVerdict           # SAFE / CAUTION / DANGER
    recommended_action: str                 # "BUY", "HOLD", "REDUCE", "SELL", "AVOID"
    
    # Risk breakdown for explanation
    primary_risk_factor: str                # Main concern
    secondary_concerns: List[str]
    positive_signals: List[str]
    
    # Position sizing recommendation
    recommended_position_pct: float         # % of portfolio [0, 15]
    
    # Detailed explanation
    verdict_explanation: str                # Human-readable summary
    technical_details: Dict[str, Any]       # Full breakdown
    
    # Metadata
    assessment_timestamp: datetime
    data_freshness_score: float             # [0, 1] - how recent is data
