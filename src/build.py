"""Bouwt de standalone pagina's (elk één HTML-bestand, geen externe requests).

Gebruik:  python3 src/build.py

- src/layout.html      : gedeelde header, footer en script
- src/styles.css       : alle CSS (wordt per pagina inline gezet)
- src/pages/<slug>.html: inhoud per pagina; eerste regel is <!--meta {...} -->
- src/icons/<naam>.svg : Blinqx-iconen, te gebruiken als {{icon:naam}}
- src/img/<naam>.png   : afbeeldingen, te gebruiken als {{img:naam}}
- CONTACT hieronder    : centrale contactgegevens, te gebruiken als {{c:sleutel}}
"""
import base64, json, pathlib, re

# Publieke basis-URL (met / aan het eind). Nodig voor deel-previews (WhatsApp, LinkedIn,
# Facebook): die vereisen absolute URL's. Moet overeenkomen met het domein in CNAME.
BASE_URL = "https://actiefbeheer.nl/"

CONTACT = {
    "naam": "Blinqx Verzekering &amp; Hypotheek",
    "straat": "Hullenbergweg 109",
    "postcode": "1101 CL Amsterdam",
    "tel": "020 - 758 21 11",
    "tel_link": "+31207582111",
    "email": "relatie-vh@blinqx.tech",
    "web": "verzekeringhypotheek.blinqx.tech",
    "web_url": "https://verzekeringhypotheek.blinqx.tech",
    "route_url": "https://www.google.com/maps/search/?api=1&amp;query=Hullenbergweg+109,+1101+CL+Amsterdam",
}

src = pathlib.Path(__file__).parent
out = src.parent
layout = (src / "layout.html").read_text(encoding="utf-8")
css = (src / "styles.css").read_text(encoding="utf-8")


def icon(m):
    name = m.group(1).strip().replace(" ", "-")
    svg = (src / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    svg = re.sub(r'\s(width|height)="80"', "", svg, count=2)
    svg = svg.replace('fill="black"', 'fill="currentColor"')
    svg = svg.replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)
    return " ".join(svg.split())


def img(m):
    data = base64.b64encode((src / "img" / f"{m.group(1)}.png").read_bytes()).decode()
    return "data:image/png;base64," + data


for page in sorted((src / "pages").glob("*.html")):
    raw = page.read_text(encoding="utf-8")
    meta_m = re.match(r"\s*<!--meta\s+(\{.*?\})\s*-->\s*", raw, re.S)
    meta = json.loads(meta_m.group(1))
    body = raw[meta_m.end():]
    html = layout.replace("{{css}}", css).replace("{{content}}", body)
    slug = page.stem
    url = BASE_URL if slug == "index" else f"{BASE_URL}{slug}.html"
    for key, val in {
        "title": meta["title"], "description": meta["description"], "url": url,
        "og_title": meta.get("og_title", meta["title"]),
        "og_description": meta.get("og_description", meta["description"]),
        "og_image": f"{BASE_URL}og/{slug}.png",
    }.items():
        html = html.replace("{{" + key + "}}", val.replace('"', "&quot;"))
    html = re.sub(r"\{\{active:([^}]+)\}\}",
                  lambda m: ' aria-current="page"' if m.group(1) == meta.get("nav") else "", html)
    html = re.sub(r"\{\{c:([a-z_]+)\}\}", lambda m: CONTACT[m.group(1)], html)
    html = re.sub(r"\{\{icon:([^}]+)\}\}", icon, html)
    html = re.sub(r"\{\{img:([^}]+)\}\}", img, html)
    left = re.findall(r"\{\{[^}]*\}\}", html)
    if left:
        raise SystemExit(f"{page.name}: onvervangen placeholders {set(left)}")
    (out / page.name).write_text(html, encoding="utf-8")
    print(f"{page.name:55} {len(html):>7} bytes")
