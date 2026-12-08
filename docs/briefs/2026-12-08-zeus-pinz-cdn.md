# Brief from Zeus: Pinz on civtech.gov2.ro, from the CDN

Date: 2026-12-08. From: zeus-0812 (Opus). For: a civtech session (Opus reviews, Sonnet builds).
This brief is not an approval for a push or a deploy. Those need the owner's yes in your session.

## Start condition

Start only when the tag `v0.1.0` of `github.com/pax/pinz` is on GitHub. Check it:

```sh
curl -sI https://cdn.jsdelivr.net/gh/pax/pinz@v0.1.0/dist/pinz.js | head -1
```

If the answer is not `200`, stop and tell zeus-0812.

## Context

- The owner wants Pinz (notes and highlights widget) on all gov2.ro sites. Civtech is the first site.
- Owner decisions (2026-12-08): the sites load Pinz from jsDelivr, with an exact version. `data-email="cancelarie@gov2.ro"` on all gov2.ro sites.
- The recipe `~/xdev/t/pinz/docs/recipes/civtech.gov2.ro.md` holds the civtech details (two `<main>` slots, SPA navigation, test steps). This brief replaces its steps 1–3 (copy of `dist/`). Steps 4–6 stay.
- Your backlog item "Pinz notes widget — 2026-12-07" says "copy `dist/` to `site/pinz/`". Change it to the CDN install.

## Task

1. Add this script tag before `</body>` in `site/index.html` and in each generator that writes HTML pages (`scripts/build.py`, `scripts/entry_page.py`, `scripts/render_pages.py`, and the others). Do not edit generated pages by hand.

   ```html
   <script src="https://cdn.jsdelivr.net/gh/pax/pinz@v0.1.0/dist/pinz.js" defer
     data-site="civtech"
     data-root="main:not([hidden])"
     data-email="cancelarie@gov2.ro"></script>
   ```

   - Use the exact version `@v0.1.0`. Never `@latest` and never a range.
   - `data-site` and `data-root` are fixed after launch. A change orphans the notes of all visitors.
   - Put the version in one constant in the build code, so that an update is a one-line change.
2. Do not add `site/pinz/`. If it exists, delete it.
3. Recipe step 4: call `window.Pinz && window.Pinz.refresh()` in `site/app.js` after a slot is shown.
4. Recipe step 6: test in a browser with `python3 -m http.server -d site 8000`. Also check in the network tab that the lazy files (`pinz-annotate.js`, `pinz-list.js`, `pinz-markers.js`, `chunk-*.js`, `penciled.css`) load from `cdn.jsdelivr.net`, not from `localhost`.
5. Update your backlog and activity log.

## Report

Tell zeus-0812 in at most 5 lines: the commit, the test result (console errors, lazy file origins), and what waits for the owner (the push that deploys the site).
