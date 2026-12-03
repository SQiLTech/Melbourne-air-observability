import json
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect("data/processed/melbourne_air.duckdb")
con.execute("INSTALL spatial; LOAD spatial;")

# 1. Channel reliability + longest consecutive outage + complete days
uptime = con.execute("""
    WITH ordered AS (
        SELECT
            location_name, parameter_name, hour_aest, gap_category,
            DATE_TRUNC('day', hour_aest) AS day_dt,
            CASE WHEN gap_category = 'unplanned_outage' THEN 1 ELSE 0 END AS is_gap,
            ROW_NUMBER() OVER (PARTITION BY location_name, parameter_name ORDER BY hour_aest)
              - ROW_NUMBER() OVER (PARTITION BY location_name, parameter_name, gap_category ORDER BY hour_aest) AS grp
        FROM availability_grid
        WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
          AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    ),
    streaks AS (
        SELECT location_name, parameter_name, MAX(COUNT(*)) OVER (PARTITION BY location_name, parameter_name) AS max_gap_streak_hrs
        FROM ordered
        WHERE gap_category = 'unplanned_outage'
        GROUP BY location_name, parameter_name, grp
    ),
    daily_complete AS (
        SELECT location_name, parameter_name,
               SUM(CASE WHEN valid_h = 24 THEN 1 ELSE 0 END) AS complete_24h_days
        FROM (
            SELECT location_name, parameter_name, DATE_TRUNC('day', hour_aest) AS d,
                   SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) AS valid_h
            FROM availability_grid
            WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
              AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
            GROUP BY 1, 2, 3
        )
        GROUP BY 1, 2
    )
    SELECT
        u.location_name, u.parameter_name, u.analysis_method_name,
        u.valid_hours, u.seasonal_off_hours, u.unplanned_gap_hours,
        u.raw_uptime_pct, u.adjusted_uptime_pct, u.meets_75pct_benchmark,
        COALESCE(s.max_gap_streak_hrs, 0) AS max_gap_streak_hrs,
        ROUND(COALESCE(s.max_gap_streak_hrs, 0) / 24.0, 1) AS max_gap_streak_days,
        COALESCE(dc.complete_24h_days, 0) AS complete_24h_days
    FROM channel_uptime_summary u
    LEFT JOIN streaks s ON u.location_name = s.location_name AND u.parameter_name = s.parameter_name
    LEFT JOIN daily_complete dc ON u.location_name = dc.location_name AND u.parameter_name = dc.parameter_name
    WHERE u.parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND u.location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    ORDER BY u.parameter_name, u.adjusted_uptime_pct ASC
""").df()

print("=== UPGRADED CHANNEL UPTIME & STREAKS ===")
print(uptime[["location_name", "parameter_name", "adjusted_uptime_pct", "max_gap_streak_days", "complete_24h_days"]].to_string(index=False))
