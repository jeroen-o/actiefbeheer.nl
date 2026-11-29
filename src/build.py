"""Bouwt index.html (standalone, één bestand) uit src/index.template.html.
Gebruik: python3 src/build.py  — inlinet Blinqx-iconen (src/icons) en het logo (src/img)."""
import base64, pathlib, re
src = pathlib.Path(__file__).parent
html = (src / "index.template.html").read_text(encoding="utf-8")

def icon(m):
    svg = (src / "icons" / (m.group(1).replace(" ", "-") + ".svg")).read_text(encoding="utf-8")
    svg = re.sub(r'\s(width|height)="80"', "", svg, count=2)
    svg = svg.replace('fill="black"', 'fill="currentColor"').replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)
    return " ".join(svg.split())

html = re.sub(r"\{\{icon:([^}]+)\}\}", icon, html)
logo = base64.b64encode((src / "img" / "hypotheekbond-blinqx.png").read_bytes()).decode()
html = html.replace("{{img:hypotheekbond}}", "data:image/png;base64," + logo)
(src.parent / "index.html").write_text(html, encoding="utf-8")
print("index.html", len(html), "bytes")
