import json
from pathlib import Path
import duckdb

con = duckdb.connect("data/processed/melbourne_air.duckdb", read_only=True)

uptime = con.execute("""
    SELECT location_name, parameter_name, valid_hours, seasonal_off_hours,
           unplanned_gap_hours, adjusted_uptime_pct, meets_75pct_benchmark
    FROM channel_uptime_summary
    WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    ORDER BY parameter_name, adjusted_uptime_pct ASC
""").df().to_dict(orient="records")

strips = con.execute("""
    SELECT location_name || ' · ' || parameter_name AS channel,
           location_name, parameter_name,
           EXTRACT(DOY FROM hour_aest)::INT AS doy,
           CASE WHEN SUM(CASE WHEN gap_category = 'unplanned_outage' THEN 1 ELSE 0 END) >= 6 THEN 'gap'
                WHEN SUM(CASE WHEN gap_category = 'seasonal_switch_off' THEN 1 ELSE 0 END) >= 12 THEN 'seasonal'
                ELSE 'valid' END AS status
    FROM availability_grid
    WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    GROUP BY 1, 2, 3, 4
    ORDER BY parameter_name, location_name, doy
""").df().to_dict(orient="records")

blindspots = con.execute("""
    SELECT sa2_name, sa4_name, erp_2025, parameter_name,
           nearest_reliable_station, dist_to_station_km, pop_weighted_blindspot_score
    FROM sa2_pollutant_blindspots
    ORDER BY parameter_name, pop_weighted_blindspot_score DESC
""").df().to_dict(orient="records")

con.close()

Path("data/processed/report_payload.json").write_text(
    json.dumps({"uptime": uptime, "strips": strips, "blindspots": blindspots})
)
print("Exported clean JSON payload:", len(uptime), "channels,", len(blindspots), "SA2 rows")
