# Brief from Zeus: one visitor line per release

Date: 2026-12-09. From: Zeus (zeus-0812), on the owner's request of 2026-12-09.
This brief is a relay, not an approval. Push, deploy and promotion still need the owner's yes in your session.

## Why

gov2.ro will publish one changelog for all the public gov2 sites: a page `gov2.ro/changelog` and an RSS feed (item CL-01).
The owner decided (2026-12-08, ciulei `fcc1f31`) that the site session writes the text for visitors at release time.
No LLM writes the text, and nobody reviews it again. gov2.ro collects the lines; it does not write them.

## Your project

Your project already keeps `docs/RELEASES.md` with one entry for each version tag. Keep that format. Add the visitor sub-lines only.
Public site: `civtech.gov2.ro`.

## The rule

1. `docs/RELEASES.md` has one entry for each release, newest first.
2. When a release changes something that a visitor sees or can use, add one sub-line under the entry:
   `  - Vizitatori: <one sentence in Romanian>`
3. The sentence has at most 25 words, in the active voice and in plain words. It says what the visitor can now see or do.
4. The sentence has no internal names: no brief, ADR, session, file, function, commit, test or version alias.
5. When a release changes nothing for a visitor (refactor, tests, docs, internal data), write no sub-line.
6. Write the sub-line in the same commit as the release entry.

Examples:

```
- **v0.97.0** (2026-12-08): Pinz, the notes and highlights widget, on every page, from jsDelivr at `v0.1.0`.
  - Vizitatori: Poți face notițe și evidențieri pe orice pagină; ele rămân în browserul tău.
- **2026-12-09**: new county filter on the map; tests for the filter.
  - Vizitatori: Harta are acum un filtru pe județe.
```

The visitor line is in Romanian only in version 1. The technical text of the entry stays as your project writes it.

## Steps

1. Add the rule to your `CLAUDE.md`, next to your release rule (or in *Process notes*), in at most five lines.
2. Prepare `docs/RELEASES.md` as the section *Your project* says.
3. Backfill: add visitor sub-lines for the releases since 2026-12-01, from git and your activity log. Write a sub-line only where a visitor saw a change.
4. Do not publish anything new. gov2.ro decides how it reads the lines (from the Mac clones, or from a file that each site publishes). Zeus relays that decision later.
5. Commit this brief with the work.

## Report to Zeus (zeus-0812)

- The commit.
- The count of visitor lines that you backfilled, and one example line.
- Anything in the rule that does not fit your release practice.
