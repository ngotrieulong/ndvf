import re
from typing import List, Tuple, Optional
from ndvf_mvp.domain.models.claim import (
    AtomicClaim, ClaimType, TrendDirection, TrendIntensity,
    ValuationJudgment, VerificationMethod, DecomposedClaims
)

class RuleBasedDecomposerService:
    """
    MVP Decomposer using regex patterns and Vietnamese linguistic rules.
    """
    
    def __init__(self):
        self._compile_patterns()
        # Metric mapping (Vietnamese -> English ID for KG)
        # MUST MATCH KEYS IN Causal Seeds or Fact KG
        self.metric_name_map = {
            'lãi': 'net_profit',
            'lãi ròng': 'net_profit',
            'lãi thuần': 'net_profit',
            'doanh thu': 'revenue',
            'nim': 'NIM',
            'p/e': 'P/E',
            'p/b': 'P/B',
            'lãi suất': 'sbv_policy_rate', 
            'lãi suất huy động': 'deposit_rate',
            'chi phí vốn': 'cost_of_funds',
            'định giá': 'bank_stock_valuation',
            'undervalue': 'bank_stock_valuation',
            'overvalue': 'bank_stock_valuation',
            'lợi nhuận': 'bank_profitability'
        }
    
    def _compile_patterns(self):
        self.ticker_pattern = re.compile(r'\b([A-Z]{3})\b')
        
        self.metric_patterns = {
            'profit': re.compile(r'lãi\s+(?:ròng|thuần)?\s*(\d+[,.]?\d*)\s*(tỷ|nghìn tỷ|triệu)?', re.IGNORECASE),
            'revenue': re.compile(r'doanh thu\s*(\d+[,.]?\d*)\s*(tỷ|nghìn tỷ)?', re.IGNORECASE),
            'nim': re.compile(r'NIM\s*(\d+[,.]?\d*)\s*%?', re.IGNORECASE),
            'pe': re.compile(r'P/E\s*(\d+[,.]?\d*)', re.IGNORECASE),
            'pb': re.compile(r'P/B\s*(\d+[,.]?\d*)', re.IGNORECASE),
        }
        
        self.trend_direction_patterns = {
            TrendDirection.UP: re.compile(r'(tăng|tăng trưởng|tăng cao|tăng mạnh|tăng vọt|bứt phá)', re.IGNORECASE),
            TrendDirection.DOWN: re.compile(r'(giảm|giảm mạnh|sụt giảm|giảm sâu|lao dốc|suy giảm)', re.IGNORECASE),
            TrendDirection.FLAT: re.compile(r'(đi ngang|ổn định|không đổi|duy trì)', re.IGNORECASE),
        }
        
        self.trend_intensity_keywords = {
            TrendIntensity.STRONG: ['mạnh', 'vọt', 'sâu', 'đột biến', 'bứt phá'],
            TrendIntensity.MODERATE: ['vừa phải', 'nhẹ', 'ổn định'],
        }
        
        self.valuation_patterns = {
            ValuationJudgment.UNDERVALUED: re.compile(r'(undervalued|hấp dẫn|rẻ|giá tốt|định giá thấp)', re.IGNORECASE),
            ValuationJudgment.OVERVALUED: re.compile(r'(overvalued|đắt|cao|định giá cao|bong bóng)', re.IGNORECASE),
            ValuationJudgment.FAIRLY_VALUED: re.compile(r'(hợp lý|công bằng|fairly valued)', re.IGNORECASE),
        }
        
        # IMPROVED REGEX: Handle spaces better around connectors
        self.causal_connectors = re.compile(
            r'(?:\s+)(vì|do|bởi vì|nhờ|dẫn đến|dẫn tới|khiến|làm|làm cho|nên|->|=>)(?:\s+)',
            re.IGNORECASE
        )
    
    def decompose(self, text: str) -> DecomposedClaims:
        text = text.strip()
        entity = self._extract_entity(text)
        if not entity:
            entity = "MARKET" # Default if no entity found
        
        segments = self._split_by_causality(text)
        # Debugging print
        # print(f"DEBUG: Segments: {segments}") 
        
        atomic_claims = []
        claim_id = 1
        
        # 1. Process atomic claims within segments
        for segment in segments:
            claims = self._extract_claims_from_segment(segment, entity, claim_id)
            atomic_claims.extend(claims)
            claim_id += len(claims)
        
        # 2. Process cross-segment Causal Claims
        if len(segments) >= 2:
            causal_claim = self._detect_causal_structure(segments)
            if causal_claim:
                atomic_claims.append(causal_claim)
        
        # 3. Special Case: Implicit Causal in Single Segment?
        # "Lãi suất tăng làm lợi nhuận giảm" might act as one segment if 'làm' wasn't split correctly or logic needs refinement.
        # My Split regex handled 'làm', so it SHOULD be 2 segments: "Lãi suất tăng", "lợi nhuận giảm".
        
        atomic_claims = self._assign_priorities(atomic_claims)
        
        return DecomposedClaims(
            source_text=text,
            entity=entity,
            atomic_claims=atomic_claims,
            confidence=0.85
        )
    
    def _extract_entity(self, text: str) -> Optional[str]:
        match = self.ticker_pattern.search(text)
        return match.group(1) if match else None
    
    def _split_by_causality(self, text: str) -> List[str]:
        # Split but keep delimiters? No, we just need parts.
        segments = self.causal_connectors.split(text)
        # Filter out the delimiters themselves (captured groups in split are returned)
        # Connector words list for filtering
        connectors = ["vì", "do", "bởi vì", "nhờ", "dẫn đến", "dẫn tới", "khiến", "làm", "làm cho", "nên", "->", "=>"]
        clean_segments = []
        for s in segments:
            s_clean = s.strip()
            if s_clean and s_clean.lower() not in connectors:
                clean_segments.append(s_clean)
        return clean_segments

    def _extract_claims_from_segment(self, segment: str, entity: str, start_id: int) -> List[AtomicClaim]:
        claims = []
        
        metric_claim = self._try_extract_metric(segment, entity, start_id)
        if metric_claim: claims.append(metric_claim)
        
        trend_claim = self._try_extract_trend(segment, entity, start_id + len(claims))
        if trend_claim: claims.append(trend_claim)
        
        valuation_claim = self._try_extract_valuation(segment, entity, start_id + len(claims))
        if valuation_claim: claims.append(valuation_claim)
        
        return claims

    def _try_extract_metric(self, segment: str, entity: str, claim_id: int) -> Optional[AtomicClaim]:
        for metric_type, pattern in self.metric_patterns.items():
            match = pattern.search(segment)
            if match:
                val = float(match.group(1).replace(',', '.'))
                unit = match.group(2) if len(match.groups()) > 1 else ""
                if unit and ('nghìn tỷ' in unit.lower() or 'trillion' in unit.lower()):
                    val *= 1000
                
                return AtomicClaim(
                    id=f"{entity}_{claim_id}_metric",
                    type=ClaimType.METRIC,
                    entity=entity,
                    text=segment,
                    extracted_from=segment,
                    metric_name=self.metric_name_map.get(metric_type, metric_type),
                    metric_value=val,
                    metric_unit="billion_VND" if unit and 'tỷ' in unit else "ratio",
                    verification_method=VerificationMethod.FACT_KG_EXACT_MATCH
                )
        return None

    def _try_extract_trend(self, segment: str, entity: str, claim_id: int) -> Optional[AtomicClaim]:
        direction = None
        for d, p in self.trend_direction_patterns.items():
            if p.search(segment):
                direction = d
                break
        if not direction: return None
        
        metric_name = None
        for vk, ek in self.metric_name_map.items():
            if vk in segment.lower():
                metric_name = ek
                break
        if not metric_name: metric_name = "unknown_metric"
        
        return AtomicClaim(
            id=f"{entity}_{claim_id}_trend",
            type=ClaimType.TREND,
            entity=entity,
            text=segment,
            extracted_from=segment,
            trend_direction=direction,
            metric_name=metric_name,
            trend_timeframe="recent",
            verification_method=VerificationMethod.FACT_KG_TIMESERIES
        )

    def _try_extract_valuation(self, segment: str, entity: str, claim_id: int) -> Optional[AtomicClaim]:
        judgment = None
        for d, p in self.valuation_patterns.items():
            if p.search(segment):
                judgment = d
                break
        if not judgment: return None
        
        val_metric = "P/B"
        if "P/E" in segment.upper(): val_metric = "P/E"
        
        return AtomicClaim(
            id=f"{entity}_{claim_id}_val",
            type=ClaimType.VALUATION,
            entity=entity,
            text=segment,
            extracted_from=segment,
            valuation_judgment=judgment,
            valuation_metric=val_metric,
            verification_method=VerificationMethod.FACT_KG_PERCENTILE
        )

    def _detect_causal_structure(self, segments: List[str]) -> Optional[AtomicClaim]:
         # Default Assumption: [Cause] leads to [Effect] OR [Effect] because [Cause]
         # Need basic heuristic based on connector?
         # For "Lãi suất tăng làm lợi nhuận giảm", "làm" implies forward: Cause -> Effect.
         # For "Undervalued vì Rate giảm", "vì" implies backward: Effect <- Cause.
         
         # Assuming forward for MVP unless "vì" was key split
         
         # For now, simplistic: First is Cause, Second is Effect (often "A causes B")
         # UNLESS "undervalued" is in first (Effect), which implies "because" relationship logic often used.
         # But in split list, we lost the connector.
         
         # Robust way: Just try to map both factors.
         
         cause_seg = segments[0]
         effect_seg = segments[1]
         
         c_f = self._identify_causal_factor(cause_seg)
         e_f = self._identify_causal_factor(effect_seg)

         if not c_f or not e_f: return None
         
         # Determine Direction of CAUSE and EFFECT metric
         # E.g. Cause(Dir=UP) -> Effect(Dir=DOWN) => Relationship NEGATIVE
         
         direction_str = self._infer_causal_direction(cause_seg, effect_seg)
         
         return AtomicClaim(
             id="causal_claim",
             type=ClaimType.CAUSAL,
             entity="MARKET",
             text=f"{cause_seg} -> {effect_seg}",
             extracted_from=" | ".join(segments),
             causal_cause_id=c_f,
             causal_effect_id=e_f,
             causal_direction=direction_str,
             verification_method=VerificationMethod.CAUSAL_KG_TRAVERSAL,
             priority=2
         )

    def _identify_causal_factor(self, segment: str) -> Optional[str]:
        seg_lower = segment.lower()
        # Sort keys by length descending to match longest phrase first to avoid "lãi" matching "lãi suất"
        sorted_keys = sorted(self.metric_name_map.keys(), key=len, reverse=True)
        
        for vn_key in sorted_keys:
             if vn_key in seg_lower:
                 return self.metric_name_map[vn_key]
        return None

    def _infer_causal_direction(self, cause_s: str, effect_s: str) -> str:
        c_up = self.trend_direction_patterns[TrendDirection.UP].search(cause_s)
        c_down = self.trend_direction_patterns[TrendDirection.DOWN].search(cause_s)
        e_up = self.trend_direction_patterns[TrendDirection.UP].search(effect_s)
        e_down = self.trend_direction_patterns[TrendDirection.DOWN].search(effect_s)
        
        c_dir = 1 if c_up else (-1 if c_down else 0)
        e_dir = 1 if e_up else (-1 if e_down else 0)
        
        # If Cause UP leads to Effect UP -> Positive correlation
        # If Cause UP leads to Effect DOWN -> Negative correlation
        
        # If Cause DOWN leads to Effect UP -> Negative correlation (Lower rate -> Higher val)
        # If Cause DOWN leads to Effect DOWN -> Positive correlation
        
        if c_dir == 0 or e_dir == 0: return "POSITIVE" # Default
        
        if c_dir * e_dir > 0: return "POSITIVE"
        return "NEGATIVE"

    def _assign_priorities(self, claims: List[AtomicClaim]) -> List[AtomicClaim]:
        p_map = {ClaimType.METRIC: 3, ClaimType.TREND: 3, ClaimType.CAUSAL: 2, ClaimType.VALUATION: 1}
        for c in claims:
            c.priority = p_map.get(c.type, 1)
        claims.sort(key=lambda x: x.priority, reverse=True)
        return claims
