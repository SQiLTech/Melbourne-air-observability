import json
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect("data/processed/melbourne_air.duckdb")
con.execute("INSTALL spatial; LOAD spatial;")

# 1. Recompute metro-only SA2 blindspots cleanly
con.execute("""
    CREATE OR REPLACE TABLE sa2_metro_blindspots AS
    WITH reliable AS (
        SELECT location_name, parameter_name, adjusted_uptime_pct,
               ST_Transform(ST_Point(longitude, latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true) AS geom
        FROM channel_uptime_summary
        WHERE meets_75pct_benchmark = TRUE
          AND parameter_name IN ('PM2.5', 'PM10', 'O3')
          AND location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
    ),
    pols AS (SELECT DISTINCT parameter_name FROM reliable)
    SELECT m.sa2_code, m.sa2_name, m.sa4_name, m.erp_2025, p.parameter_name,
           n.location_name AS nearest_reliable_station,
           ROUND(n.dist_m / 1000.0, 2) AS dist_to_station_km,
           ROUND(m.erp_2025 * (n.dist_m / 1000.0), 0) AS pop_weighted_blindspot_score
    FROM melbourne_sa2_projected m
    CROSS JOIN pols p
    CROSS JOIN LATERAL (
        SELECT r.location_name, ST_Distance(m.centroid_7855, r.geom) AS dist_m
        FROM reliable r WHERE r.parameter_name = p.parameter_name
        ORDER BY dist_m ASC LIMIT 1
    ) n;
""")

# 2. Full IDW vs Temporal Baseline metrics (MAE, RMSE, MBE, Elevated MAPE, r)
df = con.execute("""
    SELECT g.hour_aest, g.location_name, g.value,
           ST_X(ST_Transform(ST_Point(g.longitude, g.latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true)) AS x_m,
           ST_Y(ST_Transform(ST_Point(g.longitude, g.latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true)) AS y_m
    FROM availability_grid g
    WHERE g.parameter_name = 'PM2.5' AND g.gap_category = 'valid'
      AND g.location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
""").df()

coords = df[["location_name", "x_m", "y_m"]].drop_duplicates().set_index("location_name")
wide = df.pivot(index="hour_aest", columns="location_name", values="value")

def eval_idw(site: str):
    tx, ty = coords.loc[site, ["x_m", "y_m"]]
    donors = [s for s in wide.columns if s != site]
    dists = np.array([np.hypot(coords.loc[s, "x_m"] - tx, coords.loc[s, "y_m"] - ty) for s in donors])
    w = 1.0 / (dists ** 2.0)
    vals = wide[donors].to_numpy()
    wm = np.where(~np.isnan(vals), w[None, :], 0.0)
    pred = np.where(wm.sum(axis=1) > 0, np.nansum(vals * wm, axis=1) / wm.sum(axis=1), np.nan)
    both = pd.DataFrame({"y": wide[site], "yhat": pred}).dropna()
    elev = both[both["y"] >= 5.0]
    return {
        "site": site,
        "n_hours": int(len(both)),
        "mae": round(float(np.mean(np.abs(both["y"] - both["yhat"]))), 2),
        "rmse": round(float(np.sqrt(np.mean((both["y"] - both["yhat"]) ** 2))), 2),
        "mbe": round(float(np.mean(both["yhat"] - both["y"])), 2),
        "elevated_mape": round(float(np.mean(np.abs((elev["y"] - elev["yhat"]) / elev["y"])) * 100), 1),
        "r": round(float(both["y"].corr(both["yhat"])), 3),
    }

idw_eval = [eval_idw(s) for s in ["Footscray", "Box Hill", "Melbourne CBD", "Brighton", "Alphington", "Macleod", "Melton", "Dandenong"]]
print("=== FULL IDW EVALUATION TABLE ===")
for row in idw_eval:
    print(row)

# 3. Export simplified GeoJSON for Greater Melbourne SA2s (PM2.5 distance) for interactive map
geojson_rows = con.execute("""
    SELECT b.sa2_code, b.sa2_name, b.erp_2025, b.nearest_reliable_station, b.dist_to_station_km,
           ST_AsGeoJSON(ST_SimplifyPreserveTopology(g.geom, 0.002)) AS geom_json
    FROM sa2_metro_blindspots b
    JOIN ST_Read('data/raw/ASGS_2021_Main_Structure_GDA2020.gpkg', layer='SA2_2021_AUST_GDA2020') g
      ON b.sa2_code = g.SA2_CODE_2021
    WHERE b.parameter_name = 'PM2.5'
""").fetchall()

features = [{
    "type": "Feature",
    "properties": {"sa2": r[1], "pop": int(r[2]), "station": r[3], "km": float(r[4])},
    "geometry": json.loads(r[5]),
} for r in geojson_rows if r[5]]

ext = json.loads(Path("data/processed/audit_extensions.json").read_text())
base = json.loads(Path("data/processed/report_payload.json").read_text())
metro_blindspots = con.execute("SELECT * FROM sa2_metro_blindspots ORDER BY parameter_name, pop_weighted_blindspot_score DESC").df().to_dict(orient="records")

Path("data/processed/full_audit_payload.json").write_text(json.dumps({
    "uptime": ext["uptime"],
    "buffers": ext["buffers"],
    "sensitivity": ext["sensitivity"],
    "strips": base["strips"],
    "blindspots": metro_blindspots,
    "idw_eval": idw_eval,
    "sa2_geojson": {"type": "FeatureCollection", "features": features},
}))
con.close()
print("Saved full_audit_payload.json with", len(features), "SA2 polygons")
