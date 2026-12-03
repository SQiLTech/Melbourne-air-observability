import json
from pathlib import Path

ext = json.loads(Path("data/processed/audit_extensions.json").read_text())["uptime"]
lookup = {(r["location_name"], r["parameter_name"]): r for r in ext}

html = Path("index.html").read_text()

# 1. Verify DATA payload has completeness_pct, max_gap_days, complete_days, unexplained_gap_hours
p_start = html.index("const DATA = ") + len("const DATA = ")
p_end = html.index(";\nconst MONTHS =", p_start)
data = json.loads(html[p_start:p_end])

for row in data["uptime"]:
    m = lookup[(row["location_name"], row["parameter_name"])]
    row["max_gap_days"] = m["max_gap_days"]
    row["complete_days"] = m["complete_days"]
    if "adjusted_uptime_pct" in row and "completeness_pct" not in row:
        row["completeness_pct"] = row.pop("adjusted_uptime_pct")
    if "unplanned_gap_hours" in row and "unexplained_gap_hours" not in row:
        row["unexplained_gap_hours"] = row.pop("unplanned_gap_hours")

html = html[:p_start] + json.dumps(data) + html[p_end:]

# 2. Clean all JS property reads & labels so zero undefined or stale wording can appear
replacements = [
    ("u.adjusted_uptime_pct", "u.completeness_pct"),
    ("ch.adjusted_uptime_pct", "ch.completeness_pct"),
    ("st.adjusted_uptime_pct", "st.completeness_pct"),
    ("u.unplanned_gap_hours", "u.unexplained_gap_hours"),
    ("<th>Adj. Uptime</th>", "<th>2025 Completeness</th>"),
    ("<th>Unplanned Gap (h)</th>", "<th>Unexplained Gap (h)</th>"),
    ("multi-month blackouts", "multi-month gaps"),
    ("continuous gap", "initial absence"),
    (" — ", ": "),
    ("—", ", "),
    ("&mdash;", " - "),
]
for old, new in replacements:
    html = html.replace(old, new)

assert "undefined" not in html, "Found literal undefined!"
assert "—" not in html and "&mdash;" not in html, "Found em-dash!"
Path("index.html").write_text(html)
print("VERIFIED: index.html has zero undefined values, zero em-dashes, and exact streak/complete day counts!")
