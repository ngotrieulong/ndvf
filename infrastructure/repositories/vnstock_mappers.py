from typing import Dict, Any, List
import pandas as pd
from ndvf_mvp.domain.models.company import Company, Sector
from ndvf_mvp.domain.models.metric import Metric, MetricValue, TimePoint

class VnstockMapper:
    @staticmethod
    def to_company(profile_data: Dict[str, Any]) -> Company:
        """
        Maps raw dictionary (from vnstock.company_overview) to Company domain model.
        """
        return Company(
            symbol=profile_data.get("symbol", "UNKNOWN"),
            name=profile_data.get("company_name", "Unknown Name"),
            exchange=profile_data.get("exchange", "HOSE"), # Default to HOSE
            sector=Sector(
                name=profile_data.get("industry", "Unclassified"),
                industry=profile_data.get("industry", "Unclassified")
            )
        )

    @staticmethod
    def to_metrics(df: pd.DataFrame, symbol: str) -> List[Metric]:
        """
        Maps financial dataframe to list of Metric domain models.
        Assumes df has columns like ['year', 'quarter', 'revenue', 'profit', etc.]
        """
        metrics = []
        # Check if empty
        if df.empty:
            return metrics

        # Iterate over rows
        for _, row in df.iterrows():
            year = int(row.get("year", 2023))
            quarter = int(row.get("quarter", 0)) if "quarter" in row else None
            
            time_point = TimePoint(
                value=f"{year}-Q{quarter}" if quarter else str(year),
                year=year,
                quarter=quarter
            )

            # Map specific columns to metrics
            # Example columns: 'revenue', 'net_profit'
            for col in df.columns:
                if col in ["year", "quarter", "ticker"]:
                    continue
                
                # Check if value is numeric
                try:
                    val = float(row[col])
                    metrics.append(Metric(
                        name=col,
                        metric_value=MetricValue(value=val),
                        time_point=time_point,
                        company_symbol=symbol
                    ))
                except (ValueError, TypeError):
                    continue
                    
        return metrics
