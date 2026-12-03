import hashlib
from pathlib import Path

import openpyxl
import pyarrow as pa
import pyarrow.parquet as pq

RAW_DIR = Path("data/raw")
PROC_DIR = Path("data/processed")
PROC_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_epa_parquet() -> None:
    xlsx_path = RAW_DIR / "2025_All_sites_air_quality_hourly_avg_AIR-I-F-V-VH-O-S1-DB-M2-4-0.xlsx"
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)

    # 1. Extract Metadata (Instrument classes & methods)
    meta_ws = wb["Metadata"]
    meta_rows = []
    in_params = False
    for row in meta_ws.iter_rows(values_only=True):
        if row[0] == "parameter_method_name":
            in_params = True
            continue
        if in_params:
            if not row[0]:
                break
            meta_rows.append({
                "parameter_method_name": str(row[0]),
                "parameter_name": str(row[1]),
                "parameter_description": str(row[2]),
                "analysis_method_name": str(row[3]),
                "method_quality": str(row[4]),
                "unit_of_measure": str(row[5]),
            })

    meta_out = PROC_DIR / "epa_2025_metadata.parquet"
    pq.write_table(pa.Table.from_pylist(meta_rows), meta_out)
    print(f"Wrote {meta_out} ({len(meta_rows)} rows) | SHA-256: {sha256_file(meta_out)}")

    # 2. Stream AllData into Parquet in batches to keep memory low
    all_ws = wb["AllData"]
    rows_iter = all_ws.iter_rows(values_only=True)
    headers = [str(h) for h in next(rows_iter)]

    obs_out = PROC_DIR / "epa_2025_observations.parquet"
    writer = None
    batch = []
    total = 0

    for r in rows_iter:
        if r[0] is None:
            continue
        batch.append({
            "datetime_AEST": str(r[0]),
            "datetime_local": str(r[1]),
            "date_hour_start_utc_id": int(r[2]),
            "sample_point_id": int(r[3]),
            "location_id": int(r[4]),
            "location_name": str(r[5]),
            "latitude": float(r[6]),
            "longitude": float(r[7]),
            "value": float(r[8]) if r[8] is not None else None,
            "validation_flag": str(r[9]) if r[9] is not None else None,
            "parameter_name": str(r[10]),
            "parameter_method_name": str(r[11]),
        })
        if len(batch) >= 50000:
            tbl = pa.Table.from_pylist(batch)
            if writer is None:
                writer = pq.ParquetWriter(obs_out, tbl.schema)
            writer.write_table(tbl)
            total += len(batch)
            batch.clear()

    if batch:
        tbl = pa.Table.from_pylist(batch)
        if writer is None:
            writer = pq.ParquetWriter(obs_out, tbl.schema)
        writer.write_table(tbl)
        total += len(batch)

    if writer:
        writer.close()
    wb.close()
    print(f"Wrote {obs_out} ({total} rows) | SHA-256: {sha256_file(obs_out)}")


def build_abs_pop_parquet() -> None:
    xlsx_path = RAW_DIR / "32180DS0003_2001-25.xlsx"
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    ws = wb["Table 1"]
    rows_iter = list(ws.iter_rows(values_only=True))
    wb.close()

    year_row = rows_iter[4]
    idx_2025 = year_row.index(2025)

    pop_rows = []
    for r in rows_iter[6:]:
        sa2_code = r[8]
        if sa2_code is None or not str(sa2_code).strip().isdigit():
            continue
        erp_2025 = r[idx_2025]
        pop_rows.append({
            "sa2_code_2021": str(int(sa2_code)),
            "sa2_name_2021": str(r[9]),
            "gccsa_name_2021": str(r[3]),
            "erp_2025": int(erp_2025) if erp_2025 is not None else 0,
        })

    pop_out = PROC_DIR / "abs_sa2_pop_2025.parquet"
    pq.write_table(pa.Table.from_pylist(pop_rows), pop_out)
    print(f"Wrote {pop_out} ({len(pop_rows)} rows) | SHA-256: {sha256_file(pop_out)}")


if __name__ == "__main__":
    build_epa_parquet()
    build_abs_pop_parquet()
