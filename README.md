# Cahaya Mahligai

One-page website for Kumpulan Kompang Cahaya Mahligai (Belia Kudrat Singapura).

Static site with no build step. Deploy on Netlify by importing this repo (publish directory: root).
Enquiries are collected through Netlify Forms (form name: `enquiry`).

## Digital business cards

Each committee member has a mobile card at `/card/<name>/` (for example `/card/faiz/`), showing the group logo (or their photo), their name, a QR code that opens the main website, buttons to share the card and save the contact (saved as "Cahaya Mahligai" with the group number), and a WhatsApp enquiry template that opens pre-filled. The template text is in `enquiry()` in `scripts/build-cards.mjs`.

Netlify builds the cards on every deploy with `node scripts/build-cards.mjs`. The generated `card/` folder is not committed.

**To add, change or remove a card**, edit `cards/cards.json`:

- `slug`: the web address, lowercase, e.g. `faiz` gives `/card/faiz/`. Don't change it once shared.
- `name`: shown on the card.
- `role`: optional title, e.g. `Chairman`.
- `phone`: optional personal number, e.g. `+6591234567`. Leave empty to use the group number.
- `email`: optional.
- `photo`: optional file name inside `cards/photos/`, e.g. `faiz.jpg` (square, about 600 px). Leave empty to show the group logo.
- `active`: set to `false` to retire a card. Its address then shows a "no longer available" page.

Commit the change and Netlify republishes. To preview locally: `node scripts/build-cards.mjs`, then serve the folder (e.g. `python3 -m http.server`) and open `/card/faiz/`.

`cards/qrcode.js` is [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) 1.4.4 by Kazuhiko Arase (MIT licence).
