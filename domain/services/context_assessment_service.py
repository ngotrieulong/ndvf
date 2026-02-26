import numpy as np
from typing import Tuple
from datetime import datetime
from ndvf_mvp.domain.models.risk_assessment import (
    MacroStressMetrics, MarketRegimeMetrics, ContextAssessment,
    TrendRegime, ValuationLevel, LiquidityRegime
)

class ContextAssessmentService:
    """
    Service tính toán S_context pillar.
    Combines slow macro indicators với fast market regime signals.
    """
    
    def __init__(self):
        # Thresholds for macro stress (tunable)
        self.macro_thresholds = {
            'usdvnd_change_warning': 2.0,      # % change warning
            'usdvnd_change_critical': 5.0,     # % change critical
            'foreign_flow_zscore_stress': -2.0, # Z-score threshold
            'sbv_rate_hike_threshold': 0.5,    # % rate increase
        }
        
        # Thresholds for market regime
        self.regime_thresholds = {
            'trend_cushion_strong': 0.05,      # VNI > MA200 + 5%
            'trend_cushion_weak': 0.0,         # VNI > MA200
            'trend_cushion_distribution': -0.05, # VNI < MA200 - 5%
            
            'pe_undervalued': 12.0,
            'pe_fair_lower': 12.0,
            'pe_fair_upper': 16.0,
            'pe_elevated': 18.0,               # VETO threshold
            
            'liquidity_percentile_thin': 20.0,
            'liquidity_percentile_abundant': 75.0,
        }
    
    def assess_context(
        self,
        macro_data: dict,
        market_data: dict
    ) -> ContextAssessment:
        """
        Main entry point: assess full context pillar.
        
        Args:
            macro_data: Raw macro indicators
            market_data: Raw market structure data
            
        Returns:
            ContextAssessment with scores and veto flags
        """
        # Compute macro stress
        macro_metrics = self._compute_macro_stress(macro_data)
        
        # Compute market regime
        regime_metrics = self._compute_market_regime(market_data)
        
        # Combine into S_context score
        s_context_score = (
            0.60 * regime_metrics.market_regime_score +
            0.40 * macro_metrics.macro_stress_score
        )
        
        # Determine effective penalty
        effective_penalty = macro_metrics.penalty_multiplier
        
        # Collect active vetoes
        active_vetoes = []
        if regime_metrics.is_bubble_veto:
            active_vetoes.append("Market P/E > 18 (Bubble)")
        if regime_metrics.is_trend_broken:
            active_vetoes.append("VN-Index below MA200 (Bearish)")
        if regime_metrics.is_liquidity_crisis:
            active_vetoes.append("Liquidity crisis (Volume < 20th percentile)")
        
        # Determine context status
        if regime_metrics.has_veto or macro_metrics.penalty_multiplier < 0.7:
            context_status = "CRISIS"
        elif macro_metrics.macro_stress_score < 0.6 or regime_metrics.market_regime_score < 0.6:
            context_status = "STRESSED"
        else:
            context_status = "HEALTHY"
        
        # Generate explanation
        explanation = self._generate_context_explanation(
            macro_metrics, regime_metrics, s_context_score, context_status
        )
        
        return ContextAssessment(
            macro_stress=macro_metrics,
            market_regime=regime_metrics,
            s_context_score=s_context_score,
            effective_penalty=effective_penalty,
            active_vetoes=active_vetoes,
            context_status=context_status,
            explanation=explanation
        )
    
    def _compute_macro_stress(self, macro_data: dict) -> MacroStressMetrics:
        """
        Compute macro stress score từ slow-moving indicators.
        
        Stress factors:
        - Currency depreciation (USDVND increase > 2%)
        - Rate hikes (SBV increasing rates)
        - Foreign capital outflow (negative z-score)
        """
        # Extract data
        usdvnd_rate = macro_data.get('usdvnd_rate', 25000)
        usdvnd_change_30d = macro_data.get('usdvnd_change_30d', 0.0)
        dxy_index = macro_data.get('dxy_index', 103.0)
        dxy_change_30d = macro_data.get('dxy_change_30d', 0.0)
        
        sbv_policy_rate = macro_data.get('sbv_policy_rate', 4.5)
        sbv_rate_change_90d = macro_data.get('sbv_rate_change_90d', 0.0)
        commercial_lending_rate = macro_data.get('commercial_lending_rate', 8.0)
        
        foreign_net_flow_30d = macro_data.get('foreign_net_flow_30d', 0.0)
        foreign_flow_zscore = macro_data.get('foreign_flow_zscore', 0.0)
        
        # Compute stress components
        stress_scores = []
        
        # Currency stress (0=worst, 1=best)
        if abs(usdvnd_change_30d) > self.macro_thresholds['usdvnd_change_critical']:
            currency_stress = 0.0
        elif abs(usdvnd_change_30d) > self.macro_thresholds['usdvnd_change_warning']:
            currency_stress = 0.5
        else:
            currency_stress = 1.0
        stress_scores.append(currency_stress)
        
        # Interest rate stress
        if sbv_rate_change_90d > self.macro_thresholds['sbv_rate_hike_threshold']:
            rate_stress = 0.3  # Hiking cycle = stress
        elif sbv_rate_change_90d < -self.macro_thresholds['sbv_rate_hike_threshold']:
            rate_stress = 1.0  # Cutting = easing
        else:
            rate_stress = 0.7  # Stable
        stress_scores.append(rate_stress)
        
        # Foreign flow stress
        if foreign_flow_zscore < self.macro_thresholds['foreign_flow_zscore_stress']:
            flow_stress = 0.2  # Heavy outflow
        elif foreign_flow_zscore < -1.0:
            flow_stress = 0.5  # Moderate outflow
        elif foreign_flow_zscore > 1.0:
            flow_stress = 1.0  # Inflow
        else:
            flow_stress = 0.7  # Neutral
        stress_scores.append(flow_stress)
        
        # Aggregate macro stress (average of components)
        macro_stress_score = float(np.mean(stress_scores))
        
        # Penalty multiplier: [0.5, 1.0]
        # Severe stress caps max score at 50% of potential
        penalty_multiplier = 0.5 + (0.5 * macro_stress_score)
        
        return MacroStressMetrics(
            usdvnd_rate=usdvnd_rate,
            usdvnd_change_30d=usdvnd_change_30d,
            dxy_index=dxy_index,
            dxy_change_30d=dxy_change_30d,
            sbv_policy_rate=sbv_policy_rate,
            sbv_rate_change_90d=sbv_rate_change_90d,
            commercial_lending_rate=commercial_lending_rate,
            foreign_net_flow_30d=foreign_net_flow_30d,
            foreign_flow_zscore=foreign_flow_zscore,
            macro_stress_score=macro_stress_score,
            penalty_multiplier=penalty_multiplier,
            last_updated=datetime.now(),
            data_freshness_days=macro_data.get('freshness_days', 7)
        )
    
    def _compute_market_regime(self, market_data: dict) -> MarketRegimeMetrics:
        """
        Compute market regime từ fast-moving indicators.
        
        Includes circuit breaker logic for veto triggers.
        """
        # Extract data
        vni_current = market_data.get('vni_current', 1250.0)
        vni_ma200 = market_data.get('vni_ma200', 1200.0)
        market_pe_ratio = market_data.get('market_pe_ratio', 14.5)
        market_pe_percentile = market_data.get('market_pe_percentile', 50.0)
        avg_daily_value_10d = market_data.get('avg_daily_value_10d', 15000.0)  # billion VND
        volume_percentile = market_data.get('volume_percentile', 50.0)
        days_in_regime = market_data.get('days_in_regime', 10)
        
        # Trend classification
        trend_deviation = (vni_current - vni_ma200) / vni_ma200
        
        if trend_deviation > self.regime_thresholds['trend_cushion_strong']:
            trend_regime = TrendRegime.STRONG_UPTREND
            trend_score = 1.0
        elif trend_deviation > self.regime_thresholds['trend_cushion_weak']:
            trend_regime = TrendRegime.WEAK_UPTREND
            trend_score = 0.7
        elif trend_deviation > self.regime_thresholds['trend_cushion_distribution']:
            trend_regime = TrendRegime.DISTRIBUTION
            trend_score = 0.4
        else:
            trend_regime = TrendRegime.DOWNTREND
            trend_score = 0.1
        
        # Trend broken flag (3+ days below MA200)
        is_trend_broken = (
            trend_deviation < 0 and days_in_regime >= 3
        )
        
        # Valuation classification
        if market_pe_ratio < self.regime_thresholds['pe_undervalued']:
            valuation_level = ValuationLevel.UNDERVALUED
            valuation_score = 1.0
        elif market_pe_ratio < self.regime_thresholds['pe_fair_upper']:
            valuation_level = ValuationLevel.FAIR
            valuation_score = 0.8
        elif market_pe_ratio < self.regime_thresholds['pe_elevated']:
            valuation_level = ValuationLevel.ELEVATED
            valuation_score = 0.5
        else:
            valuation_level = ValuationLevel.BUBBLE
            valuation_score = 0.0  # VETO trigger
        
        # Bubble veto (hard stop)
        is_bubble_veto = (market_pe_ratio > self.regime_thresholds['pe_elevated'])
        
        # Liquidity classification
        if volume_percentile > self.regime_thresholds['liquidity_percentile_abundant']:
            liquidity_regime = LiquidityRegime.ABUNDANT
            liquidity_score = 1.0
        elif volume_percentile > self.regime_thresholds['liquidity_percentile_thin']:
            liquidity_regime = LiquidityRegime.NORMAL
            liquidity_score = 0.7
        else:
            liquidity_regime = LiquidityRegime.THIN
            liquidity_score = 0.3
        
        # Liquidity crisis flag
        is_liquidity_crisis = (volume_percentile < self.regime_thresholds['liquidity_percentile_thin'])
        
        # Aggregate market regime score (weighted average)
        market_regime_score = (
            0.50 * trend_score +
            0.30 * valuation_score +
            0.20 * liquidity_score
        )
        
        # Check if any veto is active
        has_veto = is_bubble_veto or is_trend_broken or is_liquidity_crisis
        
        return MarketRegimeMetrics(
            vni_current=vni_current,
            vni_ma200=vni_ma200,
            trend_regime=trend_regime,
            days_in_regime=days_in_regime,
            market_pe_ratio=market_pe_ratio,
            market_pe_percentile=market_pe_percentile,
            valuation_level=valuation_level,
            avg_daily_value_10d=avg_daily_value_10d,
            volume_percentile=volume_percentile,
            liquidity_regime=liquidity_regime,
            is_bubble_veto=is_bubble_veto,
            is_trend_broken=is_trend_broken,
            is_liquidity_crisis=is_liquidity_crisis,
            market_regime_score=market_regime_score,
            has_veto=has_veto,
            assessment_date=datetime.now()
        )
    
    def _generate_context_explanation(
        self,
        macro: MacroStressMetrics,
        regime: MarketRegimeMetrics,
        score: float,
        status: str
    ) -> str:
        """Generate human-readable context explanation"""
        lines = [
            f"CONTEXT PILLAR: {status}",
            f"S_context Score: {score:.2f}/1.00",
            "",
            "Market Regime:",
            f"  Trend: {regime.trend_regime.value} (VNI: {regime.vni_current:.1f} vs MA200: {regime.vni_ma200:.1f})",
            f"  Valuation: {regime.valuation_level.value} (P/E: {regime.market_pe_ratio:.1f})",
            f"  Liquidity: {regime.liquidity_regime.value}",
            "",
            "Macro Stress:",
            f"  USD/VND: {macro.usdvnd_rate:.0f} ({macro.usdvnd_change_30d:+.1f}% / 30d)",
            f"  SBV Rate: {macro.sbv_policy_rate:.1f}% ({macro.sbv_rate_change_90d:+.1f}% / 90d)",
            f"  Foreign Flow: {macro.foreign_net_flow_30d/1000:.1f}B VND (Z-score: {macro.foreign_flow_zscore:.1f})",
        ]
        
        if regime.has_veto:
            lines.append("")
            lines.append("⚠️ CIRCUIT BREAKER ACTIVE:")
            if regime.is_bubble_veto:
                lines.append(f"  • Market P/E {regime.market_pe_ratio:.1f} > 18 (Bubble territory)")
            if regime.is_trend_broken:
                lines.append("  • VN-Index broken below MA200 (Bearish regime)")
            if regime.is_liquidity_crisis:
                lines.append("  • Liquidity crisis (Thin market conditions)")
        
        return "\n".join(lines)
