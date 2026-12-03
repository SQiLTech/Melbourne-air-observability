INSTALL spatial;
LOAD spatial;

-- Project Greater Melbourne SA2 polygons (EPSG:7844 -> EPSG:7855) and join 2025 ERP
CREATE OR REPLACE TABLE melbourne_sa2_projected AS
SELECT
    g.SA2_CODE_2021 AS sa2_code,
    g.SA2_NAME_2021 AS sa2_name,
    g.SA4_NAME_2021 AS sa4_name,
    p.erp_2025,
    ST_Transform(g.geom, 'EPSG:7844', 'EPSG:7855', always_xy := true) AS geom_7855,
    ST_Centroid(ST_Transform(g.geom, 'EPSG:7844', 'EPSG:7855', always_xy := true)) AS centroid_7855
FROM ST_Read('data/raw/ASGS_2021_Main_Structure_GDA2020.gpkg', layer='SA2_2021_AUST_GDA2020') g
JOIN read_parquet('data/processed/abs_sa2_pop_2025.parquet') p
  ON g.SA2_CODE_2021 = p.sa2_code_2021
WHERE g.GCCSA_NAME_2021 = 'Greater Melbourne'
  AND p.erp_2025 > 0;

-- Nearest reliable (>=75% adjusted uptime) station per pollutant in metres (EPSG:7855)
CREATE OR REPLACE TABLE sa2_pollutant_blindspots AS
WITH reliable_stations AS (
    SELECT
        location_id,
        location_name,
        parameter_name,
        adjusted_uptime_pct,
        ST_Transform(ST_Point(longitude, latitude), 'EPSG:7844', 'EPSG:7855', always_xy := true) AS station_7855
    FROM channel_uptime_summary
    WHERE meets_75pct_benchmark = TRUE
      AND parameter_name IN ('PM2.5', 'PM10', 'O3')
),
target_pollutants AS (
    SELECT DISTINCT parameter_name FROM reliable_stations
)
SELECT
    m.sa2_code,
    m.sa2_name,
    m.sa4_name,
    m.erp_2025,
    tp.parameter_name,
    nearest.location_name AS nearest_reliable_station,
    nearest.adjusted_uptime_pct AS station_uptime_pct,
    ROUND(nearest.dist_m, 1) AS dist_to_station_m,
    ROUND(nearest.dist_m / 1000.0, 2) AS dist_to_station_km,
    ROUND(m.erp_2025 * (nearest.dist_m / 1000.0), 0) AS pop_weighted_blindspot_score
FROM melbourne_sa2_projected m
CROSS JOIN target_pollutants tp
CROSS JOIN LATERAL (
    SELECT
        r.location_name,
        r.adjusted_uptime_pct,
        ST_Distance(m.centroid_7855, r.station_7855) AS dist_m
    FROM reliable_stations r
    WHERE r.parameter_name = tp.parameter_name
    ORDER BY dist_m ASC
    LIMIT 1
) nearest;
