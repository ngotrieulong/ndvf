import numpy as np
from typing import List, Optional, Dict
from datetime import datetime
from ndvf_mvp.domain.models.risk_assessment import (
    EntityAssessment, FundamentalRiskMetrics, FlowRiskMetrics,
    NetworkRiskMetrics, EventRiskMetrics, NetworkNode, InsiderEvent,
    RiskSeverity
)

class EntityAssessmentService:
    """
    Pillar 3: S_ENTITY
    Modules: Fundamental, Flow (OSI), Network, Event.
    """
    
    OSI_THRESHOLD = 2.0
    
    def assess_entity(
        self,
        symbol: str,
        fundamental_data: dict,
        flow_data: dict,
        network_data: dict,
        event_data: dict
    ) -> EntityAssessment:
        
        # 1. Fundamental
        fund_metrics = self._assess_fundamental(symbol, fundamental_data)
        
        # 2. Flow (OSI)
        flow_metrics = self._assess_flow(symbol, flow_data)
        
        # 3. Network
        network_metrics = self._assess_network(symbol, network_data)
        
        # 4. Event
        event_metrics = self._assess_event(symbol, event_data)
        
        # Weights (0.3, 0.3, 0.2, 0.2)
        w_fund, w_flow, w_net, w_evt = 0.3, 0.3, 0.2, 0.2
        
        # S_entity score (1.0 = Safe)
        s_fund = 1.0 - fund_metrics.r_fundamental
        s_flow = 1.0 - flow_metrics.r_flow
        s_net = 1.0 - network_metrics.r_network
        s_evt = 1.0 - event_metrics.r_event
        
        s_entity_score = (s_fund * w_fund) + (s_flow * w_flow) + (s_net * w_net) + (s_evt * w_evt)
        
        # Flags
        critical_flags = []
        veto_reasons = []
        
        if flow_metrics.is_institutional_exit:
            critical_flags.append(f"Institutional Distribution (OSI {flow_metrics.order_size_imbalance:.2f} > 2.0)")
            # OSI > 2.0 acts as microstructure anomaly/warning, maybe Strong Penalty.
            # User doc implies "Institutional Distribution" -> often Veto logic or Dangerous.
            
        if event_metrics.is_insider_panic:
            veto_reasons.append("Insider Panic")
            
        if network_metrics.has_material_subsidiary_risk:
            veto_reasons.append("Subsidiary Default")

        return EntityAssessment(
            symbol=symbol,
            fundamental_risk=fund_metrics,
            flow_risk=flow_metrics,
            network_risk=network_metrics,
            event_risk=event_metrics,
            r_fundamental_weighted=fund_metrics.r_fundamental * w_fund,
            r_flow_weighted=flow_metrics.r_flow * w_flow,
            r_network_weighted=network_metrics.r_network * w_net,
            r_event_weighted=event_metrics.r_event * w_evt,
            total_risk=1.0 - s_entity_score,
            s_entity_score=s_entity_score,
            has_critical_flags=len(critical_flags) > 0,
            critical_flag_list=critical_flags,
            veto_reasons=veto_reasons,
            assessment_date=datetime.now()
        )

    def _assess_fundamental(self, symbol: str, data: dict) -> FundamentalRiskMetrics:
        z_score = data.get('z_score', 3.0)
        risk = 0.0
        if z_score < 1.8: risk += 0.5
        
        return FundamentalRiskMetrics(
            symbol=symbol,
            altman_z_score=z_score,
            piotroski_f_score=data.get('f_score', 7),
            r_fundamental=risk,
            is_bankruptcy_risk=z_score < 1.8,
            last_updated=datetime.now(),
            z_score_classification="SAFE" # Stub
        )

    def _assess_flow(self, symbol: str, data: dict) -> FlowRiskMetrics:
        # Data Input: { 'buy_vol': X, 'buy_count': N, 'sell_vol': Y, 'sell_count': M }
        buy_vol = data.get('buy_vol', 1.0)
        buy_count = data.get('buy_count', 1.0)
        sell_vol = data.get('sell_vol', 1.0)
        sell_count = data.get('sell_count', 1.0)
        
        avg_buy = buy_vol / buy_count if buy_count > 0 else 0
        avg_sell = sell_vol / sell_count if sell_count > 0 else 0
        
        # OSI = AvgSell / AvgBuy
        if avg_buy > 0:
            osi = avg_sell / avg_buy
        else:
            osi = 999.0 if avg_sell > 0 else 0.0
            
        risk = 0.0
        if osi > self.OSI_THRESHOLD:
            risk = 0.8 # High Risk
        elif osi > 1.2:
            risk = 0.4
            
        return FlowRiskMetrics(
            symbol=symbol,
            avg_buy_vol=avg_buy,
            avg_sell_vol=avg_sell,
            order_size_imbalance=osi,
            shark_regime="DISTRIBUTION" if osi > 1.2 else "ACCUMULATION",
            r_flow=risk,
            is_institutional_exit=osi > self.OSI_THRESHOLD,
            assessment_date=datetime.now()
        )

    def _assess_network(self, symbol: str, data: dict) -> NetworkRiskMetrics:
        # Stub
        return NetworkRiskMetrics(
            target_symbol=symbol,
            total_nodes=0, subsidiaries=[], affiliates=[], parent_entities=[],
            nodes_in_distress=0, weighted_contagion_score=0.0, max_single_exposure=0.0,
            has_material_subsidiary_risk=False, has_parent_contagion=False,
            r_network=0.0, contagion_paths=[], graph_built_date=datetime.now(),
            last_scan_date=datetime.now()
        )
        
    def _assess_event(self, symbol: str, data: dict) -> EventRiskMetrics:
        # Stub logic
        key_change = data.get('key_person_change', False)
        return EventRiskMetrics(
            symbol=symbol,
            recent_personnel_events=[], has_critical_departure=key_change,
            executive_turnover_6m=0, recent_insider_trades=[],
            insider_net_selling_30d=0.0, is_sustained_selling=False,
            foreign_net_position_change_30d=0.0, foreign_selling_intensity=0.0,
            suspicious_timing_events=[], r_event=1.0 if key_change else 0.0,
            is_insider_panic=key_change, is_pre_announcement_dump=False,
            monitoring_start_date=datetime.now(), last_event_date=None
        )
