# Nova Optic

A Persian and English catalogue for a fictional ophthalmic equipment company. The Python build turns one dataset into searchable pages for 48 devices, 24 brands and six categories. Search, comparison and the contact preview run in the browser.

[راهنمای فارسی](README_FA.md) · [Image guide](IMAGES.md) · [Sample brands](BRANDS.md)

![A comparison of two fictional Perivex slit lamps](docs/cover.png)

## Explore the demo

1. Run `python3 build.py` with Python 3.11 or newer. The builder uses the standard library.
2. Open the generated `nova-optic-preview.html` in a browser. Both languages, the search index and illustrations are embedded.
3. Search for `PV-16` or `pv۱۶`. Open the product, choose **Compare**, then find `PV-50`. Toggle the differences filter to hide identical rows such as the light source.
4. Switch languages to explore the right-to-left and left-to-right layouts.

For the full site, serve the generated directory at the root of a domain. A subdirectory such as a project path on GitHub Pages needs URL changes.

```sh
python3 -m http.server 8787 --bind 127.0.0.1 --directory dist
```

Open [Persian](http://127.0.0.1:8787/) or [English](http://127.0.0.1:8787/en/). Each build replaces `dist/`, the preview files and the image checklist. Keep source edits in `data/`, `src/` and `build.py`.

## How it works

- [Catalogue data](data/products.json) stores bilingual specifications. Consistent field names let the [comparison view](src/comparison.js) align matching rows.
- The [search engine](src/search-engine.js) folds Persian and Arabic digits, normalizes keyboard variants and ranks approximate matches locally.
- [Site settings](data/site.json) control slides and navigation. Set `public_origin` to an absolute origin when deploying to generate a sitemap.
- The repository includes model illustrations and the [Vazirmatn font license](src/assets/OFL.txt). The builder embeds the license in the standalone file.

## Check the build

After building, run these checks with Python and Node.js 22+. No npm packages are needed.

```sh
python3 tests/check_site.py
node tests/search.cjs
```

The checks cover local links, language direction, product and brand pages, offline assets and mixed-script searches. The GitHub Actions workflow also saves the standalone HTML as a build artifact.

## Demo scope

Brands, model specifications, events and contact details are fictional. The consultation form previews text locally. It sends nothing. The catalogue download button is a demonstration only.
