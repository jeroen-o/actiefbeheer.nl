// Genereert deel-afbeeldingen (og/<pagina>.png, 1200x630) en favicons.
// Gebruik: node src/make_images.js   (vereist Playwright + Chromium)
// Alleen opnieuw draaien als og_heading/og_eyebrow of het ontwerp verandert.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const src = __dirname;
const root = path.dirname(src);
const NAVY = '#1D2632', YELLOW = '#FFCD00', TEAL = '#6DA6B9', PINK = '#E46F90';
const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(src, 'img', 'blinqx-vh-wit.png')).toString('base64');
const hexIcon = fs.readFileSync(path.join(src, 'icons', 'hexagon.svg'), 'utf8')
  .replace(/fill="black"/g, `fill="${YELLOW}"`).replace(/width="80" height="80"/, 'width="56" height="56"');
const HEX = 'polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%)';
const font = `"Metropolis","Montserrat","Segoe UI",system-ui,Roboto,Helvetica,Arial,sans-serif`;

function ogHtml(eyebrow, heading, icon) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>
  *{box-sizing:border-box;margin:0}
  body{width:1200px;height:630px;background:${NAVY};color:#fff;font-family:${font};position:relative;overflow:hidden}
  .bg{position:absolute;right:-140px;top:-170px;width:620px;height:720px;background:#273242;clip-path:${HEX}}
  .h1{position:absolute;right:120px;top:150px;width:300px;height:340px;background:${YELLOW};clip-path:${HEX}}
  .h2{position:absolute;right:360px;top:400px;width:120px;height:136px;background:${TEAL};clip-path:${HEX}}
  .h3{position:absolute;right:90px;top:80px;width:84px;height:96px;background:${PINK};clip-path:${HEX}}
  .ic{position:absolute;right:195px;top:245px;width:150px;height:150px;color:${NAVY}}
  .ic svg{width:150px;height:150px}
  .c{position:absolute;left:80px;top:72px;right:520px;bottom:72px;display:flex;flex-direction:column}
  .brand{display:flex;align-items:center;gap:14px;font-size:34px;font-weight:700}
  .brand b{color:${YELLOW}}
  .eb{margin-top:auto;font-size:22px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:${YELLOW};display:flex;align-items:center;gap:12px}
  .eb:before{content:"";width:16px;height:18px;background:${YELLOW};clip-path:${HEX}}
  h1{font-size:64px;line-height:1.06;letter-spacing:-.02em;margin:18px 0 auto;font-weight:700}
  h1 em{font-style:normal;color:${YELLOW}}
  .logo{height:46px;width:auto;align-self:flex-start}
  </style></head><body>
  <div class="bg"></div><div class="h1"></div><div class="h2"></div><div class="h3"></div>
  <div class="ic">${icon}</div>
  <div class="c">
    <div class="brand">${hexIcon}<span>Actiefbeheer<b>.nl</b></span></div>
    <div class="eb">${eyebrow}</div>
    <h1>${heading}</h1>
    <img class="logo" src="${logo}">
  </div></body></html>`;
}

// Favicon: gele zeshoek met navy "a" op navy afgeronde tegel
const faviconSvg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="${NAVY}"/>
<path d="M32 6 55 19v26L32 58 9 45V19z" fill="${YELLOW}"/>
<path d="M32 18.5 43.5 25v14L32 45.5 20.5 39V25z" fill="${NAVY}"/>
<path d="M32 26.2 36.8 29v6L32 37.8 27.2 35v-6z" fill="${YELLOW}"/>
</svg>`;

const ICON_FOR = {
  'index': 'customer-profile', 'daarom-actief-beheer': 'handshake', 'actiefbeheerscan': 'dashboard',
  'consumenten': 'questionnaire', 'contact': 'contact', 'wat-zegt-de-afm-over-nazorg-en-actiefbeheer': 'government',
};

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  fs.mkdirSync(path.join(root, 'og'), { recursive: true });
  for (const f of fs.readdirSync(path.join(src, 'pages')).filter(f => f.endsWith('.html'))) {
    const slug = f.replace(/\.html$/, '');
    const raw = fs.readFileSync(path.join(src, 'pages', f), 'utf8');
    const meta = JSON.parse(raw.match(/<!--meta\s+(\{.*?\})\s*-->/s)[1]);
    const icon = fs.readFileSync(path.join(src, 'icons', `${ICON_FOR[slug] || 'hexagon'}.svg`), 'utf8')
      .replace(/fill="black"/g, 'fill="currentColor"');
    await page.setContent(ogHtml(meta.og_eyebrow, meta.og_heading, icon), { waitUntil: 'load' });
    await page.screenshot({ path: path.join(root, 'og', `${slug}.png`) });
    console.log('og/' + slug + '.png');
  }
  fs.writeFileSync(path.join(root, 'favicon.svg'), faviconSvg);
  for (const [name, size] of [['apple-touch-icon.png', 180], ['icon-192.png', 192], ['icon-512.png', 512], ['favicon-32.png', 32], ['favicon-16.png', 16]]) {
    const p = await browser.newPage({ viewport: { width: size, height: size } });
    await p.setContent(`<style>*{margin:0}svg{display:block;width:${size}px;height:${size}px}</style>${faviconSvg}`);
    await p.screenshot({ path: path.join(root, name), omitBackground: true });
    await p.close();
    console.log(name);
  }
  await browser.close();
})();
