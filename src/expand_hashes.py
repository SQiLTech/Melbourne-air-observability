from pathlib import Path

html = Path("index.html").read_text()
replacements = {
    "c3981abd...392c456c": "c3981abdffcee913c4e414855350ada646a1cc9ec160981f99bab99b392c456c",
    "449ba92c...4fca6fee": "449ba92c9eacc59f8d3b6bd02a6c49b30cdc850634ac1f9ad50bb1454fca6fee",
    "f35d0ca0...1f6a0a8": "f35d0ca0caaf70b0933871747210e62ac3ff5f7ab7fb4876c92bb1f6e1f6a0a8",
    '<td class="mono">': '<td class="mono" style="font-size:0.74rem;word-break:break-all;">',
}
for old, new in replacements.items():
    html = html.replace(old, new)

Path("index.html").write_text(html)
print("Expanded all 3 SHA-256 checksums to full 64-char strings in index.html")
