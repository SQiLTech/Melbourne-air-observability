from pathlib import Path

html = Path("index.html").read_text()

# 1. Add Zoom +, Zoom -, and Reset View buttons to the map search bar
old_bar = '<button id="clear-sa2" class="btn">Reset</button>\n          </div>'
new_bar = '''<button id="clear-sa2" class="btn">Reset</button>
            <div style="margin-left:auto;display:flex;gap:0.35rem;">
              <button id="zoom-in" class="btn" title="Zoom In">+</button>
              <button id="zoom-out" class="btn" title="Zoom Out">&minus;</button>
              <button id="zoom-reset" class="btn" title="Reset Zoom">100%</button>
            </div>
          </div>'''
assert old_bar in html, "Could not find search-bar reset button!"
html = html.replace(old_bar, new_bar)

# 2. Add smooth viewBox zoom + drag-pan + wheel-zoom controller
zoom_js = """
<script>
(function() {
  const svg = document.getElementById("melb-svg-map");
  if (!svg) return;
  const W = 560, H = 460;
  let vb = { x: 0, y: 0, w: W, h: H };
  let dragging = false, startPt = { x: 0, y: 0 };

  function applyVB() {
    svg.setAttribute("viewBox", `${vb.x.toFixed(1)} ${vb.y.toFixed(1)} ${vb.w.toFixed(1)} ${vb.h.toFixed(1)}`);
  }

  function zoomAt(factor, cx = W / 2, cy = H / 2) {
    const newW = Math.min(W, Math.max(90, vb.w * factor));
    const newH = Math.min(H, Math.max(74, vb.h * factor));
    const rx = (cx - vb.x) / vb.w;
    const ry = (cy - vb.y) / vb.h;
    vb.x = Math.max(0, Math.min(W - newW, cx - rx * newW));
    vb.y = Math.max(0, Math.min(H - newH, cy - ry * newH));
    vb.w = newW; vb.h = newH;
    applyVB();
  }

  document.getElementById("zoom-in").addEventListener("click", () => zoomAt(0.7));
  document.getElementById("zoom-out").addEventListener("click", () => zoomAt(1.4));
  document.getElementById("zoom-reset").addEventListener("click", () => { vb = { x: 0, y: 0, w: W, h: H }; applyVB(); });
  document.getElementById("clear-sa2").addEventListener("click", () => { vb = { x: 0, y: 0, w: W, h: H }; applyVB(); });

  svg.addEventListener("wheel", e => {
    e.preventDefault();
    const rect = svg.getBoundingClientRect();
    const mx = vb.x + ((e.clientX - rect.left) / rect.width) * vb.w;
    const my = vb.y + ((e.clientY - rect.top) / rect.height) * vb.h;
    zoomAt(e.deltaY < 0 ? 0.82 : 1.22, mx, my);
  }, { passive: false });

  svg.addEventListener("mousedown", e => {
    dragging = true;
    startPt = { x: e.clientX, y: e.clientY };
    svg.style.cursor = "grabbing";
  });
  window.addEventListener("mousemove", e => {
    if (!dragging) return;
    const rect = svg.getBoundingClientRect();
    const dx = ((e.clientX - startPt.x) / rect.width) * vb.w;
    const dy = ((e.clientY - startPt.y) / rect.height) * vb.h;
    startPt = { x: e.clientX, y: e.clientY };
    vb.x = Math.max(0, Math.min(W - vb.w, vb.x - dx));
    vb.y = Math.max(0, Math.min(H - vb.h, vb.y - dy));
    applyVB();
  });
  window.addEventListener("mouseup", () => { dragging = false; svg.style.cursor = "grab"; });
  svg.style.cursor = "grab";
})();
</script>
"""

html = html.replace("</body>", zoom_js + "\n</body>")
Path("index.html").write_text(html)
print("Added interactive + / - zoom, trackpad pinch/wheel zoom, and click-drag pan to the Melbourne map!")
