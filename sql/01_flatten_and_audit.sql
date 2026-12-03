-- 1. Build complete 2025 hourly spine (8,760 hours)
CREATE OR REPLACE TABLE hourly_spine AS
SELECT
    ts AS hour_aest
FROM generate_series(
    TIMESTAMP '2025-01-01 00:00:00',
    TIMESTAMP '2025-12-31 23:00:00',
    INTERVAL '1 hour'
) AS t(ts);

-- 2. Station x Parameter inventory with instrument metadata
CREATE OR REPLACE TABLE station_channels AS
SELECT DISTINCT
    o.location_id,
    o.location_name,
    o.latitude,
    o.longitude,
    o.parameter_name,
    o.parameter_method_name,
    m.analysis_method_name,
    m.method_quality,
    m.unit_of_measure
FROM read_parquet('data/processed/epa_2025_observations.parquet') o
LEFT JOIN read_parquet('data/processed/epa_2025_metadata.parquet') m
  ON o.parameter_method_name = m.parameter_method_name;

-- 3. Complete site x pollutant x hour availability grid with 3-tier gap taxonomy
CREATE OR REPLACE TABLE availability_grid AS
WITH raw_obs AS (
    SELECT
        CAST(datetime_AEST AS TIMESTAMP) AS hour_aest,
        location_id,
        parameter_name,
        AVG(value) AS value,
        MAX(validation_flag) AS validation_flag
    FROM read_parquet('data/processed/epa_2025_observations.parquet')
    GROUP BY 1, 2, 3
)
SELECT
    c.location_id,
    c.location_name,
    c.latitude,
    c.longitude,
    c.parameter_name,
    c.analysis_method_name,
    s.hour_aest,
    r.value,
    r.validation_flag,
    CASE
        WHEN r.value IS NOT NULL AND r.validation_flag = 'Y' THEN 'valid'
        -- Seasonal switch-off: EPA switches off summer O3 equipment in parts of metro Melbourne in winter (May-Sep)
        WHEN c.parameter_name = 'O3' AND EXTRACT(MONTH FROM s.hour_aest) BETWEEN 5 AND 9 THEN 'seasonal_switch_off'
        -- Announced maintenance hook (to be enriched by live EPA notices archive once active)
        ELSE 'unplanned_outage'
    END AS gap_category
FROM station_channels c
CROSS JOIN hourly_spine s
LEFT JOIN raw_obs r
  ON c.location_id = r.location_id
 AND c.parameter_name = r.parameter_name
 AND s.hour_aest = r.hour_aest;

-- 4. Channel availability summary vs. 75% benchmark
CREATE OR REPLACE TABLE channel_uptime_summary AS
SELECT
    location_id,
    location_name,
    latitude,
    longitude,
    parameter_name,
    analysis_method_name,
    COUNT(*) AS total_hours,
    SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) AS valid_hours,
    SUM(CASE WHEN gap_category = 'seasonal_switch_off' THEN 1 ELSE 0 END) AS seasonal_off_hours,
    SUM(CASE WHEN gap_category = 'unplanned_outage' THEN 1 ELSE 0 END) AS unplanned_gap_hours,
    ROUND(100.0 * SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) / COUNT(*), 2) AS raw_uptime_pct,
    ROUND(
        100.0 * SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) /
        NULLIF(COUNT(*) - SUM(CASE WHEN gap_category = 'seasonal_switch_off' THEN 1 ELSE 0 END), 0),
        2
    ) AS adjusted_uptime_pct,
    CASE
        WHEN (100.0 * SUM(CASE WHEN gap_category = 'valid' THEN 1 ELSE 0 END) /
              NULLIF(COUNT(*) - SUM(CASE WHEN gap_category = 'seasonal_switch_off' THEN 1 ELSE 0 END), 0)) >= 75.0
        THEN TRUE ELSE FALSE
    END AS meets_75pct_benchmark
FROM availability_grid
GROUP BY 1, 2, 3, 4, 5, 6;
