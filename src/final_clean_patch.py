from pathlib import Path

html = Path("index.html").read_text()

replacements = [
    ('src="assets/images/melbourne_airshed.jpg" alt="Melbourne urban airshed and Yarra River basin"',
     'src="assets/images/melbourne_airshed.jpeg" alt="Melbourne urban airshed and Yarra River basin"'),
    ('src="assets/images/melbourne_airshed.jpg" alt="Atmospheric monitoring equipment"',
     'src="assets/images/aqm_station.jpeg" alt="Outdoor air quality monitoring station enclosure"'),
    ("Unplanned gap (&ge;6h missing)", "Unexplained gap (&ge;6h missing)"),
    ("unplanned blackouts", "unexplained gaps"),
    ("unplanned outages", "unexplained gaps"),
    ("Unplanned Gap %", "Unexplained Gap %"),
    ("Unplanned Gap (h)", "Unexplained Gap (h)"),
    ("u.unplanned_gap_hours", "u.unexplained_gap_hours"),
    ("individual sensors break down, undergo maintenance, or get switched off for the season",
     "hours can be missing due to maintenance, equipment faults, late commissioning, or archive omission"),
    ("across every criteria pollutant in 2025",
     "across all three audited pollutants (PM2.5, PM10, O3) in 2025"),
    ("Footscray failed the 75% uptime benchmark across every criteria pollutant in 2025",
     "Footscray recorded <75% annual completeness across all three audited pollutants (PM2.5, PM10, O3)"),
    ("Footscray PM2.5 logged a 300.5-day continuous gap (17.3% uptime; only 58 complete 24h days).",
     "Footscray PM2.5 had zero published rows from 1 Jan to 28 Oct 2025 (300.5 days; 17.3% annual completeness, consistent with late commissioning or archive omission), then achieved 98.1% completeness (1,518 / 1,547 hrs) from 28 Oct 13:00 to 31 Dec 23:00. Note: NO2, SO2, and CO were excluded."),
    ("75% represents an analytical data-completeness benchmark aligned with standard Australian air-quality reporting practice.",
     "75% represents an analyst-chosen annual completeness benchmark; stations with zero published rows for a pollutant in 2025 cannot be detected from the observations extract alone."),
    ("Validated 2026-07-13</td>",
     "Validated 2026-07-13 (DataVic listing updated 2026-08-19)</td>"),
    ("dispersion across inner industrial corridors and outer growth suburbs requires continuous multi-site particulate monitoring.</figcaption>",
     "dispersion across inner industrial corridors and outer growth suburbs requires continuous multi-site particulate monitoring. Photo: S. Mutongoza (CC BY 4.0).</figcaption>"),
    ("One sensor can fail for months while the station's weather mast continues reporting.</p>",
     "One sensor can have months of missing rows while the station's weather mast continues reporting. Photo: S. Mutongoza (CC BY 4.0).</p>"),
    ("5 of 6", "4 of 6"),
    ("<strong>1. Uptime &amp; Gap Taxonomy:</strong> Each station channel is evaluated against a complete 8,760-hour 2025 calendar spine. Because EPA Victoria's annual DataVic extract omits invalid/missing rows rather than storing NULLs, absent timestamps are classified into <em>seasonal switch-off</em> (winter O₃ equipment shutdowns, May-Sep), <em>announced maintenance</em>, or <em>unplanned outage</em>.",
     "<strong>1. Completeness &amp; Gap Taxonomy:</strong> Each station channel is evaluated against a complete 8,760-hour 2025 calendar spine. Because EPA Victoria's annual DataVic extract omits missing/unvalidated rows rather than storing NULLs, absent hours are audited as unexplained gaps. While EPA notes winter ozone switch-offs in parts of the network, our 2025 data for these sites shows no May-September winter pattern: 4 of 6 Greater Melbourne ozone sites reported in all 12 months of 2025, while Footscray began in late May and Mooroolbark stopped in March. Raw annual completeness (valid hours / 8,760) is therefore reported without seasonal denominator inflation. Historical maintenance notices were not archived in 2025, motivating our live snapshot workflow."),
    ('href="https://abs.gov.au"',
     'href="https://abs.gov.au/access-and-downloads/digital-boundary-files"'),
    ('href="https://abs.gov.au"',
     'href="https://abs.gov.au"'),
]

for old, new in replacements:
    html = html.replace(old, new)

forbidden = ["unplanned", "break down", "every criteria", "5 of 6", "seasonal switch-off (winter", "melbourne_airshed.jpg"]
found_bad = [term for term in forbidden if term.lower() in html.lower()]
if found_bad:
    raise SystemExit(f"ERROR: Still found old text in index.html: {found_bad}")

Path("index.html").write_text(html)
print("VERIFIED: 0 forbidden phrases remain in index.html!")
