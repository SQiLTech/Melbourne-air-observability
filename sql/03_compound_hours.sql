-- Descriptive co-occurring elevated O3 + Dry Bulb Temperature (DBT) hours per station
CREATE OR REPLACE TABLE compound_o3_heat_summary AS
WITH paired AS (
    SELECT
        o3.location_id,
        o3.location_name,
        o3.hour_aest,
        o3.value AS o3_ppb,
        dbt.value AS temp_c
    FROM availability_grid o3
    JOIN availability_grid dbt
      ON o3.location_id = dbt.location_id
     AND o3.hour_aest = dbt.hour_aest
    WHERE o3.parameter_name = 'O3'
      AND dbt.parameter_name = 'DBT'
      AND o3.gap_category = 'valid'
      AND dbt.gap_category = 'valid'
),
thresholds AS (
    SELECT
        location_id,
        QUANTILE_CONT(o3_ppb, 0.90) AS o3_p90,
        QUANTILE_CONT(temp_c, 0.90) AS temp_p90
    FROM paired
    GROUP BY 1
)
SELECT
    p.location_name,
    COUNT(*) AS paired_valid_hours,
    ROUND(MAX(t.o3_p90), 2) AS o3_90th_ppb,
    ROUND(MAX(t.temp_p90), 2) AS temp_90th_c,
    SUM(CASE WHEN p.o3_ppb >= t.o3_p90 AND p.temp_c >= t.temp_p90 THEN 1 ELSE 0 END) AS compound_p90_hours,
    ROUND(100.0 * SUM(CASE WHEN p.o3_ppb >= t.o3_p90 AND p.temp_c >= t.temp_p90 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compound_pct
FROM paired p
JOIN thresholds t ON p.location_id = t.location_id
GROUP BY 1
ORDER BY compound_p90_hours DESC;
