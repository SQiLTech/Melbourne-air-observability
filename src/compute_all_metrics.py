import json
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect("data/processed/melbourne_air.duckdb")
con.execute("INSTALL spatial; LOAD spatial;")

# 1. Deduplicated channel uptime + longest outage streak + complete 24h days
uptime = con.execute("""
    WITH ordered AS (
        SELECT location_name, parameter_name, hour_aest, gap_category,
               ROW_NUMBER() OVER (PARTITION BY location_name, parameter_name ORDER BY hour_aest)
                 - ROW_NUMBER() OVER (PARTITION BY location_name, parameter_name, gap_category ORDER BY hour_aest) AS grp
        FROM availability_grid
        WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
          AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    ),
    streak_counts AS (
        SELECT location_name, parameter_name, grp, COUNT(*) AS streak_hrs
        FROM ordered WHERE gap_category = 'unplanned_outage'
        GROUP BY 1, 2, 3
    ),
    max_streaks AS (
        SELECT location_name, parameter_name, MAX(streak_hrs) AS max_gap_hrs
        FROM streak_counts GROUP BY 1, 2
    ),
    daily_complete AS (
        SELECT location_name, parameter_name, SUM(CASE WHEN valid_h = 24 THEN 1 ELSE 0 END) AS complete_days
        FROM (
            SELECT location_name, parameter_name, DATE_TRUNC('day', hour_aest),
                   SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) AS valid_h
            FROM availability_grid
            WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
              AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
            GROUP BY 1, 2, 3
        ) GROUP BY 1, 2
    )
    SELECT u.location_name, u.parameter_name, u.latitude, u.longitude,
           u.valid_hours, u.seasonal_off_hours, u.unplanned_gap_hours,
           u.adjusted_uptime_pct, u.meets_75pct_benchmark,
           COALESCE(ms.max_gap_hrs, 0) AS max_gap_hrs,
           ROUND(COALESCE(ms.max_gap_hrs, 0) / 24.0, 1) AS max_gap_days,
           COALESCE(dc.complete_days, 0) AS complete_days
    FROM channel_uptime_summary u
    LEFT JOIN max_streaks ms ON u.location_name = ms.location_name AND u.parameter_name = ms.parameter_name
    LEFT JOIN daily_complete dc ON u.location_name = dc.location_name AND u.parameter_name = dc.parameter_name
    WHERE u.parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND u.location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    ORDER BY u.parameter_name, u.adjusted_uptime_pct ASC
""").df()

# 2. Population coverage buffers (5, 10, 20, 30 km) & threshold sensitivity (50, 75, 90, 95%) for PM2.5
buffers = con.execute("""
    WITH tot AS (SELECT SUM(erp_2025) AS total_pop FROM melbourne_sa2_projected)
    SELECT
        ROUND(100.0 * SUM(CASE WHEN dist_to_station_km <= 5  THEN erp_2025 ELSE 0 END) / MAX(tot.total_pop), 1) AS pct_within_5km,
        ROUND(100.0 * SUM(CASE WHEN dist_to_station_km <= 10 THEN erp_2025 ELSE 0 END) / MAX(tot.total_pop), 1) AS pct_within_10km,
        ROUND(100.0 * SUM(CASE WHEN dist_to_station_km <= 20 THEN erp_2025 ELSE 0 END) / MAX(tot.total_pop), 1) AS pct_within_20km,
        ROUND(100.0 * SUM(CASE WHEN dist_to_station_km <= 30 THEN erp_2025 ELSE 0 END) / MAX(tot.total_pop), 1) AS pct_within_30km,
        MAX(tot.total_pop) AS total_melb_pop
    FROM sa2_pollutant_blindspots CROSS JOIN tot
    WHERE parameter_name = 'PM2.5'
""").df().to_dict(orient="records")[0]

sensitivity = []
for thresh in [50.0, 75.0, 90.0, 95.0]:
    row = con.execute(f"""
        WITH qual AS (
            SELECT location_name, ST_Transform(ST_Point(longitude, latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true) AS geom
            FROM channel_uptime_summary
            WHERE parameter_name = 'PM2.5' AND adjusted_uptime_pct >= {thresh}
              AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
        ),
        dists AS (
            SELECT m.erp_2025,
                   (SELECT MIN(ST_Distance(m.centroid_7855, q.geom)) / 1000.0 FROM qual q) AS min_km
            FROM melbourne_sa2_projected m
        )
        SELECT COUNT(*) AS n_stations FROM qual
    """).fetchone()[0]
    avg_km = con.execute(f"""
        WITH qual AS (
            SELECT location_name, ST_Transform(ST_Point(longitude, latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true) AS geom
            FROM channel_uptime_summary
            WHERE parameter_name = 'PM2.5' AND adjusted_uptime_pct >= {thresh}
              AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
        ),
        dists AS (
            SELECT m.erp_2025,
                   (SELECT MIN(ST_Distance(m.centroid_7855, q.geom)) / 1000.0 FROM qual q) AS min_km
            FROM melbourne_sa2_projected m
        )
        SELECT ROUND(SUM(erp_2025 * min_km) / SUM(erp_2025), 2), ROUND(MAX(min_km), 2) FROM dists
    """).fetchone()
    sensitivity.append({"threshold_pct": int(thresh), "qualifying_metro_sites": row, "pop_weighted_mean_km": avg_km[0], "max_sa2_km": avg_km[1]})

print("Buffers (PM2.5 >=75%):", buffers)
print("Threshold Sensitivity:", sensitivity)
Path("data/processed/audit_extensions.json").write_text(
    json.dumps({"uptime": uptime.to_dict(orient="records"), "buffers": buffers, "sensitivity": sensitivity})
)
