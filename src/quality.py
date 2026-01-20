from __future__ import annotations

from typing import List, Tuple
import pandas as pd

from .schema import required_columns


def run_quality_checks(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    issues: List[dict] = []

    n_rows = len(df)
    missing_cols = [c for c in required_columns() if c not in df.columns]
    for c in missing_cols:
        issues.append({"issue_type": f"Missing column: {c}", "severity": "Critical", "count": n_rows, "examples": "—"})

    # duplicates
    if "week_start" in df.columns and "site" in df.columns:
        dup = df.duplicated(subset=["week_start", "site"], keep=False)
        if dup.any():
            ex = df.loc[dup, ["week_start", "site"]].head(5).astype(str).agg(" | ".join, axis=1).tolist()
            issues.append({"issue_type": "Duplicate (week_start, site)", "severity": "High", "count": int(dup.sum()), "examples": ", ".join(ex)})

    # ranges
    for c in ["inventory_m3", "consumption_m3", "deliveries_m3"]:
        if c in df.columns:
            v = pd.to_numeric(df[c], errors="coerce")
            bad = v < 0
            if bad.any():
                issues.append({"issue_type": f"Negative values: {c}", "severity": "High", "count": int(bad.sum()), "examples": "—"})

    for c in ["route_risk", "supplier_concentration"]:
        if c in df.columns:
            v = pd.to_numeric(df[c], errors="coerce")
            bad = (v < 0) | (v > 1)
            if bad.any():
                issues.append({"issue_type": f"Out of range (0..1): {c}", "severity": "Medium", "count": int(bad.sum()), "examples": "—"})

    summary = pd.DataFrame([{"rows": n_rows, "columns": len(df.columns), "issues": len(issues)}])
    return summary, pd.DataFrame(issues)
