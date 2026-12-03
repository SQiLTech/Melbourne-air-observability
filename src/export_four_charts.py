import json
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect("data/processed/melbourne_air.duckdb", read_only=True)
con.execute("INSTALL spatial; LOAD spatial;")

# 1. Monthly completeness matrix (19 metro channels x 12 months)
monthly = con.execute("""
    SELECT
        location_name || ' · ' || parameter_name AS channel,
        location_name,
        parameter_name,
        EXTRACT(MONTH FROM hour_aest)::INT AS month_num,
        ROUND(100.0 * SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) /
              NULLIF(COUNT(*) - SUM(CASE WHEN gap_category = 'seasonal_switch_off' THEN 1 ELSE 0 END), 0), 1) AS adj_pct
    FROM availability_grid
    WHERE parameter_name IN ('PM2.5', 'PM10', 'O3')
      AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    GROUP BY 1, 2, 3, 4
    ORDER BY parameter_name, location_name, month_num
""").df().to_dict(orient="records")

# 2. Actual vs Predicted & Residuals for IDW (Footscray, Box Hill, Melbourne CBD, Brighton)
df_pm = con.execute("""
    SELECT g.hour_aest, g.location_name, g.value,
           ST_X(ST_Transform(ST_Point(g.longitude, g.latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true)) AS x_m,
           ST_Y(ST_Transform(ST_Point(g.longitude, g.latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true)) AS y_m
    FROM availability_grid g
    WHERE g.parameter_name = 'PM2.5' AND g.gap_category = 'valid'
      AND g.location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
""").df()

coords = df_pm[["location_name", "x_m", "y_m"]].drop_duplicates().set_index("location_name")
wide = df_pm.pivot(index="hour_aest", columns="location_name", values="value")

scatter_idw = {}
for target in ["Footscray", "Box Hill", "Melbourne CBD", "Brighton"]:
    tx, ty = coords.loc[target, ["x_m", "y_m"]]
    donors = [s for s in wide.columns if s != target]
    dists = np.array([np.hypot(coords.loc[s, "x_m"] - tx, coords.loc[s, "y_m"] - ty) for s in donors])
    w = 1.0 / (dists ** 2.0)
    vals = wide[donors].to_numpy()
    wm = np.where(~np.isnan(vals), w[None, :], 0.0)
    pred = np.where(wm.sum(axis=1) > 0, np.nansum(vals * wm, axis=1) / wm.sum(axis=1), np.nan)
    both = pd.DataFrame({"y": wide[target], "yhat": pred}).dropna()
    both["err"] = both["yhat"] - both["y"]
    # Sample 450 points deterministically for crisp fast SVG rendering + compute exact histogram bins
    samp = both.sample(n=min(450, len(both)), random_state=42)
    counts, edges = np.histogram(both["err"].clip(-20, 20), bins=24, range=(-20, 20))
    scatter_idw[target] = {
        "points": [{"x": round(float(r.y), 2), "y": round(float(r.yhat), 2)} for r in samp.itertuples()],
        "hist_counts": [int(c) for c in counts],
        "hist_edges": [round(float(e), 2) for e in edges],
        "mbe": round(float(both["err"].mean()), 2),
        "mae": round(float(both["err"].abs().mean()), 2),
        "rmse": round(float(np.sqrt((both["err"] ** 2).mean())), 2),
    }

# 3. Temperature (DBT) vs Ozone (O3) scatter (Alphington vs Mooroolbark)
o3_temp = {}
for site in ["Alphington", "Mooroolbark"]:
    sub = con.execute(f"""
        SELECT o3.value AS o3, dbt.value AS temp
        FROM availability_grid o3
        JOIN availability_grid dbt ON o3.location_id = dbt.location_id AND o3.hour_aest = dbt.hour_aest
        WHERE o3.location_name = '{site}' AND o3.parameter_name = 'O3' AND dbt.parameter_name = 'DBT'
          AND o3.gap_category = 'valid' AND dbt.gap_category = 'valid'
    """).df()
    o3_p90 = float(sub["o3"].quantile(0.90))
    t_p90 = float(sub["temp"].quantile(0.90))
    samp = sub.sample(n=min(550, len(sub)), random_state=42)
    o3_temp[site] = {
        "n_paired": int(len(sub)),
        "o3_p90": round(o3_p90, 2),
        "temp_p90": round(t_p90, 2),
        "joint_hrs": int(((sub["o3"] >= o3_p90) & (sub["temp"] >= t_p90)).sum()),
        "points": [{"t": round(float(r.temp), 1), "o3": round(float(r.o3), 1)} for r in samp.itertuples()],
    }

base = json.loads(Path("data/processed/full_audit_payload.json").read_text())
base["monthly"] = monthly
base["scatter_idw"] = scatter_idw
base["o3_temp"] = o3_temp
Path("data/processed/full_audit_payload.json").write_text(json.dumps(base))
con.close()
print("Updated full_audit_payload.json with monthly matrix, IDW scatter/histograms, and O3-Temp joint scatter!")
