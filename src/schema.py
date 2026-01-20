# -*- coding: utf-8 -*-
from __future__ import annotations

import pandas as pd


REQUIRED = [
    "week_start",
    "site",
    "inventory_m3",
    "consumption_m3",
    "deliveries_m3",
    "route_risk",
    "supplier_concentration",
    "lead_time_days",
]


SYNONYMS = {
    "week": "week_start",
    "week_start_date": "week_start",
    "mill": "site",
    "inventory": "inventory_m3",
    "consumption": "consumption_m3",
    "deliveries": "deliveries_m3",
}


def standardize_columns(df: pd.DataFrame):
    rename = {}
    cols = list(df.columns)
    for c in cols:
        key = str(c).strip().lower()
        if key in SYNONYMS:
            rename[c] = SYNONYMS[key]
    out = df.rename(columns=rename)
    return out, rename


def field_specs():
    return {
        "week_start": "Date de début de semaine (YYYY-MM-DD)",
        "site": "Site / scierie / usine",
        "inventory_m3": "Inventaire début semaine (m3)",
        "consumption_m3": "Consommation semaine (m3)",
        "deliveries_m3": "Livraisons semaine (m3)",
        "route_risk": "Risque transport (0-1)",
        "supplier_concentration": "Part du top fournisseur (0-1)",
        "lead_time_days": "Délai moyen (jours)",
    }


def required_columns():
    return list(REQUIRED)
