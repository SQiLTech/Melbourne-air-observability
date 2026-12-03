import duckdb


def test_flinders_to_footscray_distance_epsg7855():
    """Asserts metric distance in EPSG:7855 between Flinders St and Footscray stations is ~5.9-6.1 km."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    dist_m = con.execute("""
        SELECT ST_Distance(
            ST_Transform(ST_Point(144.9671, -37.8183), 'EPSG:7844', 'EPSG:7855', always_xy := true),
            ST_Transform(ST_Point(144.9028, -37.8011), 'EPSG:7844', 'EPSG:7855', always_xy := true)
        )
    """).fetchone()[0]
    assert 5500.0 <= dist_m <= 6500.0, f"Unexpected distance: {dist_m} m (check axis order)"


def test_greater_melbourne_sa2_population_join():
    """Ensures Greater Melbourne SA2 boundaries join cleanly to 2025 ERP population without missing rows."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    unmatched = con.execute("""
        SELECT COUNT(*)
        FROM ST_Read('data/raw/ASGS_2021_Main_Structure_GDA2020.gpkg', layer='SA2_2021_AUST_GDA2020') g
        LEFT JOIN read_parquet('data/processed/abs_sa2_pop_2025.parquet') p
          ON g.SA2_CODE_2021 = p.sa2_code_2021
        WHERE g.GCCSA_NAME_2021 = 'Greater Melbourne'
          AND p.sa2_code_2021 IS NULL
    """).fetchone()[0]
    assert unmatched == 0, f"Found {unmatched} unmatched Greater Melbourne SA2 polygons"
