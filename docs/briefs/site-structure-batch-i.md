# Brief: structure batch I — per-locality routes

Date: 2026-11-29. Status: done on 2026-11-29; [report](../reports/site-structure-batch-i.md).
Authority: the owner asked on 2026-11-29 to profile Civia, orase-digitale and the romaniainteractiva.ro sub-sites.
Skill: `.agents/skills/profile-structure/SKILL.md`. Guides: `docs/STRUCTURE-PROFILER.md`, `docs/STRUCTURE-CURATION.md`.

## 1. Goal

Find the URL templates that open one page for one UAT, locality or county.
For each template, record the key, its mapping to SIRUTA (if the site gives one) and the coverage.
The consumer is the `ciulei` session: it links each UAT page of `uat-1-spec` to these pages.
`ciulei` does the crosswalks. This batch records only what each site declares or shows.

## 2. Read first

- `docs/BACKLOG.md` (section "Site structure and entity correspondences") and `docs/ACTIVITY.md`.
- `docs/reports/site-structure-batch-h.md`: the most recent batch. Use its layout for the report.
- The recipes `biografia-localitatii.json`, `cat-de-tare.json` and `ce-cumpara-primaria.json` in `data/taxonomy-v2/structura/recipes/`. They show SIRUTA slugs, local slugs and year parameters.
- `data/taxonomy-v2/colectare-interzisa.csv`. None of the hosts in this brief is in it on 2026-11-29.
- The saved documentation in `data/taxonomy-v2/observatii/documentare/` (see section 3).

## 3. Projects and leads

All leads come from saved documentation. None is a live observation.

| Slug | URL | Lead |
| --- | --- | --- |
| `civia` | https://civia.ro/ | llms.txt declares `/sesizare/{city-slug}` for 342 cities and `/sesizare/sector-{n}` for 6 sectors. The same path also holds category slugs (`groapa-in-asfalt`). APIs: `/api/public/sesizari`, `/api/v2/open311/requests.json`, `/api/v1/stats`. |
| `orase-digitale` | https://orase-digitale.ro/ | nicolaeurs.ro/llms.txt declares `/#city/{city-slug}` (fragment route), for example `#city/cluj-napoca`. llms.txt names a per-city dataset. |
| `romania-interactiva` and its 16 sub-sites | https://romaniainteractiva.ro/ | No route is known. `romania-in-puncte` (`/locale/`), `comasarea-comunelor`, `orase-vii`, `distanta-spital` and `harta-vaccinarii` are the most likely to have per-locality views. |

Get the 16 sub-site slugs from `intrari.csv`: every row whose `url` starts with `https://romaniainteractiva.ro/` and is not the root.

## 4. Order of work

1. **Offline first.** Run `profile_structure.py --offline` for every selected slug. Read the saved pages before you spend a request.
2. **Civia terms gate.** Before any other request to civia.ro, read `/robots.txt`, `/ai.txt` and `/legal/termeni`.
   If a rule forbids automated reading or reuse, stop all civia work. Report the rule and its text to the owner.
   Do not add a row to `colectare-interzisa.csv`. The owner decides that.
3. **Triage romaniainteractiva.ro.** For each sub-site, read the main page and its main script only.
   Record the grain of its detail view: `uat`, `locality`, `county`, `national` or `none`.
   Write a full recipe only for `uat`, `locality` and `county`. For the others, write one line in the report.
4. **Profile** Civia, orase-digitale and the selected sub-sites. Find the route, the key and the list that holds the keys.
5. **Measure coverage** from the site's own list (an index JSON, a CSV, a sitemap or a script literal):
   - the number of rows;
   - the number of rows with a SIRUTA field;
   - the number of rows with a county field;
   - the number of slugs that occur in more than one county.
   Keep the counts and up to three sample rows. Do not keep the full list.
6. **Write** the recipes, the report and the table for `ciulei` (section 7).

## 5. Limits

- Use at most 20 requests for `civia`, 15 for `orase-digitale` and 60 for all of romaniainteractiva.ro.
- Use at most 100 requests in total. Robots files, redirects and failed requests count.
- Use only the engine or a helper that calls `common.forbidden` and obeys robots rules. Log every request in `requests.jsonl`.
- Keep the engine's pacing (1 s per host), its 20 s timeout and its 2 MiB body cap.
  A larger page stays a partial read with the reason recorded. To raise the cap, ask the owner.
- Use no browser, no paid search and no credentials. Record each check that needs a browser as unchecked.
- Do not call Civia's `/api/mcp`. Send GET requests only. Read at most one page of any API list, with the smallest page size that the API accepts.
- On HTTP 401, 403, 429 or a challenge page, stop that host for the rest of the batch. Do not retry.

## 6. Rules for keys and data

- A name slug is a site-local namespace. Never derive SIRUTA from a name, even when the match looks certain.
  Backlog rule: "names cannot establish SIRUTA."
- Record a SIRUTA mapping only when the site's own data puts SIRUTA beside the slug (as Biografia does).
- Civia's `/sesizare/{slug}` holds two kinds of record: cities and categories. Give them two typed placeholders and two collections.
  Read the backlog item on pattern identity by URL template text first.
- Record the year, county code or language parameters of each template, with their format and the values that you saw.
- **Personal data.** Civia reports contain citizen text, photos and addresses. `romania-in-puncte` names mayors and candidates.
  Keep no person values. Take samples only from territory records (city, UAT or county pages), never from a report.
- Do not edit `intrari.csv`, `colectare-interzisa.csv`, `decisions.json`, the frozen pilot or any generated store.
- A sub-site that is not in the catalogue stays a draft note in the report. Do not add a catalogue entry.

## 7. Outputs

- One recipe for each profiled project in `data/taxonomy-v2/structura/recipes/<slug>.json`.
- `docs/reports/site-structure-batch-i.md` and `docs/reports/site-structure-batch-i/` with `evidence/`, `requests.jsonl` and `review.json`.
- In the report, one table for `ciulei`: template | key | SIRUTA mapping (yes, no, partial) | coverage counts | observed or declared | parameters | note.
- A backlog entry `[x]` for the batch, `[ ]` entries for each gap, and an activity entry with the measured request counts.
- Do not commit. The owner reviews the results first.

## 8. Acceptance checks

| Check | Passing evidence |
| --- | --- |
| `BI01-terms-gate` | The civia terms, ai.txt and robots results are in the report, before any other civia request in `requests.jsonl`. |
| `BI02-triage` | Every romaniainteractiva.ro sub-site has a grain and a reason. |
| `BI03-template-basis` | Each template is observed on at least one real page or response, or is labelled declared with its source. |
| `BI04-key-namespace` | Each key has a namespace. No SIRUTA binding comes from a name. |
| `BI05-coverage` | Each recipe with a list has the four counts of section 4, step 5, or the reason that it does not. |
| `BI06-no-person-values` | The evidence holds no citizen text, report photo, address or person name. |
| `BI07-budget-policy` | Request counts are within section 5. There are zero requests to forbidden hosts. |
| `BI08-replay` | `curate_structure.py apply` replays every new recipe from tracked evidence alone. `profile_structure.py --check` passes. |

Then run `python3 -m unittest discover -s scripts -p "test_*.py"`, `python3 scripts/validate.py` and `python3 scripts/build.py`.

## 9. Stop and ask

Stop and ask the owner when:

- a site's terms or ai.txt forbid automated reading or reuse;
- a host stops with 401, 403, 429 or a challenge page;
- a step needs a larger body cap, a browser or a budget above section 5;
- a step would change a spec, the recipe schema, the engine or a file outside section 7.

Report what you measured and what you assumed.
