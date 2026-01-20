from __future__ import annotations

import numpy as np
import pandas as pd


def score_supply(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    inv = pd.to_numeric(out.get("inventory_m3"), errors="coerce").fillna(0)
    cons = pd.to_numeric(out.get("consumption_m3"), errors="coerce").replace(0, np.nan)
    cover_days = (inv / cons) * 7.0
    cover_days = cover_days.fillna(0)

    route_risk = pd.to_numeric(out.get("route_risk"), errors="coerce").fillna(0)
    thaw_risk = pd.to_numeric(out.get("thaw_risk"), errors="coerce").fillna(0)
    conc = pd.to_numeric(out.get("supplier_concentration"), errors="coerce").fillna(0)

    scores = []
    tiers = []
    actions = []
    reasons_all = []

    for i in range(len(out)):
        reasons = []
        s = 0

        cd = float(cover_days.iloc[i])
        if cd < 3:
            s += 45
            reasons.append("LOW_COVER")
        elif cd < 5:
            s += 28
            reasons.append("LOW_COVER")
        elif cd < 7:
            s += 15

        rr = float(route_risk.iloc[i])
        if rr > 0.7:
            s += 18
            reasons.append("ROUTE_RISK")
        elif rr > 0.5:
            s += 10
            reasons.append("ROUTE_RISK")

        tr = float(thaw_risk.iloc[i])
        if tr > 0.65:
            s += 18
            reasons.append("THAW_RISK")
        elif tr > 0.45:
            s += 10
            reasons.append("THAW_RISK")

        sc = float(conc.iloc[i])
        if sc > 0.75:
            s += 12
            reasons.append("SUPPLIER_CONC")
        elif sc > 0.6:
            s += 6
            reasons.append("SUPPLIER_CONC")

        score = int(np.clip(s, 0, 100))

        if score < 25:
            tier = "Faible"
        elif score < 50:
            tier = "Moyen"
        elif score < 75:
            tier = "Élevé"
        else:
            tier = "Critique"

        if tier == "Critique":
            action = "increase_deliveries" if cd < 5 else "diversify_suppliers"
        elif tier == "Élevé":
            action = "increase_deliveries" if rr + tr > 1.0 else "diversify_suppliers"
        elif tier == "Moyen":
            action = "monitor"
        else:
            action = "monitor"

        scores.append(score)
        tiers.append(tier)
        actions.append(action)
        reasons_all.append(";".join(reasons[:5]) if reasons else "—")

    out["cover_days"] = cover_days.round(1)
    out["risk_score"] = scores
    out["risk_tier"] = tiers
    out["recommended_action"] = actions
    out["reason_codes"] = reasons_all

    return out


def make_action_list(df_scored: pd.DataFrame, top_n: int = 50) -> pd.DataFrame:
    cols = [
        "week_start",
        "site",
        "cover_days",
        "inventory_m3",
        "consumption_m3",
        "deliveries_m3",
        "route_risk",
        "thaw_risk",
        "supplier_concentration",
        "risk_score",
        "risk_tier",
        "recommended_action",
        "reason_codes",
    ]
    existing = [c for c in cols if c in df_scored.columns]
    out = df_scored.sort_values(by=["risk_score", "cover_days"], ascending=[False, True], kind="mergesort")
    return out[existing].head(top_n).reset_index(drop=True)
