# actiefbeheer.nl

Homepage van Actiefbeheer.nl in Blinqx-huisstijl (navy `#1D2632`, geel `#FFCD00`, Metropolis-lettertype met fallback).

- `index.html` – standalone pagina in één bestand (iconen en logo inline, geen externe requests). Direct te openen of te hosten.
- `src/index.template.html` – bron; `{{icon:naam}}` verwijst naar `src/icons/naam.svg` (Blinqx-iconenset).
- `src/build.py` – genereert `index.html`: `python3 src/build.py`
