# Brief: structure batch I2 — size exception, two large pages

Date: 2026-11-29. Status: ready for a Sonnet run.
Authority: on 2026-11-29 the owner said "raise the limit" for the two pages that batch I cut at 2 MiB.
Decision: spec `docs/specs/site-structure-profiler.md`, section 8 (the limits paragraph): one exact URL may have a size exception up to 10,000,000 bytes.

## 1. Goal

1. Add a size exception for one exact URL to the structure engine.
2. Read `romania-in-puncte` and `harta-notelor` in full, once each.
3. Find their per-locality route and key, as batch I did for the other sub-sites.

## 2. Read first

- `docs/briefs/site-structure-batch-i.md` and `docs/reports/site-structure-batch-i.md`. Its rules (sections 5 and 6) apply here too, unless this brief changes them.
- `scripts/structure_discovery.py` (`MAX_BODY`, `Transport.fetch`) and `scripts/profile_structure.py` (arguments, journal).
- `scripts/collect_docs.py`: `MAX_BYTES`, `HARD_MAX_BYTES` and the `max_bytes` path. Use the same rule, and import `HARD_MAX_BYTES` instead of a new constant.
- The inventory rows for the two pages in `data/taxonomy-v2/observatii/inventare/jurnal-cereri.csv` (lot I2, 2026-11-23).

## 3. Engine change

- Give `Transport.fetch` an optional `max_bytes`. Without it, the cap stays `MAX_BODY`. A value above `HARD_MAX_BYTES` or below `MAX_BODY` is an error.
- Add `--max-body URL BYTES` (repeatable) to `profile_structure.py`. It applies to that exact URL only, and never to a redirect target on another URL.
- The journal row of each request that uses the exception records `max_bytes`.
- `--import-saved` keeps its 2 MiB limit. Do not change it.
- Add focused offline tests: the default cap, a larger cap, the hard maximum, a value that is too large, and the exact-URL scope.
- Update `docs/STRUCTURE-PROFILER.md` (section "Run bounded discovery") with one example.

## 4. Requests

| URL | Measured size (2026-11-23) | `--max-body` |
| --- | ---: | ---: |
| https://romaniainteractiva.ro/locale/ | 2,115,832 | 2,500,000 |
| https://romaniainteractiva.ro/harta-notelor/ | 8,151,144 | 9,000,000 |

- Use at most 6 requests in total, robots files included. One full read of each page is the target.
- If a page is now larger than its value, record the truncation. Do not raise the value again; report it.
- The other limits of batch I section 5 apply.

## 5. Rules for the two pages

- `romania-in-puncte` carries the persons mark: names of mayors and candidates. Keep no person value in evidence, recipes or the report. Take excerpts from the router code and from field names only.
- `harta-notelor` has school names, not person names. Keep at most three sample rows, with names of places, not schools.
- If a page has SIRUTA beside the key, record the four coverage counts of batch I, section 4, step 5. Never derive SIRUTA from a name.
- If a page has no route, record its grain and the reason, as in batch I's triage.

## 6. Outputs

- The engine change, its tests and the guide line (section 3).
- A recipe for each page that has a route or a SIRUTA list: `data/taxonomy-v2/structura/recipes/<slug>.json`.
- A section "Batch I2" at the end of `docs/reports/site-structure-batch-i.md`. Put the evidence in `docs/reports/site-structure-batch-i/evidence/`, and append the requests to the batch I `requests.jsonl`.
- Flip the backlog item "Structure gaps (batch I): `romania-in-puncte` and `harta-notelor` exceed the 2 MiB body cap" to `[x]`. Add one activity entry.
- Do not commit. The Opus review commits.

## 7. Acceptance checks

| Check | Passing evidence |
| --- | --- |
| `BI2-01-cap` | The new tests pass. Without `--max-body`, the cap is 2 MiB. |
| `BI2-02-scope` | Only the two exact URLs use the exception. The journal shows `max_bytes` on those rows only. |
| `BI2-03-full-read` | Each page has a full read, or a recorded truncation. |
| `BI2-04-no-person-values` | No mayor or candidate name, and no school name, is in the evidence or the recipes. |
| `BI2-05-replay` | The new recipes replay alone and with all others. `profile_structure.py --check` passes. |

Then run the full unit suite, `python3 scripts/validate.py` and `python3 scripts/build.py`. Restore timestamp-only changes in `site/`.

## 8. Stop and ask

Stop and ask when a page needs more than 10,000,000 bytes, a browser, or more than 6 requests. Stop and ask when a step changes another spec rule.
Report what you measured and what you assumed.
