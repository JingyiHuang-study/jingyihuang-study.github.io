# Jingyi Huang · Personal website

A bilingual static portfolio for GitHub Pages. English is the default; `zh.html` is the Chinese version.

## Edit and build

- `content/profile.json`: names, education, academic emails, and personal profile links. Empty links and email fields are omitted from the page.
- `content/experiences.json`: all 13 experiences, dates, roles, and the source material for STAR descriptions.
- `content/site-config.json`: the selected presentation options.
- `content/publications.json`: bilingual abstracts and official external publication links. All three paper-related projects show abstracts only. DOI buttons link directly to formally identified DOIs; missing DOIs produce no button. No research manuscript PDFs are distributed with this website.
- `content/style.css` and `content/site.js`: responsive styling, image enlargement and on-demand video playback.
- `content/media.json` and `assets/`: optimized images, full-length demo videos, CVs, and project media.
- `tools/build_site.py`: builds `dist/` with Python 3 and its standard library. No package installation is needed.

Build with `python tools/build_site.py`, then open `dist/index.html`. The generated English and Chinese pages work from a local folder and on GitHub Pages.

## GitHub Pages

For a personal site at `https://OWNER.github.io`, use the repository name `OWNER.github.io`. In Settings → Pages, select GitHub Actions as the source. The supplied workflow builds the site, checks local links, and deploys only `dist/` on pushes to `main`.

Application essays, recommendation letters, and CV documents are in the sibling `申请材料/` folder. Only public website files belong in this project. Original media are kept separately; only web copies are in `assets/`.

## Media

Videos retain the full demonstration and audio, use H.264/AAC, and load on request. Image enlargement works with keyboard-accessible links and a native dialog; videos have native playback controls. Content is readable without JavaScript.

Research experiences are displayed newest first: YOLO-CDC (2026), ReliaLoc (2026), CIM (Summer 2025 - April 2026), and PanNet (Fall 2024). PanNet remains the starting point in the research narrative. Engineering and the complete 13-entry timeline follow. CV and project controls use compact grayscale pills; GitHub and ORCID retain their identity icons.
