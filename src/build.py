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
import seo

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

# Contactpersonen: in de footer ({{team:footer}}) en op de contactpagina ({{team:cards}}).
TEAM = [
    {"naam": "Dirk van Haarlem", "functie": "Accountmanager", "foto": "team-dirk",
     "tel": "06 12 80 48 47", "tel_link": "+31612804847",
     "email": "dirk.van.haarlem@blinqx.tech",
     "linkedin": "https://www.linkedin.com/in/dirk-van-haarlem-078b636/"},
    {"naam": "Jeroen Oversteegen", "functie": "Non Executive Director Business Partners", "foto": "team-jeroen",
     "tel": "+31 6 21 247 257", "tel_link": "+31621247257",
     "email": "jeroen.oversteegen@blinqx.tech",
     "linkedin": "https://www.linkedin.com/in/oversteegen/"},
]

LINKEDIN_SVG = ('<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24"><path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>')


def team_html(kind):
    out = []
    for p in TEAM:
        if kind == "footer":
            out.append(f'''<li class="tm">
  <img src="{{{{img:{p["foto"]}}}}}" alt="{p["naam"]}" width="56" height="56" loading="lazy">
  <div><strong>{p["naam"]}</strong><span class="tm-role">{p["functie"]}</span>
  <div class="tm-links"><a href="tel:{p["tel_link"]}" aria-label="Bel {p["naam"]}">{{{{icon:contact}}}}<span class="t-full">{p["tel"]}</span><span class="t-short">Bellen</span></a><a href="mailto:{p["email"]}" aria-label="Mail {p["naam"]}">{{{{icon:mail}}}}<span>E-mail</span></a><a href="{p["linkedin"]}" target="_blank" rel="noopener" aria-label="{p["naam"]} op LinkedIn"><span class="li-ic">{LINKEDIN_SVG}</span><span>LinkedIn</span></a></div></div>
</li>''')
        else:
            out.append(f'''<article class="person">
  <img src="{{{{img:{p["foto"]}}}}}" alt="{p["naam"]}" width="120" height="120" loading="lazy">
  <div>
    <h3>{p["naam"]}</h3>
    <p class="role">{p["functie"]}</p>
    <ul class="side-list">
      <li>{{{{icon:contact}}}}<a href="tel:{p["tel_link"]}">{p["tel"]}</a></li>
      <li>{{{{icon:mail}}}}<a href="mailto:{p["email"]}">{p["email"]}</a></li>
      <li><span class="li-ic">{LINKEDIN_SVG}</span><a href="{p["linkedin"]}" target="_blank" rel="noopener">LinkedIn</a></li>
    </ul>
  </div>
</article>''')
    return "\n".join(out)


src = pathlib.Path(__file__).parent
out = src.parent
layout = (src / "layout.html").read_text(encoding="utf-8")
css = (src / "styles.css").read_text(encoding="utf-8")


def icon_symbol(name):
    """Blinqx-icoon als <symbol> (één keer per pagina), gebruikt via <use>."""
    svg = (src / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    inner = inner.replace('fill="black"', 'fill="currentColor"')
    return f'<symbol id="i-{name}" viewBox="0 0 80 80">' + " ".join(inner.split()) + "</symbol>"


def icon(m):
    name = m.group(1).strip().replace(" ", "-")
    if not (src / "icons" / f"{name}.svg").exists():
        raise SystemExit(f"icoon ontbreekt: {name}")
    return f'<svg aria-hidden="true" focusable="false" viewBox="0 0 80 80"><use href="#i-{name}"/></svg>'


def img(m):
    name = m.group(1)
    for ext, mime in (("png", "image/png"), ("jpg", "image/jpeg")):
        f = src / "img" / f"{name}.{ext}"
        if f.exists():
            return f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
    raise SystemExit(f"afbeelding ontbreekt: {name}")


built = []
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
        "og_image": f"{BASE_URL}og/{'index' if slug == '404' else slug}.png",
    }.items():
        html = html.replace("{{" + key + "}}", val.replace('"', "&quot;"))
    html = html.replace("{{jsonld}}", "" if meta.get("noindex") else seo.jsonld(slug, meta, url, BASE_URL, CONTACT, TEAM))
    html = html.replace("{{robots}}", "noindex, follow" if meta.get("noindex") else "index, follow, max-image-preview:large")
    html = html.replace("{{base}}", '\n<base href="/">' if slug == "404" else "")
    html = html.replace("{{faq}}", seo.faq_html())
    html = html.replace("{{team:footer}}", team_html("footer")).replace("{{team:cards}}", team_html("cards"))
    html = re.sub(r"\{\{active:([^}]+)\}\}",
                  lambda m: ' aria-current="page"' if m.group(1) == meta.get("nav") else "", html)
    html = re.sub(r"\{\{c:([a-z_]+)\}\}", lambda m: CONTACT[m.group(1)], html)
    used = sorted({n.strip().replace(" ", "-") for n in re.findall(r"\{\{icon:([^}]+)\}\}", html)})
    html = re.sub(r"\{\{icon:([^}]+)\}\}", icon, html)
    sprite = ('<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">'
              + "".join(icon_symbol(n) for n in used) + "</svg>")
    html = html.replace("<body>", "<body>\n" + sprite, 1)
    html = re.sub(r"\{\{img:([^}]+)\}\}", img, html)
    left = re.findall(r"\{\{[^}]*\}\}", html)
    if left:
        raise SystemExit(f"{page.name}: onvervangen placeholders {set(left)}")
    (out / page.name).write_text(html, encoding="utf-8")
    print(f"{page.name:55} {len(html):>7} bytes")
    if not meta.get("noindex"):
        built.append((slug, url, meta))

# Statische pagina's (src/static): eigen opmaak, krijgen alleen SEO/deel-tags en een terugknop.
STATIC = {
    "handleiding-vragenlijsten": {
        "title": "Handleiding vragenlijsten Actiefbeheerscan – Actiefbeheer.nl",
        "description": "Stappenplannen voor een openbare en een privé vragenlijst in Actiefbeheerscan, met keuzehulp, checklist en AFM- en AVG-aandachtspunten. Hand-out bij de training Nazorg en actief beheer.",
        "og_title": "Handleiding: vragenlijsten bouwen in Actiefbeheerscan",
        "og_description": "Openbaar of privé? Stap voor stap een nazorgvragenlijst maken, verspreiden en opvolgen. Inclusief AFM- en AVG-tips.",
        "og_image": "actiefbeheerscan",
    },
}
for slug, m in STATIC.items():
    page_html = (src / "static" / f"{slug}.html").read_text(encoding="utf-8")
    url = f"{BASE_URL}{slug}.html"
    esc = lambda v: v.replace("&", "&amp;").replace('"', "&quot;")
    head = f'''
<meta name="description" content="{esc(m["description"])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#1D2632">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Actiefbeheer.nl">
<meta property="og:locale" content="nl_NL">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(m["og_title"])}">
<meta property="og:description" content="{esc(m["og_description"])}">
<meta property="og:image" content="{BASE_URL}og/{m["og_image"]}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(m["og_title"])}">
<meta name="twitter:description" content="{esc(m["og_description"])}">
<meta name="twitter:image" content="{BASE_URL}og/{m["og_image"]}.png">
<style>@media (max-width:480px){{.ex{{display:inline;overflow-wrap:anywhere}}}}</style>
{seo.jsonld(slug, {**m, "crumb": m["og_title"].split(":")[0]}, url, BASE_URL, CONTACT, [])}'''
    page_html = re.sub(r"(<title>)[^<]*(</title>)", lambda x: x.group(1) + m["title"] + x.group(2), page_html, count=1)
    page_html = page_html.replace("</title>", "</title>" + head, 1)
    back = ('<a href="index.html" class="ab-back" style="display:inline-flex;align-items:center;gap:6px;'
            'color:#FFCD00;font-weight:700;font-size:14px;text-decoration:none;margin:0 0 14px">&larr; Actiefbeheer.nl</a><br>')
    page_html = page_html.replace('<header class="top noprint">\n  <div class="wrap">', '<header class="top noprint">\n  <div class="wrap">\n    ' + back, 1)
    (out / f"{slug}.html").write_text(page_html, encoding="utf-8")
    built.append((slug, url, m))
    print(f"{slug}.html (statisch)")

seo.write_files(out, BASE_URL, built, CONTACT)
print("sitemap.xml, robots.txt, llms.txt")
