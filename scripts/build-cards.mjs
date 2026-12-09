// Builds one static page per digital business card from cards/cards.json.
// Output: card/<slug>/index.html, card/<slug>/<slug>.vcf, card/<slug>/manifest.webmanifest
// Netlify runs this on every deploy (see netlify.toml). Run locally with: node scripts/build-cards.mjs
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const data = JSON.parse(readFileSync(join(root, 'cards/cards.json'), 'utf8'));
const g = data.group;
// Netlify sets URL to the site's main address. Used for link previews; the QR falls back to the page's own origin.
const site = (process.env.URL || '').replace(/\/$/, '');
const outDir = join(root, 'card');

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const vEsc = s => String(s ?? '').replace(/\\/g, '\\\\').replace(/\n/g, '\\n').replace(/([,;])/g, '\\$1');
const digits = s => String(s || '').replace(/[^\d+]/g, '');
const pretty = s => { const d = digits(s); const m = d.match(/^\+65(\d{4})(\d{4})$/); return m ? `+65 ${m[1]} ${m[2]}` : s; };

function vcard(c, phone) {
  const lines = [
    'BEGIN:VCARD', 'VERSION:3.0',
    `FN:${vEsc(g.name)}`, `N:;${vEsc(g.name)};;;`,
    `ORG:${vEsc(g.fullName)}`,
    c.role && `TITLE:${vEsc(c.role)}`,
    `TEL;TYPE=CELL:${phone}`,
    c.email && `EMAIL;TYPE=INTERNET:${c.email}`,
    site && `URL:${site}/`,
    `NOTE:${vEsc('Kompang for weddings and celebrations in Singapore. Card shared by ' + c.name + '.')}`,
    'END:VCARD'
  ].filter(Boolean);
  return lines.join('\r\n') + '\r\n';
}

function manifest(c) {
  return JSON.stringify({
    name: `${c.name} · ${g.name}`,
    short_name: c.name,
    start_url: `/card/${c.slug}/`,
    scope: `/card/${c.slug}/`,
    display: 'standalone',
    background_color: '#b3122e',
    theme_color: '#b3122e',
    icons: [
      { src: '/cards/icon-192.png', sizes: '192x192', type: 'image/png' },
      { src: '/cards/icon-512.png', sizes: '512x512', type: 'image/png' }
    ]
  }, null, 2);
}

// Pre-filled WhatsApp enquiry, same fields as the website's enquiry form.
function enquiry(c) {
  return [
    'Hi, I would like to enquire about your kompang services:',
    '',
    'Name: ',
    'Event date: ',
    'Time: ',
    'Event type (wedding / corporate / other): ',
    'Venue / location: ',
    'Package (one-way / two-way / not sure): ',
    'Anything else: ',
    '',
    `(Referred by ${c.name})`
  ].join('\n');
}

function page(c) {
  const phone = digits(c.phone) || g.phone;
  const wa = phone.replace(/^\+/, '');
  const msg = enquiry(c);
  const waLink = `https://wa.me/${wa}?text=${encodeURIComponent(msg)}`;
  const img = c.photo ? `/cards/photos/${c.photo}` : '/cards/logo.png';
  const imgAbs = site ? site + img : img;
  const title = `${c.name} · ${g.name}`;
  const sub = c.role ? `${c.role}, ${g.name}` : g.name;
  const desc = `${c.name}${c.role ? ', ' + c.role : ''} at ${g.name}. Kompang for weddings and celebrations in Singapore.`;
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${esc(title)}</title>
<meta name="robots" content="noindex">
<meta name="description" content="${esc(desc)}">
<meta property="og:type" content="profile">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(desc)}">
<meta property="og:image" content="${esc(imgAbs)}">
${site ? `<meta property="og:url" content="${esc(site)}/card/${esc(c.slug)}/">\n` : ''}<meta name="theme-color" content="#b3122e">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="/cards/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="${esc(c.name)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Figtree:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/cards/card.css">
</head>
<body data-site="${esc(site)}" data-name="${esc(c.name)}">
<main class="card">
  <header class="top">
    <div class="pic${c.photo ? ' photo' : ''}"><img src="${esc(img)}" alt="${esc(c.photo ? c.name : g.name + ' logo')}" width="480" height="385"></div>
    <h1>${esc(c.name)}</h1>
    <p class="sub">${esc(sub)}</p>
  </header>

  <button class="qr" id="qr" type="button" aria-label="Show QR code full screen">
    <span class="qrbox" id="qrbox"></span>
    <span class="qrcap">Scan to visit our website</span>
  </button>

  <div class="actions">
    <button class="btn red" id="share" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M7 8l5-5 5 5M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>Share my card</button>
    <a class="btn gold" href="${esc(c.slug)}.vcf" download="${esc(c.slug)}-cahaya-mahligai.vcf"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>Save contact</a>
  </div>

  <section class="enq" aria-labelledby="enq-h">
    <h2 id="enq-h">Enquire on WhatsApp</h2>
    <p class="hint">This message opens ready to fill in. Just add your details and send.</p>
    <pre>${esc(msg)}</pre>
    <div class="pair">
      <a class="btn red" href="${esc(waLink)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 21l1.6-4.6A9 9 0 1 1 8 19.6z"/></svg>WhatsApp</a>
      <a class="btn ghost" href="tel:${esc(phone)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l2 5-3 2a11 11 0 0 0 5 5l2-3 5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>Call</a>
    </div>
  </section>

  <div class="actions">
    ${c.email ? `<a class="btn ghost" href="mailto:${esc(c.email)}">Email ${esc(c.email)}</a>` : ''}
    <a class="btn ghost" href="/#inquire">Book us for your event</a>
  </div>
  <p class="toast" id="toast" role="status" aria-live="polite"></p>

  <footer>
    <p>${esc(pretty(phone))}</p>
    <p><a href="${esc(g.instagram)}">Instagram</a> · <a href="${esc(g.tiktok)}">TikTok</a> · <a href="/">Website</a></p>
  </footer>
</main>

<div class="full" id="full" hidden>
  <button class="close" id="close" type="button" aria-label="Close">×</button>
  <div class="fullqr" id="fullqr"></div>
  <p>Scan to visit the Cahaya Mahligai website</p>
  <p class="fullname">${esc(c.name)}</p>
</div>

<script src="/cards/qrcode.js"></script>
<script src="/cards/card.js"></script>
</body>
</html>
`;
}

function gone(c) {
  return `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Card no longer available · ${esc(g.name)}</title><meta name="robots" content="noindex">
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Figtree:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/cards/card.css"></head>
<body><main class="card gone"><header class="top"><div class="pic"><img src="/cards/logo.png" alt="${esc(g.name)} logo"></div>
<h1>This card is no longer available</h1><p class="sub">You can still reach ${esc(g.name)} directly.</p></header>
<div class="actions"><a class="btn gold" href="/">Visit our website</a><a class="btn ghost" href="https://wa.me/${esc(g.phone.replace(/^\+/, ''))}">WhatsApp ${esc(g.phoneDisplay)}</a></div></main></body></html>
`;
}

// Validate
const seen = new Set();
for (const c of data.cards) {
  if (!/^[a-z0-9-]+$/.test(c.slug || '')) throw new Error(`Bad slug "${c.slug}": use lowercase letters, numbers and dashes`);
  if (seen.has(c.slug)) throw new Error(`Duplicate slug "${c.slug}"`);
  seen.add(c.slug);
  if (!c.name) throw new Error(`Card "${c.slug}" has no name`);
  if (c.photo && !existsSync(join(root, 'cards/photos', c.photo))) throw new Error(`Photo not found: cards/photos/${c.photo}`);
}

rmSync(outDir, { recursive: true, force: true });
for (const c of data.cards) {
  const dir = join(outDir, c.slug);
  mkdirSync(dir, { recursive: true });
  if (c.active === false) {
    writeFileSync(join(dir, 'index.html'), gone(c));
    continue;
  }
  writeFileSync(join(dir, 'index.html'), page(c));
  writeFileSync(join(dir, `${c.slug}.vcf`), vcard(c, digits(c.phone) || g.phone));
  writeFileSync(join(dir, 'manifest.webmanifest'), manifest(c));
}
console.log(`Built ${data.cards.length} cards${site ? ' for ' + site : ''}: ${data.cards.map(c => '/card/' + c.slug + '/' + (c.active === false ? ' (inactive)' : '')).join(', ')}`);
