import altair as alt
import duckdb
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Melbourne Air Observability: Survey Sheet", layout="wide")

st.markdown("""
<style>
@import url('https://googleapis.com');
:root { --paper: #E6ECE8; --ink: #0E1F2F; --muted: #415666; --rule: #9EB0A6; }
.stApp { background-color: var(--paper); color: var(--ink); font-family: 'Atkinson Hyperlegible Next', sans-serif; }
h1, h2, h3, p, li, label, .stMarkdown { color: var(--ink) !important; font-family: 'Atkinson Hyperlegible Next', sans-serif !important; }
.survey-header { border-top: 3px solid var(--ink); border-bottom: 1.5px solid var(--ink); padding: 1.2rem 0 1rem 0; margin-bottom: 1.5rem; }
.survey-kicker { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.survey-title { font-size: 2.05rem; font-weight: 700; line-height: 1.15; margin: 0.3rem 0 0.5rem 0; }
.source-line { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.75rem; color: var(--muted); margin: 0.35rem 0 1.5rem 0; }
.hatch-swatch { display: inline-block; width: 16px; height: 11px; background: repeating-linear-gradient(-45deg, #D90368, #D90368 3px, #E6ECE8 3px, #E6ECE8 6px); border: 1px solid #D90368; vertical-align: middle; margin-right: 5px; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_audit_data():
    con = duckdb.connect("data/processed/melbourne_air.duckdb", read_only=True)
    uptime = con.execute("""
        SELECT location_name, parameter_name, adjusted_uptime_pct, unplanned_gap_hours, meets_75pct_benchmark
        FROM channel_uptime_summary WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
        ORDER BY parameter_name, adjusted_uptime_pct ASC
    """).df()
    strips = con.execute("""
        SELECT location_name || ' · ' || parameter_name AS channel_label, parameter_name,
               DATE_TRUNC('day', hour_aest) AS day_start,
               DATE_TRUNC('day', hour_aest) + INTERVAL '1 day' AS day_end,
               SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) AS valid_hrs,
               SUM(CASE WHEN gap_category = 'seasonal_switch_off' THEN 1 ELSE 0 END) AS seasonal_hrs,
               SUM(CASE WHEN gap_category = 'unplanned_outage' THEN 1 ELSE 0 END) AS unplanned_hrs,
               CASE WHEN SUM(CASE WHEN gap_category = 'unplanned_outage' THEN 1 ELSE 0 END) >= 6 THEN 'Unplanned Gap (>=6h)'
                    WHEN SUM(CASE WHEN gap_category = 'seasonal_switch_off' THEN 1 ELSE 0 END) >= 12 THEN 'Seasonal Switch-Off'
                    ELSE 'Valid (>=18h)' END AS day_status
        FROM availability_grid
        WHERE parameter_name IN ('PM2.5', 'PM10', 'O3') AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
        GROUP BY 1, 2, 3, 4 ORDER BY parameter_name, channel_label, day_start
    """).df()
    blindspots = con.execute("""
        SELECT sa2_name, erp_2025, parameter_name, nearest_reliable_station, dist_to_station_km,
               ROUND(dist_to_station_km, 1) || ' km (' || nearest_reliable_station || ')' AS bar_label,
               pop_weighted_blindspot_score
        FROM sa2_pollutant_blindspots ORDER BY parameter_name, pop_weighted_blindspot_score DESC
    """).df()
    con.close()
    return uptime, strips, blindspots

uptime_df, strips_df, blindspots_df = load_audit_data()

st.markdown("""
<div class="survey-header">
  <div class="survey-kicker">OBSERVABILITY SURVEY SHEET · GREATER MELBOURNE · 2025 VALIDATED ARCHIVE</div>
  <div class="survey-title">What Melbourne's Air-Quality Network Cannot See</div>
  <p>Auditing EPA Victoria's 8,760-hour 2025 record at the <strong>site × pollutant × hour</strong> level reveals severe channel-specific blackouts across inner-west industrial corridors and outer-ring growth suburbs.</p>
</div>
""", unsafe_allow_html=True)

st.subheader("Footscray failed the 75% uptime benchmark across every criteria pollutant in 2025")
st.markdown('<span style="display:inline-block;width:14px;height:11px;background:#0E1F2F;vertical-align:middle;"></span> <strong>Valid day (&ge;18h)</strong> &nbsp;&nbsp; <span style="display:inline-block;width:14px;height:11px;background:#8CA397;vertical-align:middle;"></span> <strong>Seasonal O3 switch-off</strong> &nbsp;&nbsp; <span class="hatch-swatch"></span> <strong>Unplanned gap (&ge;6h missing)</strong>', unsafe_allow_html=True)

pol_filter = st.radio("Filter survey sheet:", ["All (PM2.5, PM10, O3)", "PM2.5", "PM10", "O3"], horizontal=True)
plot_df = strips_df if pol_filter.startswith("All") else strips_df[strips_df["parameter_name"] == pol_filter]

strip_chart = alt.Chart(plot_df).mark_rect(strokeWidth=0).encode(
    x=alt.X("day_start:T", title=None, axis=alt.Axis(format="%b", tickCount="month", labelColor="#0E1F2F", grid=False)),
    x2="day_end:T",
    y=alt.Y("channel_label:N", title=None, axis=alt.Axis(labelColor="#0E1F2F", labelFont="Atkinson Hyperlegible Mono", labelFontSize=11, labelLimit=240)),
    color=alt.Color("day_status:N", scale=alt.Scale(domain=["Valid (>=18h)", "Seasonal Switch-Off", "Unplanned Gap (>=6h)"], range=["#0E1F2F", "#8CA397", "#D90368"]), legend=None),
    tooltip=["channel_label:N", alt.Tooltip("day_start:T", title="Date", format="%Y-%m-%d"), "valid_hrs:Q", "unplanned_hrs:Q", "seasonal_hrs:Q"]
).properties(height=max(260, len(plot_df["channel_label"].unique()) * 28)).configure_view(stroke="#0E1F2F", strokeWidth=1, fill="#DCE4DF").configure(background="#E6ECE8")

st.altair_chart(strip_chart, use_container_width=True)
st.markdown('<div class="source-line">Source: EPA Victoria 2025 Validated Hourly Averages (DataVic, CC BY 4.0). Footscray PM2.5 recorded 17.33% annual uptime (1,518 / 8,760 hrs); Box Hill PM2.5 recorded 73.03%.</div>', unsafe_allow_html=True)

c1, c2 = st.columns([1.2, 0.8], gap="large")
with c1:
    st.subheader("Fast-growing outer corridors sit 23-50 km from a reliable PM2.5 monitor")
    sel_pol = st.selectbox("Select pollutant:", ["PM2.5", "PM10", "O3"])
    top_sa2 = blindspots_df[blindspots_df["parameter_name"] == sel_pol].head(10)
    base = alt.Chart(top_sa2).encode(
        x=alt.X("pop_weighted_blindspot_score:Q", title="Blindspot Score (Residents × km)", scale=alt.Scale(domain=[0, top_sa2["pop_weighted_blindspot_score"].max() * 1.38]), axis=alt.Axis(labelColor="#0E1F2F", titleColor="#0E1F2F")),
        y=alt.Y("sa2_name:N", sort="-x", title=None, axis=alt.Axis(labelColor="#0E1F2F", labelLimit=220))
    )
    bars = base.mark_bar(color="#0E1F2F").encode(tooltip=["sa2_name:N", "erp_2025:Q", "nearest_reliable_station:N", "dist_to_station_km:Q"])
    labels = base.mark_text(align="left", dx=5, color="#0E1F2F", font="Atkinson Hyperlegible Mono", fontSize=10.5).encode(text="bar_label:N")
    st.altair_chart((bars + labels).properties(height=340).configure_view(strokeWidth=0, fill="#E6ECE8").configure(background="#E6ECE8"), use_container_width=True)
    st.markdown('<div class="source-line">Source: ABS ASGS Ed. 3 GDA2020 SA2 centroids projected to EPSG:7855 + ABS Regional Population 2024-25 (30 June 2025 ERP).</div>', unsafe_allow_html=True)

with c2:
    st.subheader("Spatial interpolation misses 34-35% of elevated PM2.5 during outages")
    st.markdown("""
    * **Footscray Real-Gap Reconstruction:** `34.0%` MAPE on elevated hours (>=5 ug/m3), `2.80 ug/m3` MAE (`n = 1,518` valid hrs).
    * **Box Hill Real-Gap Reconstruction:** `35.4%` MAPE on elevated hours, `3.18 ug/m3` MAE (`n = 6,397` valid hrs).
    * **Controlled 7-Day Blackout (May 2025):** Underestimated peak hourly PM2.5 by **`+17.87 ug/m3`** at Brighton and **`+9.69 ug/m3`** at Melbourne CBD.
    """)
    st.dataframe(uptime_df.rename(columns={"location_name": "Site", "parameter_name": "Channel", "adjusted_uptime_pct": "Adj. Uptime %", "unplanned_gap_hours": "Unplanned Gap (h)", "meets_75pct_benchmark": "≥75% Pass"}), use_container_width=True, height=230, hide_index=True)
