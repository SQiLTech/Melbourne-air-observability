# Australia Air Quality Audit: Melbourne Sensor Observability

> **Live Interactive Audit & Survey Sheet:** [sqiltech.github.io/Melbourne-air-observability](https://sqiltech.github.io/Melbourne-air-observability/)

I wanted to know whether Melbourne's official air-quality map actually sees the neighbourhoods where people live and breathe, or if routine sensor blackouts leave entire corridors unmonitored during high-pollution weeks.

## Key Findings (2025 Validated Archive)
* **Channel-Specific Blackouts:** Auditing EPA Victoria's 2025 hourly record (`site × pollutant × hour`, 8,760 hours across 16 regulatory stations) shows **Footscray** achieved only **17.33% annual uptime on PM2.5** (1,518 valid hours), **68.40% on PM10**, and **62.03% adjusted uptime on O3**, failing the **75% data-availability benchmark** across all three criteria pollutants. **Box Hill** also missed the benchmark on PM2.5 (**73.03%**).
* **Population-Weighted Blindspots (EPSG:7855):** Excluding channels below 75% adjusted uptime leaves fast-growing outer corridors, including **Mickleham - Yuroke** (pop. 39,389; **24.15 km** from Macleod) and **Werribee - West** (pop. 32,943; **23.72 km** from Melton), far from a compliant PM2.5 monitor.
* **Interpolation Peak Smoothing:** IDW spatial reconstruction yields **34.0%-35.4% MAPE** on elevated PM2.5 hours (>= 5 ug/m3) at Footscray and Box Hill, and underestimates peak hourly PM2.5 by **17.87 ug/m3** (Brighton) and **9.69 ug/m3** (Melbourne CBD) during simulated 7-day peak blackouts.
* **Compound Heat + Ozone Hours:** Co-occurring >=90th-percentile O3 and Dry Bulb Temperature (`DBT`) hours reached **495 hours (6.02%)** at Alphington (`8,222` paired valid hours), whereas partial-year outages at Mooroolbark (`511` paired valid hours) skewed its 90th-percentile thresholds upward to `40.0 ppb` and `31.68 °C`.

## Architecture & Reproducibility
* **Spatial & Temporal Engine:** DuckDB + DuckDB Spatial (`ST_Transform` from `EPSG:7844` to GDA2020 / MGA Zone 55 `EPSG:7855`), verified via `pytest` against fixed Flinders Street Station and Footscray Station coordinates.
* **Three-Tier Gap Taxonomy:** Classifies missing hours into `seasonal_switch_off` (winter ozone shutdowns), `announced_maintenance`, and `unplanned_outage` so scheduled winter shutdowns are not penalised in uptime benchmarks.
* **Live Outage Notice Archiver:** `.github/workflows/epa_snapshot.yml` snapshots EPA notices every 3 hours with SHA-256 deduplication.
* **Provenance:** Full dataset licences, native coordinate systems, and SHA-256 checksums are documented in `/docs/DATA_CARD_*.md`.

## Related Work
* **Victorian Auditor-General's Office (VAGO, 2018):** *Improving Victoria's Air Quality* identified geographic gaps in EPA Victoria's metropolitan and regional monitoring network.
* **Melbourne-Sydney Exceedance Study (2025):** Highlighted limited temporal coverage and station count disparities between Melbourne and Sydney regulatory networks.
* **RMIT GISail / AURIN (2026):** *ISPRS International Journal of Geo-Information* study (write-up dated 30 March 2026) modelled 100 m warm-season population-weighted PM2.5 exposure across Melbourne for 2024-25 by fusing regulatory stations with low-cost sensors.

## Honest Limitations
* **Ambient Compliance Siting vs. Personal Exposure:** EPA stations are predominantly compliance monitors sited near major roadways and population centres; readings measure ambient neighbourhood air rather than individual respiratory exposure.
* **Cross-Bay Euclidean Distance Artifact:** Straight-line `EPSG:7855` distances connect Mornington Peninsula SA2s (such as **Point Nepean**, 43.70 km) across Port Phillip Bay to **Geelong South** rather than via land distance to **Dandenong**.
* **Notice Archive Availability:** I could not find a public historical archive of EPA Victoria's time-limited maintenance notices; live notice archiving starts once portal subscription credentials are active.
