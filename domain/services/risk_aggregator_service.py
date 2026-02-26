from typing import List, Dict
from datetime import datetime
from ndvf_mvp.domain.models.risk_assessment import (
    IntegratedConfidenceScore, SafetyVerdict,
    ContextAssessment, SectorMetrics, EntityAssessment
)
from ndvf_mvp.domain.services.context_assessment_service import ContextAssessmentService
from ndvf_mvp.domain.services.sector_assessment_service import SectorAssessmentService
from ndvf_mvp.domain.services.entity_assessment_service import EntityAssessmentService

class RiskAggregatorService:
    """
    Orchestrator for the 3-Pillar Risk Model.
    Formula: S_total = (0.4*Context + 0.2*Sector + 0.4*Entity)
    IC = S_total * MacroPenalty * (1 - Veto)
    """
    
    def __init__(self):
        self.context_service = ContextAssessmentService()
        self.sector_service = SectorAssessmentService()
        self.entity_service = EntityAssessmentService()
        
    def assess_risk(
        self,
        symbol: str,
        macro_data: dict,
        market_data: dict,
        sector_data: List[Dict],
        entity_fundamental: dict,
        entity_flow: dict,
        entity_network: dict,
        entity_event: dict
    ) -> IntegratedConfidenceScore:
        
        # 1. Context Pillar
        context_res = self.context_service.assess_context(macro_data, market_data)
        
        # 2. Sector Pillar
        # Need sector name/ICB logic. For now use dummy or extract from input logic
        sector_res = self.sector_service.assess_sector("Banking", "8000", sector_data)
        
        # 3. Entity Pillar
        entity_res = self.entity_service.assess_entity(
            symbol, entity_fundamental, entity_flow, entity_network, entity_event
        )
        
        # 4. Aggregation
        s_total_raw = (
            (0.40 * context_res.s_context_score) +
            (0.20 * sector_res.s_sector_score) +
            (0.40 * entity_res.s_entity_score)
        )
        
        # 5. Penalties & Vetoes
        macro_penalty = context_res.effective_penalty
        
        all_vetoes = context_res.active_vetoes + entity_res.veto_reasons
        has_veto = len(all_vetoes) > 0
        
        # IC Calculation
        ic_final = s_total_raw * macro_penalty
        if has_veto:
            ic_final = 0.0
            
        # Verdict
        if has_veto:
            verdict = SafetyVerdict.DANGER
            action = "AVOID/SELL"
        elif ic_final >= 0.7:
            verdict = SafetyVerdict.SAFE
            action = "BUY/HOLD"
        elif ic_final >= 0.4:
            verdict = SafetyVerdict.CAUTION
            action = "REDUCE/OBSERVE"
        else:
            verdict = SafetyVerdict.DANGER
            action = "AVOID"

        return IntegratedConfidenceScore(
            symbol=symbol,
            s_context=context_res.s_context_score,
            s_sector=sector_res.s_sector_score,
            s_entity=entity_res.s_entity_score,
            s_total_raw=s_total_raw,
            macro_penalty_multiplier=macro_penalty,
            has_market_veto=len(context_res.active_vetoes) > 0,
            has_entity_veto=len(entity_res.veto_reasons) > 0,
            veto_trigger_reasons=all_vetoes,
            ic_final=ic_final,
            safety_verdict=verdict,
            recommended_action=action,
            primary_risk_factor="VETO_TRIGGERED" if has_veto else "MACRO_STRESS" if macro_penalty < 0.8 else "FUNDAMENTAL",
            secondary_concerns=entity_res.critical_flag_list,
            positive_signals=[],
            recommended_position_pct=0.0 if has_veto else 10.0,
            verdict_explanation=f"Verdict: {verdict.value}. IC: {ic_final:.2f}. Vetoes: {all_vetoes}",
            technical_details={},
            assessment_timestamp=datetime.now(),
            data_freshness_score=1.0
        )
