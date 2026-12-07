# Brief: CivTech summary.json (package B of the gov2.ro dashboard)

Copy of the sections for this project. The full brief lives in `gov2.ro/docs/briefs/2026-12-06-dashboard.md` (project gov2.ro, not tracked here).

## Rules for every package

- Work only in your own project folder. Read its `CLAUDE.md` / `AGENTS.md` first and follow its notes rules (backlog, activity log).
- **No commit, no push, no deploy, no tag, no release.** Leave the changes in the working tree. Say in your report what waits for the owner.
- Other sessions may have uncommitted work in the tree. Run `git status` first. Do not touch, stage, revert or regenerate files that you did not need to change. If a file you must edit is already modified, stop and report.
- Keys in the contracts below are fixed: the front end is built against them at the same time. If the data forces a change, stop and report.
- Every JSON carries a date of the data (`generated_at`, `data_built_at` or `fetched_at`) in ISO 8601 UTC.
- Text values stay as the source gives them. Compute only counts.
- Tests leave no changed data files behind. Put scratch output in `/private/tmp/claude-501/s/483421640996/scratchpad/dash/<package>/`.
- Report: what you built, three numbers checked by hand against the source, the file size, what you assumed, what differs from this brief, what you could not check.

## B. CivTech: `awesome-civetch/site/summary.json`

- The tree is on branch `hide-textdelege` with uncommitted data edits of another session. Edit only `scripts/build.py`, one new `scripts/test_*.py`, `docs/DATA-SCHEMA.md`, `docs/BACKLOG.md`, `docs/ACTIVITY.md`. **Do not regenerate the tracked `site/` files in place**: run the build into a scratch output folder (find how the preview build does it; see the `GENERATED` tuple). If the build cannot write elsewhere, stop and report.
- New function `summary(items, vocabulary, added)` next to `feed()`, called in `_main()` after the `data.json` write; add `summary.json` to `GENERATED`. Reuse the `added_dates()` result; do not run `git log` a third time.
- Contract, target under 15 KB:
```json
{
  "schema": 1,
  "generated_at": "2026-12-05T16:08:00Z",
  "checked": "2026-12-02",
  "site": "https://civtech.gov2.ro/",
  "total": 200,
  "kinds": [{"key": "proiect", "label": "Proiecte", "n": 144, "url": "https://civtech.gov2.ro/proiect/"}],
  "status": [{"key": "activ", "label": "Activ", "n": 182}],
  "subjects": [{"key": "guvernare-democratie", "label": "Guvernare și democrație", "n": 84, "url": "https://civtech.gov2.ro/?subj=guvernare-democratie"}],
  "topics": [{"key": "administratie-publica", "label": "…", "n": 28, "url": "…?topic=…"}],
  "providers": [{"key": "…", "label": "INS", "n": 31}],
  "api": [{"slug": "…", "name": "…", "url": "https://civtech.gov2.ro/proiect/…/"}],
  "mcp": [{"slug": "…", "name": "…", "url": "…"}],
  "code": {"with_link": 35},
  "newest": [{"slug": "…", "kind": "proiect", "name": "…", "tagline": "…", "added": "2026-12-04", "url": "https://civtech.gov2.ro/proiect/…/", "icon": "https://civtech.gov2.ro/img/icon/….webp"}],
  "analyses": [{"slug": "…", "name": "…", "tagline": "…", "added": "…", "url": "…"}]
}
```
  - Public (accepted) entries only. `subjects`: all 13, largest first. `topics`: top 12. `providers`: top 10. `api`, `mcp`: all. `newest`: 8, all kinds. `analyses`: the 5 newest of kind `publicatie`. `icon` is `null` when the entry has no icon file.
  - Labels come from the vocabulary the site uses. Filter URLs must be the ones `site/app.js` reads (`subj=`, `topic=`); verify.
- Run `validate.py`, the unit tests, and the build into scratch. Compare `total`, the `kinds` counts and three subject counts with `data.json` of the same build.


### Changes to B (CivTech catalogue summary)

Keep `summary.json`, but it is now secondary. The dashboard uses it for one counters line, the subject links and the `analyses` list (as candidate "conclusions"). Raise `analyses` to the 8 newest and add `"since"`/`"updated"` only if the build already has a trustworthy date for the publication itself; otherwise only `added`.

