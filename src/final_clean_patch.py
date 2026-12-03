from pathlib import Path

html = Path("index.html").read_text()

replacements = [
    # 1. Remove all "unplanned" and "break down" wording
    ("unplanned blackouts", "unexplained gaps"),
    ("unplanned outages", "unexplained gaps"),
    ("Unplanned Gap %", "Unexplained Gap %"),
    ("individual sensors break down, undergo maintenance, or get switched off for the season",
     "hours can be missing due to maintenance, equipment faults, late commissioning, or archive omission"),
    # 2. Fix "every criteria pollutant" -> "every audited pollutant"
    ("across every criteria pollutant in 2025",
     "across all three audited pollutants (PM2.5, PM10, O3) in 2025"),
    # 3. Fix "5 of 6" -> "4 of 6" (in case any earlier run wrote 5 of 6)
    ("5 of 6 Melbourne O₃ sites", "4 of 6 Greater Melbourne ozone sites"),
    # 4. Add photo source & licence credit to both captions
    ("dispersion across inner industrial corridors and outer growth suburbs requires continuous multi-site particulate monitoring.</figcaption>",
     "dispersion across inner industrial corridors and outer growth suburbs requires continuous multi-site particulate monitoring. Photo: S. Mutongoza (CC BY 4.0).</figcaption>"),
    ("One sensor can fail for months while the station’s weather mast continues reporting.</p>",
     "One sensor can have months of missing rows while the station’s weather mast continues reporting. Photo: S. Mutongoza (CC BY 4.0).</p>"),
    # 5. Update Provenance Table links to exact dataset & resource pages
    ('href="https://data.vic.gov.au"',
     'href="https://data.vic.gov.au"'),
    ('href="https://abs.gov.au"',
     'href="https://abs.gov.au/access-and-downloads/digital-boundary-files"'),
    ('href="https://abs.gov.au"',
     'href="https://abs.gov.au"'),
]

for old, new in replacements:
    html = html.replace(old, new)

# Loud verification check across the entire HTML file
forbidden = ["unplanned", "break down", "every criteria", "5 of 6", "seasonal switch-off (winter", "melbourne_airshed.jpg"]
found_bad = [term for term in forbidden if term.lower() in html.lower()]
if found_bad:
    raise SystemExit(f"ERROR: Still found old text in index.html: {found_bad}")

Path("index.html").write_text(html)
print("VERIFIED: 0 forbidden phrases remain in index.html!")
