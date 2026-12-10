# Page generator (founder review, December 2026)

The pages in `public/` are generated from the files here, starting from the
`d7b8eeb` baseline, so the navigation, footer and language links stay identical
on every page in both languages.

- `chrome.py`: shared head, navigation, footer, routes for each language
- `bodies_en.py`, `bodies_es.py`: page content for Home, About, Research &
  Frameworks, Innovation, MemoriGems and Contact
- `build.py`: builds those pages, applies the approved fixes to Advisory and
  Speaking & Workshops, and writes the 404 page, sitemap, robots file, styles and script
- `additions.css`, `script.js`: accessibility and layout additions; shared script

Run from the repository root: `python3 tools/build.py .`
Spanish text needs independent linguistic review before publication.
