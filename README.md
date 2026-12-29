# TVK website

One-page site for TVK, DJ and producer on the Costa del Sol.

- `index.html` is the English page, `es/index.html` the Spanish page. Both are built from one template.
- `data/mixes.json` is the list of mixes and `data/tracklists.txt` holds the tracks. To add a new set, add an entry to both and run `python3 build.py`. It writes the mix player on the home pages, the mixes page and one page per mix under `mixes/` and `es/mixes/`, the top menu and the sitemap.
- `python3 build.py --preview` writes the same pages under `preview/` (not indexed) to check before going live.
- `assets/mix.css` and `assets/console.js` are the player. `assets/nav.js` is the top menu. `assets/mixdata.js` and `assets/base.css` are written by the build.
- `assets/` holds the header video, photos and icons.

Hosted for free with GitHub Pages.
