import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect("data/processed/melbourne_air.duckdb")
con.execute("INSTALL spatial; LOAD spatial;")

# Load valid 2025 PM2.5 readings + projected EPSG:7855 station coordinates
df = con.execute("""
    SELECT
        g.hour_aest,
        g.location_id,
        g.location_name,
        g.value,
        ST_X(ST_Transform(ST_Point(g.longitude, g.latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true)) AS x_m,
        ST_Y(ST_Transform(ST_Point(g.longitude, g.latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true)) AS y_m
    FROM availability_grid g
    WHERE g.parameter_name = 'PM2.5'
      AND g.gap_category = 'valid'
      AND g.location_name NOT IN ('Traralgon', 'Morwell South', 'Morwell East', 'Geelong South')
""").df()

coords = df[["location_name", "x_m", "y_m"]].drop_duplicates().set_index("location_name")
wide = df.pivot(index="hour_aest", columns="location_name", values="value")


def idw_predict(target_site: str, power: float = 2.0) -> pd.Series:
    tx, ty = coords.loc[target_site, ["x_m", "y_m"]]
    donors = [s for s in wide.columns if s != target_site]
    dists = np.array([
        np.hypot(coords.loc[s, "x_m"] - tx, coords.loc[s, "y_m"] - ty)
        for s in donors
    ])
    weights = 1.0 / (dists ** power)

    vals = wide[donors].to_numpy()
    valid_mask = ~np.isnan(vals)
    w_matrix = np.where(valid_mask, weights[None, :], 0.0)
    w_sum = w_matrix.sum(axis=1)
    pred = np.where(w_sum > 0, np.nansum(vals * w_matrix, axis=1) / w_sum, np.nan)
    return pd.Series(pred, index=wide.index)


print("=== A. REAL-GAP STATION RECONSTRUCTION BENCHMARK (FOOTSCRAY & BOX HILL) ===")
for site in ["Footscray", "Box Hill"]:
    actual = wide[site].dropna()
    pred = idw_predict(site).loc[actual.index]
    both = pd.DataFrame({"actual": actual, "pred": pred}).dropna()
    mae = np.mean(np.abs(both["actual"] - both["pred"]))
    # Guard MAPE against near-zero background concentrations (< 2.0 ug/m3)
    elevated = both[both["actual"] >= 5.0]
    mape_elev = np.mean(np.abs((elevated["actual"] - elevated["pred"]) / elevated["actual"])) * 100
    print(f"{site:14s} | Valid n={len(both):4d} hrs | Overall MAE={mae:.2f} ug/m3 | Elevated (>=5 ug/m3) MAPE={mape_elev:.1f}%")

print("\n=== B. CONTROLLED 7-DAY (168-HR) PEAK-WEEK BLACKOUT SIMULATION ===")
for site in ["Melbourne CBD", "Macleod", "Brighton", "Alphington"]:
    actual = wide[site].dropna()
    pred = idw_predict(site).loc[actual.index]
    both = pd.DataFrame({"actual": actual, "pred": pred}).dropna()
    # Find the worst 168-hour rolling pollution window for this station
    rolling_mean = both["actual"].rolling(168).mean()
    end_ts = rolling_mean.idxmax()
    start_ts = end_ts - pd.Timedelta(hours=167)
    window = both.loc[start_ts:end_ts]
    mae = np.mean(np.abs(window["actual"] - window["pred"]))
    peak_err = window["actual"].max() - window["pred"].max()
    print(f"{site:14s} | Peak 7d starting {str(start_ts)[:10]} | MAE={mae:.2f} ug/m3 | Max-hour underestimation={peak_err:+.2f} ug/m3")
