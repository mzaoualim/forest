# -*- coding: utf-8 -*-
from __future__ import annotations

DEFAULT_LOCALE = "fr_qc"

LOCALE_LABELS = {"fr_qc": "FR‑QC", "fr": "FR", "en": "EN"}

STRINGS = {
    "fr_qc": {
        "app_title": "Forêt / scieries — Risque approvisionnement (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité & contrôles",
            "3) Tableau de bord",
            "4) Triage & actions",
            "5) Scénario (what‑if)",
        ],
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "data_generate": "Générer données synthétiques",
        "data_upload": "Importer un CSV",
        "download_template": "Télécharger le gabarit CSV",
        "dq_title": "Contrôles de qualité",
        "dash_cover": "Jours de couverture (days of cover)",
        "dash_risk": "Score de risque (par semaine)",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "scenario_title": "Scénario multi‑variables",
        "scenario_deliveries": "Multiplicateur livraisons",
        "scenario_demand": "Multiplicateur demande",
        "scenario_thaw": "Risque dégel (0–1)",
        "disclaimer": "Démo sur données synthétiques. Les règles doivent être calibrées selon votre réalité opérationnelle.",
        "talk_track": "Ce que tu peux dire",
    },
    "fr": {
        "app_title": "Forêt / scieries — Risque d'approvisionnement (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité et contrôles",
            "3) Tableau de bord",
            "4) Triage et actions",
            "5) Scénario (what‑if)",
        ],
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "data_generate": "Générer des données synthétiques",
        "data_upload": "Importer un CSV",
        "download_template": "Télécharger le modèle CSV",
        "dq_title": "Contrôles de qualité",
        "dash_cover": "Jours de couverture",
        "dash_risk": "Score de risque (par semaine)",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "scenario_title": "Scénario multi‑variables",
        "scenario_deliveries": "Multiplicateur livraisons",
        "scenario_demand": "Multiplicateur demande",
        "scenario_thaw": "Risque dégel (0–1)",
        "disclaimer": "Démo sur données synthétiques. Les règles doivent être calibrées selon votre réalité opérationnelle.",
        "talk_track": "Ce que vous pouvez dire",
    },
    "en": {
        "app_title": "Forestry / sawmills — Supply risk (MVP)",
        "sidebar_language": "Language",
        "sidebar_mode": "Presenter mode (interview)",
        "tabs": [
            "0) Home — interview demo",
            "1) Data",
            "2) Data quality & controls",
            "3) Dashboard",
            "4) Triage & actions",
            "5) Scenario (what‑if)",
        ],
        "kpi_title": "Executive snapshot",
        "download_briefing": "Download — Brief (PDF)",
        "download_pack": "Download — Pack (ZIP)",
        "data_generate": "Generate synthetic data",
        "data_upload": "Upload a CSV",
        "download_template": "Download CSV template",
        "dq_title": "Data quality checks",
        "dash_cover": "Days of cover",
        "dash_risk": "Risk score (weekly)",
        "triage_topn": "Top N",
        "triage_min_score": "Minimum score",
        "scenario_title": "Multi‑variable scenario",
        "scenario_deliveries": "Deliveries multiplier",
        "scenario_demand": "Demand multiplier",
        "scenario_thaw": "Thaw risk (0–1)",
        "disclaimer": "Demo uses synthetic data. Rules must be calibrated to your operational reality.",
        "talk_track": "Talk track",
    },
}


def t(locale: str, key: str):
    loc = locale if locale in STRINGS else DEFAULT_LOCALE
    return STRINGS.get(loc, {}).get(key) or STRINGS["en"].get(key) or key


def localize_tier(v: str, locale: str) -> str:
    if locale == "en":
        return {"Faible": "Low", "Moyen": "Medium", "Élevé": "High", "Critique": "Critical"}.get(v, v)
    return v


def localize_action(v: str, locale: str) -> str:
    m = {
        "fr_qc": {
            "increase_deliveries": "Augmenter livraisons / sécuriser transport",
            "reduce_demand": "Réduire cadence / planifier arrêt",
            "diversify_suppliers": "Diversifier fournisseurs",
            "monitor": "Surveiller",
        },
        "fr": {
            "increase_deliveries": "Augmenter les livraisons",
            "reduce_demand": "Réduire la cadence / planifier un arrêt",
            "diversify_suppliers": "Diversifier les fournisseurs",
            "monitor": "Surveiller",
        },
        "en": {
            "increase_deliveries": "Increase deliveries / secure transport",
            "reduce_demand": "Reduce pace / plan downtime",
            "diversify_suppliers": "Diversify suppliers",
            "monitor": "Monitor",
        },
    }
    loc = locale if locale in m else "fr_qc"
    return m[loc].get(v, v)


def localize_reason_codes(v: str, locale: str) -> str:
    if not v or v == "—":
        return "—"
    codes = [c.strip() for c in str(v).split(";") if c.strip()]
    m = {
        "fr_qc": {
            "LOW_COVER": "Couverture faible",
            "THAW_RISK": "Risque dégel",
            "ROUTE_RISK": "Risque transport",
            "SUPPLIER_CONC": "Concentration fournisseur",
        },
        "fr": {
            "LOW_COVER": "Couverture faible",
            "THAW_RISK": "Risque de dégel",
            "ROUTE_RISK": "Risque transport",
            "SUPPLIER_CONC": "Concentration fournisseur",
        },
        "en": {
            "LOW_COVER": "Low cover",
            "THAW_RISK": "Thaw risk",
            "ROUTE_RISK": "Transport risk",
            "SUPPLIER_CONC": "Supplier concentration",
        },
    }
    loc = locale if locale in m else "fr_qc"
    return "; ".join([m[loc].get(c, c) for c in codes])
