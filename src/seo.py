"""SEO/GEO-hulpjes voor build.py: structured data (JSON-LD), FAQ, sitemap.xml, robots.txt, llms.txt."""
import datetime, html, json

TODAY = datetime.date.today().isoformat()

# Veelgestelde vragen: zichtbaar op de homepage ({{faq}}) én als FAQPage-structured data.
# Antwoorden zijn gebaseerd op de inhoud van de site zelf.
FAQ = [
    ("Wat is actief klantbeheer?",
     "Actief klantbeheer is het structureel onderhouden van de relatie met bestaande klanten en periodiek "
     "bekijken of hun financiële producten nog bij hun situatie passen. Bijvoorbeeld met nieuwsbrieven, "
     "webformulieren als nazorg, campagnes op de portefeuille en het actief nabellen van bestaande relaties."),
    ("Waarom loont actief beheer voor een financieel adviseur?",
     "Bestaande, loyale klanten zijn de makkelijkste en meest voorspelbare bron van (nieuwe) inkomsten. "
     "Omzet behalen bij bestaande klanten is in verhouding een stuk goedkoper dan nieuwe klanten aantrekken, "
     "en tevreden klanten worden ambassadeurs die voor doorverwijzingen zorgen."),
    ("Ben ik als adviseur verplicht tot nazorg?",
     "Wanneer u in een financieel product heeft bemiddeld, heeft u tijdens de looptijd een doorlopende "
     "zorgplicht. Die vloeit voort uit de Wft (artikelen 4:20 en 4:21): u informeert de klant over wezenlijke "
     "wijzigingen in essentiële productinformatie. Daarnaast gelden civiele zorgplichten."),
    ("Mag ik een vergoeding vragen voor nazorg?",
     "Ja, voor nazorg mag u een vergoeding ontvangen die in verhouding staat tot de geleverde werkzaamheden, "
     "bijvoorbeeld via doorlopende provisie of een serviceabonnement dat de klant betaalt. Transparantie over "
     "de kosten hoort daarbij."),
    ("Hoe voorkom ik dat ik in de nazorg te veel beloof?",
     "Maak heldere afspraken over welke werkzaamheden u in de beheerfase wel en niet uitvoert en leg die vast, "
     "bijvoorbeeld met de Financieel Rust-modeldocumenten die bij DFO te bestellen zijn. De voorbeeldwebsite "
     "van Demo Hypotheek kantoor laat zien hoe u dat eerlijk uitlegt aan klanten."),
    ("Welke tools zijn er voor actief beheer en nazorg?",
     "Onder meer de Actiefbeheerscan, PortefeuilleSignalen, het Onlineklantportaal, Blinqx rekentools voor uw "
     "website, nieuwsbrieven van DFO, Marketingbieb.nl, ondersteuning en een leergang van Helder Beheerd, "
     "Hypotheekservicegesprek.nl en de modeldocumenten van DFO Nazorg."),
    ("Wie zit er achter Actiefbeheer.nl?",
     "Actiefbeheer.nl is een activiteit van Blinqx Verzekering & Hypotheek, Hullenbergweg 109, "
     "1101 CL Amsterdam, telefoon 020 - 758 21 11."),
]


def faq_html():
    items = []
    for q, a in FAQ:
        items.append(f'<details class="faq-item"><summary><h3>{html.escape(q)}</h3></summary>'
                     f'<p>{html.escape(a)}</p></details>')
    return "\n".join(items)


def _org(base, c):
    return {
        "@type": "Organization", "@id": base + "#organisatie", "name": "Actiefbeheer.nl", "url": base,
        "logo": base + "icon-512.png",
        "description": "Alles over actief klantbeheer en nazorg voor financieel adviseurs.",
        "parentOrganization": {
            "@type": "Organization", "name": "Blinqx Verzekering & Hypotheek", "url": c["web_url"],
            "telephone": c["tel_link"], "email": c["email"],
            "address": {"@type": "PostalAddress", "streetAddress": "Hullenbergweg 109",
                        "postalCode": "1101 CL", "addressLocality": "Amsterdam", "addressCountry": "NL"},
        },
        "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "telephone": c["tel_link"],
                         "email": c["email"], "areaServed": "NL", "availableLanguage": "nl"},
    }


def jsonld(slug, meta, url, base, contact, team):
    graph = [
        _org(base, contact),
        {"@type": "WebSite", "@id": base + "#website", "url": base, "name": "Actiefbeheer.nl",
         "inLanguage": "nl-NL", "publisher": {"@id": base + "#organisatie"}},
    ]
    page_type = {"contact": "ContactPage", "index": "WebPage"}.get(slug, "WebPage")
    page = {"@type": page_type, "@id": url + "#pagina", "url": url, "name": meta["title"],
            "description": meta["description"], "inLanguage": "nl-NL", "isPartOf": {"@id": base + "#website"},
            "about": {"@id": base + "#organisatie"}, "dateModified": TODAY,
            "primaryImageOfPage": f"{base}og/{slug}.png"}
    if slug != "index":
        page["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": base},
            {"@type": "ListItem", "position": 2, "name": meta.get("crumb", meta["title"].split(" – ")[0]), "item": url}]}
    graph.append(page)
    if slug == "index":
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]})
    if slug in ("contact", "index"):
        for p in team:
            graph.append({"@type": "Person", "name": p["naam"], "jobTitle": p["functie"], "email": p["email"],
                          "telephone": p["tel_link"], "sameAs": [p["linkedin"]],
                          "worksFor": {"@type": "Organization", "name": "Blinqx Verzekering & Hypotheek"}})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + data.replace("</", "<\\/") + "\n</script>"


def write_files(out, base, pages, contact):
    """pages: lijst van (slug, url, meta)."""
    urls = "\n".join(
        f"  <url><loc>{html.escape(u)}</loc><lastmod>{TODAY}</lastmod>"
        f"<priority>{'1.0' if s == 'index' else '0.8'}</priority></url>" for s, u, _ in pages)
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n", encoding="utf-8")

    (out / "robots.txt").write_text(
        "# Zoekmachines en AI-assistenten zijn welkom\n"
        "User-agent: *\nAllow: /\n\n"
        + "".join(f"User-agent: {bot}\nAllow: /\n\n" for bot in
                  ("Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot",
                   "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Applebot-Extended"))
        + f"Sitemap: {base}sitemap.xml\n", encoding="utf-8")

    lines = [
        "# Actiefbeheer.nl",
        "",
        "> Alles over actief klantbeheer en nazorg voor financieel adviseurs (hypotheek en verzekeringen). "
        "Actiefbeheer.nl is een activiteit van Blinqx Verzekering & Hypotheek.",
        "",
        f"Contact: Blinqx Verzekering & Hypotheek, Hullenbergweg 109, 1101 CL Amsterdam · "
        f"{contact['tel']} · {contact['email']}",
        "",
        "## Pagina's",
        "",
    ]
    lines += [f"- [{m['title'].split(' – ')[0]}]({u}): {m['description']}" for s, u, m in pages]
    lines += ["", "## Veelgestelde vragen", ""]
    for q, a in FAQ:
        lines += [f"### {q}", "", a, ""]
    (out / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
