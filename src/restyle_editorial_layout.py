import re
from pathlib import Path

html = Path("index.html").read_text()

# 1. Remove all pulsing pink dots
html = re.sub(r'<span class="live-dot"></span>', '', html)

# 2. Extract existing panels (t1, t2, t3, t4) and the plain-English overview card
overview_match = re.search(r'(<section class="card" style="background:#FAFBFB[^>]*>.*?</section>)', html, re.S)
overview_html = overview_match.group(1) if overview_match else ""

t1 = re.search(r'<div id="t1"[^>]*>(.*?)</div>\s*<div id="t2"', html, re.S).group(1)
t2 = re.search(r'<div id="t2"[^>]*>(.*?)</div>\s*<div id="t3"', html, re.S).group(1)
t3 = re.search(r'<div id="t3"[^>]*>(.*?)</div>\s*<div id="t4"', html, re.S).group(1)
t4 = re.search(r'<div id="t4"[^>]*>(.*?)</div>\s*</div>\s*<script>', html, re.S).group(1)

# Extract all <script> blocks at the bottom
scripts = "\n".join(re.findall(r'<script>.*?</script>', html, re.S))

new_page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>What Melbourne’s Air-Quality Network Cannot See — 2025 Audit</title>
<link href="https://googleapis.com" rel="stylesheet">
<style>
  :root {{ --bg: #F4F6F5; --surface: #FFFFFF; --ink: #0E1F2F; --muted: #4A5E6D; --rule: #D5DFDA; --magenta: #D90368; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', -apple-system, sans-serif; line-height: 1.6; }}
  .shell {{ display: grid; grid-template-columns: 330px 1fr; min-height: 100vh; max-width: 1440px; margin: 0 auto; }}
  aside.rail {{
    position: sticky; top: 0; height: 100vh; overflow-y: auto;
    background: #FFFFFF; border-right: 1px solid var(--rule);
    padding: 2rem 1.6rem; display: flex; flex-direction: column; justify-content: space-between;
  }}
  .kicker {{ font-family: 'Space Mono', monospace; font-size: 0.72rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }}
  h1 {{ font-family: 'Fraunces', Georgia, serif; font-size: 1.75rem; line-height: 1.18; margin: 0.5rem 0 0.75rem; letter-spacing: -0.015em; }}
  .rail-desc {{ font-size: 0.86rem; color: var(--muted); margin: 0 0 1.4rem; }}
  .nav-stack {{ display: flex; flex-direction: column; gap: 0.35rem; margin-bottom: 1.5rem; }}
  .tab {{
    text-align: left; font-family: 'Space Mono', monospace; font-size: 0.78rem;
    padding: 0.58rem 0.8rem; border: 1px solid transparent; background: transparent;
    color: var(--ink); cursor: pointer; border-radius: 3px; transition: all 0.16s ease;
  }}
  .tab:hover {{ background: #F1F5F9; transform: translateX(3px); }}
  .tab.active {{ background: var(--ink); color: #FFFFFF; font-weight: 700; }}
  .kpi-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.55rem; border-top: 1px solid var(--rule); padding-top: 1.1rem; }}
  .kpi-box {{ background: #F8FAFC; border: 1px solid var(--rule); padding: 0.6rem 0.7rem; transition: transform 0.2s ease; }}
  .kpi-box:hover {{ transform: translateY(-2px); border-color: var(--ink); }}
  .kpi-num {{ font-family: 'Space Mono', monospace; font-size: 1.15rem; font-weight: 700; color: var(--ink); }}
  .kpi-num.alert {{ color: var(--magenta); }}
  .kpi-cap {{ font-size: 0.7rem; color: var(--muted); line-height: 1.3; margin-top: 0.15rem; }}
  main.canvas {{ padding: 2.2rem 2.5rem 4rem; min-width: 0; }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; animation: fadeSlide 0.28s ease-out; }}
  @keyframes fadeSlide {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  .card {{ background: var(--surface); border: 1px solid var(--rule); padding: 1.6rem 1.85rem; margin-bottom: 1.6rem; transition: box-shadow 0.2s ease; }}
  .card:hover {{ box-shadow: 0 8px 24px rgba(14,31,47,0.05); }}
  h2 {{ font-family: 'Fraunces', Georgia, serif; font-size: 1.35rem; margin: 0 0 0.35rem; letter-spacing: -0.01em; }}
  .subtitle {{ font-size: 0.9rem; color: var(--muted); margin: 0 0 1rem; }}
  .controls, .search-bar {{ display: flex; gap: 0.45rem; flex-wrap: wrap; margin-bottom: 0.9rem; align-items: center; }}
  .btn {{ font-family: 'Space Mono', monospace; font-size: 0.76rem; padding: 0.34rem 0.72rem; border: 1px solid var(--ink); background: var(--surface); color: var(--ink); cursor: pointer; transition: all 0.15s ease; }}
  .btn:hover {{ transform: translateY(-1px); box-shadow: 0 3px 8px rgba(14,31,47,0.1); }}
  .btn.active {{ background: var(--ink); color: #FFFFFF; }}
  .search-input {{ font-family: 'Space Mono', monospace; font-size: 0.78rem; padding: 0.36rem 0.7rem; border: 1px solid var(--ink); background: #FFFFFF; color: var(--ink); width: 240px; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; }}
  .grid-map {{ display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 1.5rem; }}
  .source {{ font-family: 'Space Mono', monospace; font-size: 0.73rem; color: var(--muted); margin-top: 0.8rem; border-top: 1px solid #EEF2F0; padding-top: 0.55rem; }}
  .pop-bar {{ display: flex; height: 28px; width: 100%; border: 1px solid var(--ink); margin: 0.75rem 0 1rem; font-family: 'Space Mono', monospace; font-size: 0.74rem; }}
  .pop-seg {{ display: flex; align-items: center; justify-content: center; overflow: hidden; white-space: nowrap; }}
  .slider-box {{ background: #F8FAFC; border: 1px solid var(--rule); padding: 0.75rem 1rem; margin-bottom: 1rem; display: flex; align-items: center; gap: 1rem; flex-wrap: wrap; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; margin-top: 0.5rem; }}
  th, td {{ text-align: left; padding: 0.52rem 0.65rem; border-bottom: 1px solid #E2E8F0; }}
  th {{ font-family: 'Space Mono', monospace; font-size: 0.74rem; color: var(--muted); background: #F8FAFC; }}
  .mono {{ font-family: 'Space Mono', monospace; }}
  #hover-hud {{ position: fixed; pointer-events: none; z-index: 9999; background: #0E1F2F; color: #FFFFFF; font-family: 'Space Mono', monospace; font-size: 0.74rem; padding: 0.45rem 0.7rem; border-radius: 3px; box-shadow: 0 6px 18px rgba(14,31,47,0.22); opacity: 0; transition: opacity 0.1s ease; max-width: 290px; line-height: 1.4; }}
  .sa2-poly {{ transition: fill 0.15s ease, fill-opacity 0.15s ease; cursor: pointer; }}
  .sa2-poly:hover {{ fill: #94A3B8 !important; fill-opacity: 0.75 !important; }}
  svg circle {{ transition: r 0.15s ease, stroke-width 0.15s ease; }}
  svg circle:hover {{ r: 5.5; stroke: #0E1F2F; stroke-width: 1.5; cursor: crosshair; }}
  @media (max-width: 980px) {{
    .shell {{ grid-template-columns: 1fr; }}
    aside.rail {{ position: static; height: auto; border-right: none; border-bottom: 1px solid var(--rule); }}
    .grid-2, .grid-map {{ grid-template-columns: 1fr; }}
  }}
</style></head>
<body>
<div id="hover-hud"></div>
<div class="shell">
  <aside class="rail">
    <div>
      <div class="kicker">Greater Melbourne · 2025 Audit</div>
      <h1>What Melbourne’s Air-Quality Network Cannot See</h1>
      <p class="rail-desc">An hourly observability, spatial coverage, and outage-bias audit of EPA Victoria’s 2025 monitoring network.</p>
      <nav class="nav-stack">
        <button class="tab active" data-tab="t0">00 · Research Overview</button>
        <button class="tab" data-tab="t1">01 · Network Reliability</button>
        <button class="tab" data-tab="t2">02 · Geographic Coverage</button>
        <button class="tab" data-tab="t3">03 · Reconstruction Accuracy</button>
        <button class="tab" data-tab="t4">04 · Interactions &amp; Glossary</button>
      </nav>
    </div>
    <div class="kpi-grid">
      <div class="kpi-box"><div class="kpi-num alert" data-target="17.3" data-suffix="%">0.0%</div><div class="kpi-cap">Footscray PM2.5 uptime</div></div>
      <div class="kpi-box"><div class="kpi-num" data-target="300.5" data-suffix="d">0.0d</div><div class="kpi-cap">Longest single blackout</div></div>
      <div class="kpi-box"><div class="kpi-num" data-target="54.6" data-suffix=" km">0.0 km</div><div class="kpi-cap">Max SA2 distance (&ge;75%)</div></div>
      <div class="kpi-box"><div class="kpi-num alert" data-target="35.4" data-suffix="%">0.0%</div><div class="kpi-cap">Box Hill elevated MAPE</div></div>
    </div>
  </aside>

  <main class="canvas">
    <div id="t0" class="panel active">{overview_html}</div>
    <div id="t1" class="panel">{t1}</div>
    <div id="t2" class="panel">{t2}</div>
    <div id="t3" class="panel">{t3}</div>
    <div id="t4" class="panel">{t4}</div>
  </main>
</div>
{scripts}
</body></html>
"""

Path("index.html").write_text(new_page)
print("Successfully rebuilt index.html with asymmetric editorial split layout and zero pink dots!")
