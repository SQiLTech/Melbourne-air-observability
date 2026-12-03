import json
from pathlib import Path
import duckdb

con = duckdb.connect("data/processed/melbourne_air.duckdb")

# 1. Clean raw completeness table using verified gap_category = 'valid'
con.execute("""
    CREATE OR REPLACE TABLE channel_completeness_2025 AS
    SELECT
        location_id, location_name, latitude, longitude, parameter_name, analysis_method_name,
        COUNT(*) AS total_hours,
        SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) AS valid_hours,
        COUNT(*) - SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) AS unexplained_gap_hours,
        ROUND(100.0 * SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) / COUNT(*), 2) AS completeness_pct,
        (100.0 * SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) / COUNT(*)) >= 75.0 AS meets_75pct_benchmark
    FROM availability_grid
    GROUP BY 1, 2, 3, 4, 5, 6;
""")

monthly_clean = con.execute("""
    SELECT
        location_name || ' · ' || parameter_name AS channel,
        location_name, parameter_name,
        EXTRACT(MONTH FROM hour_aest)::INT AS month_num,
        ROUND(100.0 * SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) / COUNT(*), 1) AS completeness_pct
    FROM availability_grid
    WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    GROUP BY 1, 2, 3, 4
    ORDER BY parameter_name, location_name, month_num
""").df().to_dict(orient="records")

uptime_clean = con.execute("""
    SELECT location_name, parameter_name, latitude, longitude, valid_hours,
           unexplained_gap_hours, completeness_pct, meets_75pct_benchmark
    FROM channel_completeness_2025
    WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    ORDER BY parameter_name, completeness_pct ASC
""").df().to_dict(orient="records")
con.close()

html = Path("index.html").read_text()

# Update JSON payload & clean JS property names
p_start = html.index("const DATA = ") + len("const DATA = ")
p_end = html.index(";\nconst MONTHS =", p_start)
payload = json.loads(html[p_start:p_end])
payload["uptime"] = uptime_clean
payload["monthly"] = monthly_clean
html = html[:p_start] + json.dumps(payload) + html[p_end:]

replacements = [
    ("m.adj_pct", "m.completeness_pct"),
    ("ch.adjusted_uptime_pct", "ch.completeness_pct"),
    ("st.adjusted_uptime_pct", "st.completeness_pct"),
    ("u.adjusted_uptime_pct", "u.completeness_pct"),
    ('src="assets/images/melbourne_airshed.jpg" alt="Melbourne urban airshed and Yarra River basin"',
     'src="assets/images/melbourne_airshed.jpeg" alt="Melbourne urban airshed and Yarra River basin"'),
    ('src="assets/images/melbourne_airshed.jpg" alt="Atmospheric monitoring equipment"',
     'src="assets/images/aqm_station.jpeg" alt="Outdoor air quality monitoring station enclosure"'),
    ("Footscray failed the 75% uptime benchmark across every criteria pollutant in 2025",
     "Footscray recorded <75% annual completeness across all three audited pollutants (PM2.5, PM10, O3)"),
    ("Each cell shows adjusted monthly uptime (% excluding scheduled winter O₃ shutdowns). Right marginal bars show unplanned missing % against the 25% max-gap cutoff (75% benchmark).",
     "Each cell shows monthly data completeness (% of hours with validated readings). Right marginal bars show unexplained missing % against an analyst-chosen 75% completeness benchmark (25% max gap)."),
    ("Unplanned Missing %", "Unexplained Gap %"),
    ("Footscray PM2.5 logged a 300.5-day continuous gap (17.3% uptime; only 58 complete 24h days).",
     "Footscray PM2.5 had zero published rows from 1 Jan to 28 Oct 2025 (300.5 days; 17.3% annual completeness, consistent with late commissioning or archive omission), then achieved 98.1% completeness (1,518 / 1,547 hrs) from 28 Oct 13:00 to 31 Dec 23:00. Note: NO2, SO2, and CO were excluded."),
    ("75% represents an analytical data-completeness benchmark aligned with standard Australian air-quality reporting practice.",
     "75% represents an analyst-chosen annual completeness benchmark; stations with zero published rows for a pollutant in 2025 cannot be detected from the observations extract alone."),
    ("Validated 2026-07-13</td>",
     "Validated 2026-07-13 (DataVic listing updated 2026-08-19)</td>"),
    ("<strong>1. Uptime &amp; Gap Taxonomy:</strong> Each station channel is evaluated against a complete 8,760-hour 2025 calendar spine. Because EPA Victoria's annual DataVic extract omits invalid/missing rows rather than storing NULLs, absent timestamps are classified into <em>seasonal switch-off</em> (winter O₃ equipment shutdowns, May-Sep), <em>announced maintenance</em>, or <em>unplanned outage</em>.",
     "<strong>1. Completeness &amp; Gap Taxonomy:</strong> Each station channel is evaluated against a complete 8,760-hour 2025 calendar spine. Because EPA Victoria's annual DataVic extract omits missing/unvalidated rows rather than storing NULLs, absent hours are audited as unexplained gaps. While EPA notes winter ozone switch-offs in parts of the network, our 2025 data for these sites shows no May-September winter pattern: 4 of 6 Greater Melbourne ozone sites reported in all 12 months of 2025, while Footscray began in late May and Mooroolbark stopped in March. Raw annual completeness (valid hours / 8,760) is therefore reported without seasonal denominator inflation. Historical maintenance notices were not archived in 2025, motivating our live snapshot workflow."),
]

missing = [old[:70] for old, _ in replacements if old not in html]
if missing:
    raise SystemExit("NOT FOUND in index.html:\n" + "\n".join(missing))

for old, new in replacements:
    html = html.replace(old, new)

Path("index.html").write_text(html)
print("All verified replacements applied cleanly with zero silent misses!")
