# actiefbeheer.nl

Website van Actiefbeheer.nl – een activiteit van Blinqx Verzekering & Hypotheek – in Blinqx-huisstijl
(navy `#1D2632`, geel `#FFCD00`, Metropolis met fallback). Live via GitHub Pages.

Pagina's (elk een standalone HTML-bestand, geen externe requests):
`index.html`, `daarom-actief-beheer.html`, `actiefbeheerscan.html`, `consumenten.html`, `contact.html`,
`wat-zegt-de-afm-over-nazorg-en-actiefbeheer.html`.

## Aanpassen
- Inhoud: `src/pages/<pagina>.html` (eerste regel: titel/omschrijving/menu-item)
- Header/footer: `src/layout.html` · CSS: `src/styles.css`
- Contactgegevens (overal tegelijk): `CONTACT` in `src/build.py`
- Iconen: `{{icon:naam}}` → `src/icons/naam.svg` (Blinqx-iconenset)

Daarna opnieuw genereren:

    python3 src/build.py

## Delen (WhatsApp, LinkedIn, Facebook) en favicon
- Deeltekst per pagina: `og_title` en `og_description` in de meta-regel van `src/pages/<pagina>.html`
- Deelafbeeldingen (`og/*.png`, 1200×630) en favicons opnieuw maken: `node src/make_images.js`
- Basis-URL voor de previews: `BASE_URL` in `src/build.py` (aanpassen als het domein actiefbeheer.nl hierheen wijst)
