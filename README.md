# Gujjudesign

A dark-gallery atlas of 62 Gujarati art, craft, textile, architecture, performance and
ritual traditions, each with a generated hero image and a reusable AI design prompt.

- `index.html` — the whole site: inline CSS + JS, data-driven cards, modal exhibits
- `data/styles.json` — the 62 styles (name, category, description, prompt)
- `images/` — 1856×2304 PNG masters (archival)
- `images/thumb/`, `images/full/` — WebP derivatives the site actually serves
- `make_images.py` — rebuilds the derivatives and `data/images.json`
- `build_site.py` — normalizes the JSON data and batch config
- `generate_batch_nano_banana_2.js` — regenerates the artwork

## Images

The site never ships the PNG masters. `make_images.py` writes a 620×775 WebP for the
grid and hero (~88 KB) and a 1400×1750 WebP for the exhibit modal (~420 KB), which takes
the first load from ~5 MB to ~0.4 MB. Run it after adding or replacing a style:

```bash
python3 make_images.py          # incremental
python3 make_images.py --force  # rebuild all
```

## Exhibit links

Every exhibit has a stable deep link — `#style-<id>` — that opens the modal directly and
survives reload, so a style can be shared without hunting for it.

## Local preview

```bash
python3 -m http.server 4173
```
