import json
from pathlib import Path
import duckdb

# 1. Recompute clean raw annual uptime (no arbitrary May-Sep denominator inflation)
con = duckdb.connect("data/processed/melbourne_air.duckdb")
con.execute("""
    CREATE OR REPLACE TABLE channel_uptime_clean AS
    SELECT
        location_id, location_name, latitude, longitude, parameter_name, analysis_method_name,
        COUNT(*) AS total_hours,
        SUM(CASE WHEN value IS NOT NULL AND validation_flag = 'Y' THEN 1 ELSE 0 END) AS valid_hours,
        COUNT(*) - SUM(CASE WHEN value IS NOT NULL AND validation_flag = 'Y' THEN 1 ELSE 0 END) AS unexplained_gap_hours,
        ROUND(100.0 * SUM(CASE WHEN value IS NOT NULL AND validation_flag = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 2) AS uptime_pct,
        (100.0 * SUM(CASE WHEN value IS NOT NULL AND validation_flag = 'Y' THEN 1 ELSE 0 END) / COUNT(*)) >= 75.0 AS meets_75pct_benchmark
    FROM availability_grid
    GROUP BY 1, 2, 3, 4, 5, 6;
""")

# Recompute monthly raw completeness for heatmap
monthly_clean = con.execute("""
    SELECT
        location_name || ' · ' || parameter_name AS channel,
        location_name, parameter_name,
        EXTRACT(MONTH FROM hour_aest)::INT AS month_num,
        ROUND(100.0 * SUM(CASE WHEN value IS NOT NULL AND validation_flag = 'Y' THEN 1 ELSE 0 END) / COUNT(*), 1) AS adj_pct
    FROM availability_grid
    WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    GROUP BY 1, 2, 3, 4
    ORDER BY parameter_name, location_name, month_num
""").df().to_dict(orient="records")

uptime_clean = con.execute("""
    SELECT location_name, parameter_name, latitude, longitude, valid_hours,
           unexplained_gap_hours, uptime_pct AS adjusted_uptime_pct, meets_75pct_benchmark
    FROM channel_uptime_clean
    WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    ORDER BY parameter_name, uptime_pct ASC
""").df().to_dict(orient="records")
con.close()

# Update payload inside index.html cleanly
html = Path("index.html").read_text()
payload_start = html.index("const DATA = ") + len("const DATA = ")
payload_end = html.index(";\nconst MONTHS =", payload_start)
payload = json.loads(html[payload_start:payload_end])
payload["uptime"] = uptime_clean
payload["monthly"] = monthly_clean
html = html[:payload_start] + json.dumps(payload) + html[payload_end:]

# 2. Apply all peer-review wording, image, date, and source link refinements
replacements = [
    ("across every criteria pollutant in 2025", "across every audited pollutant (PM2.5, PM10, O3) in 2025"),
    ("Unplanned Missing %", "Unexplained Gap %"),
    ("unplanned blackouts", "unexplained gaps"),
    ("unplanned outages", "unexplained gaps"),
    ("Longest single channel blackout", "Longest unexplained gap (Footscray PM2.5)"),
    ("sensors break down, undergo maintenance, or get switched off for the season", "hours may be absent due to maintenance, equipment faults, late commissioning, or archive omission"),
    ("Each cell shows adjusted monthly uptime (% excluding scheduled winter O₃ shutdowns). Right marginal bars show unplanned missing % against the 25% max-gap cutoff (75% benchmark).",
     "Each cell shows monthly data completeness (% of hours with validated readings). Right marginal bars show unexplained missing % against an analyst-chosen 75% completeness benchmark (25% max gap)."),
    ("Footscray PM2.5 logged a 300.5-day continuous gap (17.3% uptime; only 58 complete 24h days).",
     "Footscray PM2.5 had zero published rows from 1 Jan to 28 Oct 2025 (300.5 days; 17.3% annual completeness, consistent with late commissioning or archive omission). Note: NO2, SO2, and CO were excluded from this audit."),
    ("75% represents an analytical data-completeness benchmark aligned with standard Australian air-quality reporting practice.",
     "75% represents an analyst-chosen annual completeness benchmark; stations with zero published rows for a pollutant in 2025 cannot be detected from the observations extract alone."),
    ('src="assets/images/melbourne_airshed.jpeg" alt="Atmospheric monitoring equipment"',
     'src="assets/images/aqm_station.jpeg" alt="Outdoor air quality monitoring station enclosure"'),
    ("Validated 2026-07-13</td>",
     "Validated 2026-07-13 (DataVic listing updated 2026-08-19)</td>"),
    ("<strong>1. Uptime &amp; Gap Taxonomy:</strong> Each station channel is evaluated against a complete 8,760-hour 2025 calendar spine. Because EPA Victoria's annual DataVic extract omits invalid/missing rows rather than storing NULLs, absent timestamps are classified into <em>seasonal switch-off</em> (winter O₃ equipment shutdowns, May-Sep), <em>announced maintenance</em>, or <em>unplanned outage</em>.",
     "<strong>1. Completeness &amp; Gap Taxonomy:</strong> Each station channel is evaluated against a complete 8,760-hour 2025 calendar spine. Because EPA Victoria's annual DataVic extract omits missing/unvalidated rows rather than storing NULLs, absent hours are audited as unexplained gaps. While EPA documentation notes winter ozone switch-offs in parts of the network, inspection of 2025 monthly O₃ counts showed year-round operation across 5 of 6 Melbourne O₃ sites (with Footscray starting May 2025 and Mooroolbark stopping March 2025), so raw annual completeness (valid hours / 8,760) is reported without seasonal denominator inflation. Historical maintenance notices were not archived in 2025, motivating our live snapshot workflow."),
]

for old, new in replacements:
    html = html.replace(old, new)

Path("index.html").write_text(html)
print("Applied all peer-review refinements cleanly to index.html!")
