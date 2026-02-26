import numpy as np
from typing import List, Dict
from datetime import datetime
from ndvf_mvp.domain.models.risk_assessment import SectorMetrics

class SectorAssessmentService:
    """
    Pillar 2: Sector Health Assessment.
    Metrics: Relative Strength (RS), Internal Dispersion (Breadth).
    """
    
    def assess_sector(
        self,
        sector_name: str,
        icb_code: str,
        peer_data: List[Dict]
    ) -> SectorMetrics:
        """
        Args:
            peer_data: List of dicts with ['symbol', 'return_1m', 'current_price', 'prev_price']
        """
        # 1. Calc Returns
        returns_1m = [p['return_1m'] for p in peer_data]
        sector_ret = float(np.mean(returns_1m))
        
        # 2. Market Breadth (B)
        # B = N_advancing / N_total
        n_total = len(peer_data)
        n_advancing = sum(1 for r in returns_1m if r > 0)
        breadth_ratio = n_advancing / n_total if n_total > 0 else 0
        
        # 3. Relative Strength (RS)
        # RS ~ Sector Ret / Market Ret (Approx or Diff)
        # Using Diff for MVP simplification as formulated: (R_sec - Rf) / (R_mkt - Rf) is ideal,
        # but Diff aligns with previous logic and is robust for neg returns.
        mkt_ret = peer_data[0].get('market_return_1m', 0.0)
        rs_value = sector_ret - mkt_ret
        
        # 4. Dispersion Logic (Green Shell Red Heart)
        # If Sector is UP, but Breadth is LOW (< 0.3) -> Distorted
        dispersion_penalty = 0.0
        if sector_ret > 0 and breadth_ratio < 0.3:
            dispersion_penalty = 0.5 # Severe penalty
            
        # 5. RS Scoring
        # RS > 0.05 -> Lead (1.0)
        # RS > 0 -> Inline-Plus (0.8)
        # RS < 0 -> Lag (0.4)
        if rs_value > 0.05:
            rs_score = 1.0
        elif rs_value >= 0:
            rs_score = 0.8
        elif rs_value > -0.05:
            rs_score = 0.6
        else:
            rs_score = 0.3
            
        # Final Score
        s_sector = rs_score * (1 - dispersion_penalty)
        
        verdict = "INLINE"
        if rs_value > 0.05: verdict = "LEADING"
        elif rs_value < -0.05: verdict = "LAGGING"
        
        return SectorMetrics(
            sector_name=sector_name,
            icb_code=icb_code,
            sector_return_1m=sector_ret,
            market_return_1m=mkt_ret,
            relative_strength_1m=rs_value,
            rs_percentile=50.0, # Stub
            market_breadth_ratio=breadth_ratio,
            returns_std_dev=float(np.std(returns_1m)),
            relative_strength_score=rs_score,
            dispersion_penalty=dispersion_penalty,
            s_sector_score=s_sector,
            assessment_date=datetime.now(),
            sector_verdict=verdict
        )
