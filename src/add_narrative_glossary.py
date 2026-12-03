from pathlib import Path

html = Path("index.html").read_text()

# 1. Plain-English overview right below the header
overview_block = """
  <section class="card" style="background:#FAFBFB;border-left:4px solid #0E1F2F;">
    <h2 style="font-size:1.15rem;">What This Research Is About (In Plain English)</h2>
    <p style="margin:0.4rem 0 0.7rem;">
      When people check an air-quality map during bushfire smoke, high-pollen days, or summer heatwaves, they assume the nearest government monitoring station is actively measuring the air they breathe. In reality, air-monitoring stations are complex physical machines, individual sensors break down, undergo maintenance, or get switched off for the season while the rest of the station stays online.
    </p>
    <p style="margin:0;">
      Instead of just plotting pollution levels, this audit tests <strong>how trustworthy Melbourne's official monitoring network actually is</strong>. By checking every hour of 2025 across every individual pollutant sensor, measuring how far Melbourne's 5.44 million residents live from a reliable monitor, and testing whether mathematical gap-filling (spatial interpolation) can accurately guess missing readings during pollution spikes, this study maps the exact blindspots where official data goes silent.
    </p>
  </section>
"""

# 2. Comprehensive Glossary + APA 7th References inside Tab 04
glossary_and_refs = """
    <section class="card">
      <h2>Plain-English Glossary of Abbreviations &amp; Terms</h2>
      <p class="subtitle">Every technical acronym and statistical metric used across this audit, explained simply.</p>
      <table>
        <thead><tr><th style="width:18%;">Term</th><th>Plain-English Meaning</th></tr></thead>
        <tbody>
          <tr><td class="mono">PM2.5 &amp; PM10</td><td><strong>Fine &amp; Coarse Particulate Matter:</strong> Tiny airborne particles (&le;2.5 and &le;10 micrometres wide, smaller than a human hair) from smoke, vehicle exhaust, and dust that penetrate deep into the lungs.</td></tr>
          <tr><td class="mono">O3</td><td><strong>Ground-Level Ozone:</strong> An invisible irritant gas formed when sunlight reacts with traffic and industrial emissions on warm days.</td></tr>
          <tr><td class="mono">DBT</td><td><strong>Dry Bulb Temperature:</strong> Standard ambient air temperature measured in degrees Celsius (&deg;C), shaded from direct sunlight and moisture.</td></tr>
          <tr><td class="mono">SA2</td><td><strong>Statistical Area Level 2:</strong> Official Australian Bureau of Statistics suburb-sized geographic boundaries (roughly 3,000-25,000 residents each) used to map communities.</td></tr>
          <tr><td class="mono">ERP</td><td><strong>Estimated Resident Population:</strong> The official ABS count of people living in an area as at 30 June 2025.</td></tr>
          <tr><td class="mono">ASGS Ed. 3</td><td><strong>Australian Statistical Geography Standard (Edition 3):</strong> Australia's official geographic boundary framework covering July 2021 to June 2026.</td></tr>
          <tr><td class="mono">GDA2020 / EPSG:7855</td><td><strong>Geocentric Datum of Australia 2020 (MGA Zone 55):</strong> A flat, metric map projection for Victoria so distances between suburbs and sensors are measured accurately in metres rather than curved map degrees.</td></tr>
          <tr><td class="mono">IDW</td><td><strong>Inverse Distance Weighting:</strong> A gap-filling method that estimates pollution at an offline station by averaging nearby stations, giving closer stations heavier weight.</td></tr>
          <tr><td class="mono">MAE &amp; RMSE</td><td><strong>Mean Absolute Error &amp; Root Mean Square Error:</strong> Average prediction error in &mu;g/m&sup3;. RMSE penalises large misses during severe pollution spikes more heavily than MAE.</td></tr>
          <tr><td class="mono">MBE</td><td><strong>Mean Bias Error:</strong> Shows whether estimates systematically underpredict (negative) or overpredict (positive) true pollution levels.</td></tr>
          <tr><td class="mono">MAPE</td><td><strong>Mean Absolute Percentage Error:</strong> Average percentage gap between estimated and actual readings during elevated pollution hours (&ge;5 &mu;g/m&sup3;).</td></tr>
          <tr><td class="mono">BAM &amp; TEOM</td><td><strong>Beta Attenuation Monitor &amp; Tapered Element Oscillating Microbalance:</strong> Regulatory-grade instruments EPA Victoria uses to measure PM2.5 and PM10 continuously.</td></tr>
          <tr><td class="mono">CC BY 4.0 &amp; SHA-256</td><td><strong>Creative Commons Attribution 4.0 &amp; Cryptographic Hash:</strong> Open-data licence allowing free reuse with credit, paired with a 64-character digital fingerprint verifying the raw files were never altered.</td></tr>
        </tbody>
      </table>
    </section>

    <section class="card">
      <h2>Data Sources &amp; Academic References (APA 7th)</h2>
      <ul style="padding-left:1.2rem;margin:0.5rem 0 0;font-size:0.9rem;line-height:1.65;">
        <li>Australian Bureau of Statistics. (2021, July 20). <em>Australian Statistical Geography Standard (ASGS): Volume 1 - Main Structure and Greater Capital City Statistical Areas, Edition 3</em> [GeoPackage, GDA2020]. https://abs.gov.au</li>
        <li>Australian Bureau of Statistics. (2026, March 31). <em>Regional population, 2024-25 financial year</em> (Cat. No. 3218.0, Table 1: Estimated resident population, Statistical Areas Level 2). https://abs.gov.au</li>
        <li>Environment Protection Authority Victoria. (2026, July 13). <em>EPA Air Watch all sites air quality hourly averages - Yearly (2025 validated dataset)</em> [Data set]. DataVic. https://data.vic.gov.au</li>
        <li>RMIT University GISail Group &amp; Australian Urban Research Infrastructure Network. (2026, March 30). <em>High-resolution 100 m population-weighted PM2.5 exposure modelling across Greater Melbourne (2024-25 warm season)</em> [<em>ISPRS International Journal of Geo-Information</em>].</li>
        <li>Victorian Auditor-General's Office. (2018). <em>Improving Victoria's air quality</em> (Independent assurance report to Parliament). https://audit.vic.gov.au</li>
      </ul>
    </section>
"""

html = html.replace('  <nav class="tabs">', overview_block + '\n  <nav class="tabs">')
html = html.replace('  </div>\n</div>\n\n<script>', glossary_and_refs + '\n  </div>\n</div>\n\n<script>')
Path("index.html").write_text(html)
print("Added plain-English overview, full glossary, and APA 7th citations to index.html!")
