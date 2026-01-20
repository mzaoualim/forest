# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
import pandas as pd
import altair as alt
import streamlit as st

from src.i18n import DEFAULT_LOCALE, LOCALE_LABELS, t, localize_action, localize_reason_codes, localize_tier
from src.mock_data import generate_mock_supply, make_template_csv
from src.schema import field_specs, standardize_columns
from src.quality import run_quality_checks
from src.scoring import score_supply, make_action_list
from src.reporting import build_audit_trail, audit_trail_to_bytes, dataframe_to_csv_bytes, make_zip_bytes, make_pdf_briefing_note


APP_ID = "forest"
SCORING_VERSION = "v0.1"


def k(page: str, name: str) -> str:
    return f"{APP_ID}__{page}__{name}"


def _localize_display(df: pd.DataFrame, locale: str) -> pd.DataFrame:
    out = df.copy()
    if "risk_tier" in out.columns:
        out["risk_tier"] = out["risk_tier"].map(lambda x: localize_tier(str(x), locale))
    if "recommended_action" in out.columns:
        out["recommended_action"] = out["recommended_action"].map(lambda x: localize_action(str(x), locale))
    if "reason_codes" in out.columns:
        out["reason_codes"] = out["reason_codes"].map(lambda x: localize_reason_codes(str(x), locale))
    return out


def main():
    st.set_page_config(page_title="Forest supply MVP", layout="wide")

    locale = st.sidebar.selectbox(
        t(DEFAULT_LOCALE, "sidebar_language"),
        options=list(LOCALE_LABELS.keys()),
        format_func=lambda x: LOCALE_LABELS.get(x, x),
        index=list(LOCALE_LABELS.keys()).index(DEFAULT_LOCALE),
        key=k("sidebar", "locale"),
    )
    presenter = st.sidebar.toggle(t(locale, "sidebar_mode"), value=True, key=k("sidebar", "presenter"))

    st.title(t(locale, "app_title"))
    tabs = st.tabs(t(locale, "tabs"))

    if "df_raw" not in st.session_state:
        st.session_state["df_raw"] = generate_mock_supply(n_weeks=20, seed=7)
        st.session_state["data_source"] = "synthetic"

    df_raw = st.session_state.get("df_raw")
    df_std, _ = standardize_columns(df_raw)
    df_scored = score_supply(df_std)

    # --- Home ---
    with tabs[0]:
        st.subheader(t(locale, "kpi_title"))
        n = len(df_scored)
        crit = int((df_scored.get("risk_tier", "") == "Critique").sum()) if n else 0
        high = int(df_scored.get("risk_tier", "").isin(["Élevé", "Critique"]).sum()) if n else 0
        min_cover = float(pd.to_numeric(df_scored.get("cover_days"), errors="coerce").min()) if n else 0

        c1, c2, c3 = st.columns(3)
        c1.metric("records", n)
        c2.metric("high/critical", high)
        c3.metric("min cover (days)", f"{min_cover:,.1f}")

        al = make_action_list(df_scored, top_n=60)
        top_actions = al["recommended_action"].value_counts().head(4).to_dict() if len(al) else {}
        if top_actions:
            show = pd.DataFrame({"action": list(top_actions.keys()), "count": list(top_actions.values())})
            show["action"] = show["action"].map(lambda x: localize_action(str(x), locale))
            st.dataframe(show, use_container_width=True, height=200)

        pdf = make_pdf_briefing_note(
            locale=locale,
            title=("Note — Risque approvisionnement" if locale != "en" else "Brief — Supply risk"),
            subtitle=("Démo MVP (données synthétiques) : jours de couverture + score de risque." if locale != "en" else "MVP demo (synthetic data): days of cover + risk score."),
            as_of=f"Date: {date.today().isoformat()}",
            kpis={"Records": n, "High/Critical": high, "Critical": crit, "Min cover": f"{min_cover:,.1f}"},
            top_actions=[(localize_action(a, locale), int(c)) for a, c in top_actions.items()],
            plan_30_60_90=[
                ("30 jours" if locale != "en" else "30 days", ["Valider données (unités/exports)", "Calibrer seuils cover", "Mettre en place KPI simple"]),
                ("60 jours" if locale != "en" else "60 days", ["Intégrer contraintes transport", "Suivi fournisseurs", "What-if validé"]),
                ("90 jours" if locale != "en" else "90 days", ["Automatiser reporting", "Optimiser stock sécurité", "Boucle d'amélioration continue"]),
            ],
            disclaimer=t(locale, "disclaimer"),
        )

        c1, c2 = st.columns([1, 1])
        with c1:
            st.download_button(t(locale, "download_briefing"), data=pdf, file_name="forest_brief.pdf", mime="application/pdf", key=k("home", "brief"))

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"top_n": 60},
        )
        pack = make_zip_bytes({
            "triage_actions.csv": dataframe_to_csv_bytes(_localize_display(al, locale)),
            "audit_trail.json": audit_trail_to_bytes(audit),
            "brief.pdf": pdf,
        })
        with c2:
            st.download_button(t(locale, "download_pack"), data=pack, file_name="forest_pack.zip", mime="application/zip", key=k("home", "pack"))

        if presenter:
            st.info(f"**{t(locale, 'talk_track')}**: Je transforme des données d'approvisionnement en décisions : semaines à risque, facteurs explicables, et un mode what‑if pour arbitrer cadence vs stock.")

    # --- Data ---
    with tabs[1]:
        st.markdown("### " + t(locale, "data_generate"))
        c1, c2, c3 = st.columns([1, 1, 2])
        with c1:
            n_weeks = st.slider("weeks", 8, 52, 20, 4, key=k("data", "weeks"))
        with c2:
            seed = st.number_input("seed", 0, 9999, 7, 1, key=k("data", "seed"))
        with c3:
            if st.button(t(locale, "data_generate"), key=k("data", "gen")):
                st.session_state["df_raw"] = generate_mock_supply(n_weeks=int(n_weeks), seed=int(seed))
                st.session_state["data_source"] = "synthetic"
                st.experimental_rerun()

        st.markdown("### " + t(locale, "data_upload"))
        up = st.file_uploader("CSV", type=["csv"], key=k("data", "upload"))
        if up is not None:
            df = pd.read_csv(up)
            st.session_state["df_raw"] = df
            st.session_state["data_source"] = "uploaded_csv"
            st.success("CSV loaded")
            st.experimental_rerun()

        tpl = make_template_csv()
        st.download_button(t(locale, "download_template"), data=tpl.to_csv(index=False).encode("utf-8"), file_name="forest_template.csv", mime="text/csv", key=k("data", "tpl"))

        st.markdown("### Preview")
        st.dataframe(st.session_state.get("df_raw").head(30), use_container_width=True)

        st.markdown("### Data dictionary")
        specs = field_specs()
        st.dataframe(pd.DataFrame({"field": list(specs.keys()), "description": list(specs.values())}), use_container_width=True, height=240)

    # --- Quality ---
    with tabs[2]:
        st.subheader(t(locale, "dq_title"))
        summary, issues = run_quality_checks(df_std)
        st.markdown("#### Summary")
        st.dataframe(summary, use_container_width=True)
        st.markdown("#### Issues")
        st.dataframe(issues if not issues.empty else pd.DataFrame([{ "issue_type": "—", "severity": "—", "count": 0, "examples": "—" }]), use_container_width=True, height=260)

    # --- Dashboard ---
    with tabs[3]:
        st.markdown("### " + t(locale, "dash_cover"))
        cover = df_scored.copy()
        cover["week_start"] = pd.to_datetime(cover["week_start"], errors="coerce")
        chart = alt.Chart(cover.dropna(subset=["week_start"]))            .mark_line(point=True)            .encode(x="week_start:T", y="cover_days:Q", color="site:N", tooltip=["week_start", "site", "cover_days"])
        st.altair_chart(chart, use_container_width=True)

        st.markdown("### " + t(locale, "dash_risk"))
        r = cover.copy()
        chart2 = alt.Chart(r.dropna(subset=["week_start"]))            .mark_line(point=True)            .encode(x="week_start:T", y="risk_score:Q", color="site:N", tooltip=["week_start", "site", "risk_score", "risk_tier"])
        st.altair_chart(chart2, use_container_width=True)

    # --- Triage ---
    with tabs[4]:
        c1, c2 = st.columns([1, 1])
        with c1:
            top_n = st.slider(t(locale, "triage_topn"), 10, 200, 60, 10, key=k("triage", "topn"))
        with c2:
            min_score = st.slider(t(locale, "triage_min_score"), 0, 100, 40, 5, key=k("triage", "min"))

        tri = df_scored[pd.to_numeric(df_scored["risk_score"], errors="coerce").fillna(0) >= int(min_score)]
        al2 = make_action_list(tri, top_n=int(top_n))
        st.dataframe(_localize_display(al2, locale), use_container_width=True, height=420)

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"min_score": int(min_score), "top_n": int(top_n)},
        )

        d1, d2 = st.columns([1, 1])
        with d1:
            st.download_button("CSV", data=dataframe_to_csv_bytes(_localize_display(al2, locale)), file_name="forest_actions.csv", mime="text/csv", key=k("triage", "csv"))
        with d2:
            st.download_button("audit JSON", data=audit_trail_to_bytes(audit), file_name="forest_audit.json", mime="application/json", key=k("triage", "audit"))

    # --- Scenario ---
    with tabs[5]:
        st.subheader(t(locale, "scenario_title"))

        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            deliveries_mult = st.slider(t(locale, "scenario_deliveries"), 0.6, 1.4, 1.0, 0.05, key=k("scen", "del"))
        with c2:
            demand_mult = st.slider(t(locale, "scenario_demand"), 0.6, 1.4, 1.0, 0.05, key=k("scen", "dem"))
        with c3:
            thaw_override = st.slider(t(locale, "scenario_thaw"), 0.0, 1.0, 0.0, 0.05, key=k("scen", "thaw"))

        scen = df_std.copy()
        scen["deliveries_m3"] = (pd.to_numeric(scen["deliveries_m3"], errors="coerce").fillna(0) * float(deliveries_mult)).round(0)
        scen["consumption_m3"] = (pd.to_numeric(scen["consumption_m3"], errors="coerce").fillna(0) * float(demand_mult)).round(0)
        if thaw_override > 0:
            scen["thaw_risk"] = float(thaw_override)

        scored2 = score_supply(scen)

        st.markdown("#### Result (top risk)")
        st.dataframe(_localize_display(make_action_list(scored2, top_n=30), locale), use_container_width=True, height=420)


if __name__ == "__main__":
    main()
