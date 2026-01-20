# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date, timedelta
import numpy as np
import pandas as pd

from .schema import required_columns


def make_template_csv() -> pd.DataFrame:
    return pd.DataFrame({c: [] for c in required_columns()})


def generate_mock_supply(n_weeks: int = 16, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    sites = ["La Tuque", "Rivière-aux-Rats", "Parent"]

    start = date.today() - timedelta(days=n_weeks * 7)
    rows = []
    for w in range(n_weeks):
        week_start = start + timedelta(days=7 * w)
        for s in sites:
            base_consumption = rng.integers(2500, 4200)
            deliveries = int(base_consumption * rng.uniform(0.85, 1.15))
            inventory = int(base_consumption * rng.uniform(1.0, 2.4))
            route_risk = float(np.clip(rng.normal(0.35, 0.18), 0, 1))
            supplier_conc = float(np.clip(rng.normal(0.55, 0.18), 0.2, 0.95))
            lead = int(np.clip(rng.normal(4.5, 2.0), 1, 12))

            # Simulate thaw season risk roughly (spring weeks)
            thaw = 0.0
            if week_start.month in [3, 4, 5]:
                thaw = float(np.clip(rng.normal(0.6, 0.25), 0, 1))
            else:
                thaw = float(np.clip(rng.normal(0.15, 0.12), 0, 1))

            rows.append(
                {
                    "week_start": week_start.isoformat(),
                    "site": s,
                    "inventory_m3": inventory,
                    "consumption_m3": base_consumption,
                    "deliveries_m3": deliveries,
                    "route_risk": route_risk,
                    "thaw_risk": thaw,
                    "supplier_concentration": supplier_conc,
                    "lead_time_days": lead,
                }
            )

    df = pd.DataFrame(rows)
    return df
