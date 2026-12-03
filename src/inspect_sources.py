import hashlib
import sys
from pathlib import Path

import duckdb
import openpyxl

RAW_DIR = Path("data/raw")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_xlsx(path: Path) -> None:
    print(f"\n=== XLSX: {path.name} ===\nSHA-256: {sha256_file(path)}")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    print("Sheet names:", wb.sheetnames)
    for name in wb.sheetnames:
        print(f"\n--- Sheet: {name} (first 6 rows, first 12 cells) ---")
        for i, row in enumerate(wb[name].iter_rows(values_only=True)):
            print(f"Row {i}: {row[:12]}")
            if i >= 5:
                break
    wb.close()


def inspect_gpkg(path: Path, layers: list[str]) -> None:
    print(f"\n=== GPKG: {path.name} ===\nSHA-256: {sha256_file(path)}")
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    print("Metadata:", con.execute(f"SELECT * FROM ST_Read_Meta('{path}')").fetchall())
    for layer in layers:
        print(f"\n--- Layer: {layer} ---")
        desc = con.execute(
            f"DESCRIBE SELECT * FROM ST_Read('{path}', layer='{layer}')"
        ).fetchall()
        print("Columns:", [(c[0], c[1]) for c in desc])
        cols = [f'"{c[0]}"' for c in desc if "GEOMETRY" not in str(c[1]).upper()]
        sample = con.execute(
            f"SELECT {', '.join(cols)} FROM ST_Read('{path}', layer='{layer}') LIMIT 2"
        ).fetchall()
        print("Sample rows (no geometry):", sample)


if __name__ == "__main__":
    for f in sorted(RAW_DIR.glob("*.xlsx")):
        inspect_xlsx(f)
    for f in sorted(RAW_DIR.glob("*.gpkg")):
        inspect_gpkg(f, sys.argv[1:])
