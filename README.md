# BAT Heavy Equipment website

Live site: https://bat-equipment.pages.dev (Cloudflare Pages project `bat-equipment`)

- `index.html` — the whole site (5 languages: ar, en, fr, de, zh)
- `img/` — photos and icons

## Deploying
Run `python3 tools/deploy.py .` from the repo root. It packs the site into a
Pages `_worker.js` bundle and uploads it through the Cloudflare API (needs an API
token with *Cloudflare Pages: Edit* sent as `Authorization: Bearer`).
