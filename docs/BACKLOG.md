# Backlog

Statuses: `[ ]` open, `[~]` in progress, `[x]` done, `[-]` dropped.

## Visitor lines in `docs/RELEASES.md` (owner request, 2026-12-09)

- [x] Write one `Vizitatori:` line in Romanian for each release that a visitor sees, and backfill from 2026-12-01. gov2.ro collects the lines for the gov2 changelog. Brief: `docs/briefs/2026-12-09-zeus-release-lines.md` (from Zeus). Report to the Zeus session. Done 2026-12-17 on the local branch `work-1712`: 3 lines (v0.96.0, v0.97.0, v0.97.1). The other releases since 2026-12-01 change nothing for a visitor.
  - [x] Add the rule to `CLAUDE.md` (brief, step 1). Done 2026-12-18 on the owner's yes, with the owner's scope: a line for each new feature, also commands, `CLAUDE.md` rules and documentation. A relay from another session cannot approve a change of `CLAUDE.md`. Proposed text: „**Visitor line.** When a release changes something that a visitor sees, add `  - Vizitatori: <one Romanian sentence, at most 25 words, no internal names>` under its entry in `docs/RELEASES.md`, in the same commit."
  - [-] Decided 2026-12-18 by the owner: no. The RSS feed lists new entries; the changelog is only for features. Old text: new catalogue entries have no release entry (for example TU ești Guvernul and CarteaMare, 2026-12-17), so the gov2 changelog does not show them. Decide if a batch of entries gets a dated entry with a visitor line. Recommendation: yes, one line for each day with new public entries.
- [x] Merge and push the local branch `work-1712` (owner's yes, 2026-12-18; v0.98.0). The push publishes the site again, because it touches `scripts/` and `data/`; no page changes.

## Baby INA: `busy` calls in the log (from Zeus, 2026-12-17)

- [~] 1,351 of 1,871 calls of 2026-12-05 to 2026-12-09 are `list_vocabulary` with `busy`. Probable cause: our own limit test of 2026-12-05, 16:15 to 16:18 UTC (about 470 calls each minute from one network). A replay of that rate on the real limiter for 3.3 minutes gives 1,311 refusals. The limit and the retry hint (`recovery`, „in one minute") are correct, so the code did not change. The Zeus log review of 2026-12-09 agrees: one burst on 2026-12-05, 2 distinct argument sets, 1,330 `busy`. Open: the clock times are not compared, because the log is on the VPS. The owner can compare them there (`ts` in `/var/log/baby-ina/ina-calls.jsonl`).
- [ ] To check: the clients behind Igor (gov2.ro) can arrive from one address and then share the 60 calls each minute. Not measured.

## Bugs

- [x] `validate.yml` fails since at least 2026-11-24 on one test: `test_data_cards.ValidateScript.test_an_error_fails_the_publication_gate_and_names_the_line`. The workflow sets `GITHUB_ACTIONS`, so `validate.py` prints a GitHub annotation. The test expects the plain format `fise-date.csv:3: error: …`. Fixed 2026-11-28: the test removes `GITHUB_ACTIONS` from the environment of the script. Seen in runs 45389824682, 45652556845 and 46178499864.

- [x] `validate.yml` fails on `main` since `textdelege` is hidden (PR #13). Five unit tests use its fixture data-set card: `test_data_cards.Build` (2), `Checks.test_the_fixture_cards_are_clean`, `ValidateScript.test_the_fixture_cards_pass_the_publication_gate`, and `test_taxonomy_v2.RelationToData.test_validate_warns_when_a_fara_date_entry_has_extracted_fields_and_does_not_fail` (it counts warnings; the three `textdelege` question warnings change the count). The browser check „an entry with a card and no inventory shows the card” fails for the same reason. Fix: move the fixture card to a visible entry, and count only the warning under test. Seen in runs 47700147501 (PR #17) and the last `main` run before it. Fixed 2026-12-05 (PR #15, commit `fae0505`): the fixtures set the state of their own entry, and the warning test compares with the unchanged data.

## Pinz notes widget — 2026-12-07

- [x] Install Pinz, the notes and highlights widget (owner request, 2026-12-07). Features: a comment on a page, a comment on a page element, and text highlights (penciled.org). Done 2026-12-08 after the brief `docs/briefs/2026-12-08-zeus-pinz-cdn.md`, which replaces the copy of `dist/` with a CDN install:
  - The pages load `https://cdn.jsdelivr.net/gh/pax/pinz@1/dist/pinz.js` with `data-site="civtech"`, `data-root="main:not([hidden])"` and `data-email="cancelarie@gov2.ro"`. There is no `site/pinz/`.
  - `common.PINZ_VERSION` holds the version. `common.with_pinz()` writes the tag into `site/index.html` (so also the entry pages), the archive pages, the `/date/` pages and `/entitati/`. An update is a change of the constant and a build.
  - `app.js` calls `window.Pinz && window.Pinz.refresh()` at the end of `renderView()`.
  - Never change `data-site` or `data-root`: a change orphans the notes of every visitor.
- [x] The push that deploys Pinz on civtech.gov2.ro. Checked 2026-12-17: the live home page loads `pinz@1` from jsDelivr.


## cinecastiga — 2026-12-07

- [x] The owner accepted `cinecastiga` (cinecastiga.ro, proiect) on 2026-12-07. It is `acceptat` and on `main`.
- [ ] Its session ran no check of the mention search results. Review the 22 cinecastiga rows in `observatii/mentiuni.csv` (column `editor`).

## gov2.ro dashboard — 2026-12-06

- [x] `site/summary.json` for the gov2.ro dashboard (brief: [`briefs/2026-12-06-summary-json.md`](briefs/2026-12-06-summary-json.md)). Built 2026-12-06 in `build.summary`; committed 2026-12-07 on the branch `summary-json`, not released.
- [x] The owner merged PR #19 (`summary-json`) on 2026-12-07. `https://civtech.gov2.ro/summary.json` is live (HTTP 200, JSON).
- [ ] `STATUS_LABELS` in `build.py` repeats `STATUS` of `app.js`. Merge them if a third place needs the labels.
- [ ] `analyses` has no date of the publication itself, only `added`. Add one when the catalogue has a trustworthy date.


## Site check — 2026-12-07

One Chrome load of each catalogue URL, a screenshot, and a Sonnet review. Results: `docs/reports/site-check-2026-12-07.csv`.
- [x] `stare` set for 17 entries (14 `offline`, 3 `arhivat`; the reason and the date are in `nota`). `hoover`, `banii-nostri` and `statul-digital` are also `ascuns`.
- [x] `banii-nostri` (Cloudflare 521 in two checks) and `statul-digital` (HTTP 410, „Acest proiect a fost retras”): `offline` and `ascuns`, and their data-set cards S007, S052 and S053 are removed. The owner decided on 2026-12-07.
- [ ] Waits for owner: `hoover` is hidden. The owner wrote „putem șterge”. Delete the row (and its relation in `relatii.csv`, the questions Q168–Q169, and `rezultate.csv`), or keep it hidden. The two accepted questions give 2 new `validate.py` warnings until then.
- [ ] Waits for owner: `testvot` shows the Vercel page „This deployment is temporarily paused” (HTTP 402). It is `offline` now. Ask the author (Median Research Centre) if it returns before the next election.
- [ ] Waits for owner: stale, but still on line (no change made): `monitor-social` (data from 2023), `votdiaspora` and `votez-info` (still about the 2025 presidential election), `apti-unelte-democratie` (an article of 2014), `civicom` (every event slot says „În curând”).
- [ ] `ro-alert` (lab.gov2.ro): the data stops at 2026-08-31. Tell the owner of the gov2 project.
- [ ] **Civic figures: a fetch script and a dashboard on civtech.gov2.ro** (owner, 2026-12-07). A script fetches the current headline figures from all catalogue sites that publish them. A dashboard page on this site shows them, grouped by project, with the source, the period and the date of the reading. Start from `docs/reports/civic-figures-candidates-2026-12-07.md`. Rules: one machine-readable source for each figure (JSON, CSV, API or MCP); `common.forbidden()` before every request; each fetch isolated, so a failing site keeps its last figures with their date. Decide first: does the script share code with `prometeu/tools/build_pulse.py` (the `civic` block of gov2.ro), or does gov2.ro read the output of this script? One collector is better than two.
- [ ] Rerun `profile.py --force` later: `profil.csv` is from October for 157 entries. The manual `stare` wins in the build, so the site is correct now.

## Editor flags: featured, notes and a hidden rank — 2026-12-06

Waits for owner: the owner wants to mark some entries "featured", write notes, and give each entry a hidden rank that feeds the "Relevanță" sort. Not now; the owner will say when.
- Input: the owner's marks of 2026-12-07 are in the column `nota` of `tmp/civtech.gov2.ro - proiecte.csv` (an export of the v1 Sheet tab, not tracked): `featured` on 12 entries, ranks `x2` to `x5`.
- [ ] Decide the storage. A column added by hand in the Sheet tab `v2-intrari` breaks `sheets.py pull` and `push` (row 1 must equal the schema headers). A new column needs the schema (`schema.json` headers, `common.py`, `build.py`, `DATA-SCHEMA.md`) and then a Sheet push. A separate Sheet tab keyed by `slug` needs no schema change but needs a loader.
- [ ] Featured flag: a column and a "featured" filter or section on the site, if the site must show it.
- [ ] Hidden rank: a numeric editor column, never shown. `score` in `build.py` (activity 30, reach 25, volume 15, longevity 15, documentation 15) would add it or use it as a tie-break. Decide the weight first.
- [ ] Notes: `nota` already holds editor notes and syncs; the owner uses it now.

## External review of `/date/` and the taxonomy — 2026-11-23

Source: „Revizie: awesome-civtech-ro și civtech.gov2.ro/date” (23 Nov 2026, 7 pages, counted at commit `7b476a5`), sent by [eek](https://github.com/eek) — thanks, local copy `tmp/261123/Revizie civtech.gov2.ro_date.pdf` (not tracked). It also summarises two other model reviews (Gemini, GPT); their full answers are not in this repository.
Main claim: the data part serves the cataloguer, not the visitor. Each item below is a proposal; the owner decides. Items 1–3 change specs (`DATA-SCHEMA.md`, `docs/specs/taxonomy-v2.md`) and need a brief first.

The five changes, in the review's order:
- [~] 1. A card for each data set, not for each field. Spec accepted 2026-11-23: [`docs/specs/data-set-card.md`](specs/data-set-card.md). File `integrare/fise-date.csv`. Note: `source_row` and `risk_score` belong to `achizitii-directe-ti-2026`, not to SICAP.ai. For each project: the data set, its provider, what one record is, the period, the access (web, CSV, API) and the identifiers with their role. The raw fields (10,212 since v0.83.0) move to a technical view and stay as evidence. Start with procurement and companies. Example (SICAP.ai): `Cod CPV` goes into the summary, `source_row` stays technical, and `risk_score` needs a note on how it is calculated.
  - [x] Build: [brief](briefs/data-set-card-build.md). Done 2026-11-23 (v0.86.0): parts A to F, reviewed and merged. No card row in the real file.
  - [ ] Optional second step: schema.org `Dataset` JSON-LD for each card on the entry page (spec section 5). Not built.
  - [x] Owner: decide the 96 `propus` `date_din` rows (31 entries) before the pilot. Done 2026-11-23 (v0.86.1): 93 accepted, 2 rejected (L258 Dignitas, L276 Europa Liberă), L385 split into QS, THE and ARWU. Review list: [`docs/reports/date-din-propuse-2026-11-23.csv`](reports/date-din-propuse-2026-11-23.csv).
  - [ ] Owner: the three provider rows still `propus` in `furnizori.csv`: `presa-comunicari-oficiale`, `dignitas`, `europa-libera-romania` (no accepted relation uses them).
  - [x] Pilot cards, procurement and companies: [brief](briefs/data-set-card-pilot.md). Done 2026-11-23 (v0.87.0, reviewed and merged): 53 cards `propus` for 15 entries, all in `fise-date.csv`; five `date_din` rows and one provider row proposed for `romania-transparenta`.
  - [x] Owner: accept the recommended pilot rows. Done 2026-11-23 (v0.88.0): 34 cards `acceptat` in `fise-date.csv` (the public site shows them); the relations L448–L452 of `romania-transparenta` and the provider `consiliul-concurentei` `acceptat`. Column `decizie` of [`docs/reports/fise-date-pilot-2026-11-23.csv`](reports/fise-date-pilot-2026-11-23.csv) records the 40 rows.
  - [ ] Owner: check the other 18 pilot cards, still `propus`. To check (13): S008 S011 S013 S020 S023 S026 S027 S028 S031 S032 S033 S036 S037 (S052 was removed on 2026-12-07 with its entry). Recommended to stay `propus` (5): S015 S018 S019 S024 S025. The column `motiv` of the review list gives the reason for each row.
  - [x] Write the card „Ajutoarele de stat” of `romania-transparenta`. Done 2026-11-23: S054, `propus`.
  - [ ] Owner: accept S054 „Ajutoarele de stat” (`romania-transparenta`).
  - [ ] Owner: decide the open cases of the pilot (`docs/ACTIVITY.md`, entry of 2026-11-23, pilot): the cards of `data-expertforum` without `inregistrare` or sheet; the sets of `igov`, `ce-cumpara-primaria`, `romania-transparenta` without a provider in the evidence.
  - [x] Display: a key variable of the form `<sursa_id>#<path>` showed the raw path, and an empty `inregistrare` showed „o înregistrare:”. Fixed 2026-11-23 (v0.87.0): the label is the field name of `campuri.csv`; an empty record is not shown; a repeated evidence host gets a number („host (2)”).
- [ ] 2. Two clear ways into the catalogue: by subject and by source institution (`date_din` relations: 217 relations, 90 providers; INS 31, Eurostat 15, MF 12, MO 9, ONRC 7, SEAP 7, AEP 7, ANAF 6). Direct matches come first. The review says that the „Relevanță” score (visibility, sitemap volume) does not tell who uses ONRC data.
- [ ] 3. Entity search („Entități între proiecte”) on CUI, SIRUTA and EUID only:
  - local IDs (`cat-de-tare:legacy-row`, `monitorsafe:proposal:slug`, `banii-nostri:purchase:daid`) move to the project page;
  - show the role (contracting authority or supplier) and the date or reference year of each record;
  - show the confirmed identity apart from the link state; a link built from a pattern and not checked reads „Caută în [proiect] →”, not „înregistrare observată”;
  - a CUI–EUID link needs a correspondence table with a source;
  - optional: a search by name for the large institutions (people know „Ministerul Afacerilor Externe”, not 4266863).
- [ ] 4. An automatic, bounded freshness check: a rotating batch of links and sources, weekly, in GitHub Actions; failures go to the review queue. Paid search stays manual. Show three dates on each card: last link check, last source observation, last editorial check.
- [ ] 5. A one-minute correction (the entry prefilled, the source link, the corrected claim, short evidence; not the 34-column CSV) and one current editing guide. Fix the contradiction: the main README says `integrare/` is the public source; `data/taxonomy-v2/README.md` still calls it a review copy. The contradiction is fixed on 2026-12-17 (branch `work-1712`): the introduction of `data/taxonomy-v2/README.md` names `integrare/` as the public source. The correction form and one current guide stay open.

Taxonomy (proposal: six facets; `intrari.csv` from 34 to about 15 columns):
- [ ] Domeniu: one column for the 13 subjects, the first one is the main subject (merges `subiect_principal` and `subiecte`, which hold the same 13 values).
- [ ] Teme: about 25 controlled labels (the merge list is in the review, p. 5). A rare label (28 of 61 have 3 projects or fewer) becomes a search synonym (`alternative_ro`) of the nearest label. Rule: a label becomes a filter at 4 projects or more. „Legea 544/2001” stays a label of its own.
- [ ] „Ce poți face”: 8 actions, from `functionalitati` and `formate` (they overlap).
- [ ] „Despre cine”: about 15 institutions, from an extended `institutii_vizate` (used on 48 entries today).
- [ ] „Date de la”: the providers of `furnizori.csv`, from the `date_din` relations, as a filter.
- [ ] „Acoperire și stare”: national, local or international, plus county or locality; active, in progress or archived. `maturitate` has two values in practice (77 of 86 are „operațional”).
- [ ] Remove: `scopuri` („informare” on 68%; „anticorupție” and „pregătire pentru riscuri” move to Teme), `tehnologii` (AI and MCP move to Teme), `tip_organizatie` (organisation cards only), `detaliere_date` and `relatie_date` (move to the data-set card).
- [ ] EuroVoc: keep the 22 proposed mappings as export metadata and do not extend them until a partner asks (the two other reviews disagree: remove or keep).

Maintenance:
- [ ] Repository size: 67 MB, with generated artefacts and caches in Git. Remove the frozen v1 files of `data/` when the rollback is no longer needed (owner decision).
- [ ] Documentation for contributors: `DATA-SCHEMA.md` (193 KB) and `BACKLOG.md` (134 KB) are reference material, not a guide.

Usability tests on `/date/` (give the three tasks to a few people and watch the clicks):
- [ ] Find a tool for direct purchases (achiziții directe). How many clicks? Do the field details help or confuse?
- [ ] Find who really uses ONRC data. Do you trust the list? Do you understand where it comes from?
- [ ] In „Entități între proiecte”, search a known CUI. Do the results make sense, do the links work, what does „corespondență confirmată” mean?

Keep (the review's three strengths): the static site with no server and no keys, tested before publication; the honest methodology („prima urmă observată” is not the launch date, HTTP 200 is not current data, `colectare-interzisa.csv` is respected); the explicit coverage states and evidence pointers.

## New entries — 2026-11-23

- [x] Owner: decide `acceptat` for `palavre`, `ineter`, `igov-analiza-presei`. Accepted 2026-11-23 (v0.83.0).
- [x] Coordinator: run `collect_docs.py`, `inventory.py` and `inventory_report.py` for the three slugs after the merge. Done 2026-11-23: 15 requests, no structured source.
- [ ] Owner: `palavre` takes official communications from `ineter`. No predicate fits; decide whether to add one.
- [ ] Search for `igov-analiza-presei` returned 0 rows (query used the name and the author). Run again with a better query if the owner wants mentions.
- [ ] Serper has no credits; Brave was used.

## Section „Analize & investigații” — 2026-11-18

- [ ] Validate two entry pages (one project, one organisation) in the Schema.org validator and the Google Rich Results test. Not done in v0.79.0 (no external service used).
- [x] `CLAUDE.md` still describes the entry as a drawer in places and lacks `scripts/test_entry_page.py` and `scripts/entry_page.py`. The brief asks for the update, but the executor may not edit files outside `site/`, `scripts/` and `docs/`: the coordinator updates it. Done 2026-11-18.

- [x] Add the section code `publicatie` and move 13 entries (brief `docs/briefs/publicatii-section.md`). Tab, archive, stubs at the old `/resursa/` addresses, `llms.txt` and tests done 2026-11-18. Not committed: the owner reviews first.
- [x] Owner: accept `hack-for-facts` and `marius-comper`. Accepted 2026-11-18.
- [ ] `form.py`: `KIND_SECTION` and `data/form-v2.json` (`kind_section`) send a proposed `publicatie` to `resursa`. Decide whether it goes to `publicatie`. Change both files together, then run `form.py --write-map`.
- [x] The feed lists every section (owner, 2026-11-18). An entry that left `proiect` keeps its old GUID; the entries that left `resursa` were never in the feed.
- [x] `MOVED_FROM_RESURSA` became `MOVED` (slug → old section), so a move from any section gets a stub. 12 entries moved from `proiect` on 2026-11-18.
- [x] Search: the box suggests filters only; matches in the other tabs show as a line of counts above the results (owner, 2026-11-18).
- [x] SEO step 1: `sitemap.xml` (home, 4 archives, one URL per entry; no stubs, no `noindex` pages) and `robots.txt`. Done 2026-11-18.
- [x] Owner: register civtech.gov2.ro in Google Search Console and Bing Webmaster Tools, and submit `https://civtech.gov2.ro/sitemap.xml` (done 2026-11-18). Then record what is indexed, as the baseline.
- [x] Decide whether `/date/` stays `noindex` (owner, 2026-11-19: it does not; v0.81.0) (`scripts/templates/inventory*.html`). It is public since 2026-10-26, but its pages ask search engines not to index them, so the sitemap leaves them out.
- [x] SEO steps 2–3: JSON-LD per entry (type by section) and breadcrumbs; the whole entry in the static HTML (v0.79.0, brief `docs/briefs/entry-page.md`).
- [x] Entry as a full page, not a drawer over the list (v0.79.0) (owner, 2026-11-18). Each entry already has its own address, and the drawer holds a lot: description, links, attributions, data sources, inventory, related entries. Revisit the layout of the entry at the same time. Keep the keyboard navigation (`j`/`k`, `Esc`) and the old `?p=<slug>` links. Related: the SEO work (sitemap, JSON-LD, the full entry in static HTML), not yet briefed.
- [ ] Header at 1024–1279 px: the four tabs leave the search box about 40 px wide and cut the title. Measured 2026-11-18 at 1024 px; the fourth tab caused it. Options: shorter tab labels at that width, or the search as an icon that opens.

## Local reporting platforms (sesizări) — 2026-11-16

- [x] Audit `functie:sesizare` (2026-11-16): 10 entries carry it. 5 are local (`bucuresti-help`, `bucuresti-verde`, `onesti-city`, `oradea-city-report`, `vocea-cartierului-tau`). The filter `cap=functie:sesizare` with `coverage=local` already returns exactly those 5. A keyword scan of the other entries found no missed local reporting platform.
- [-] Split `functie:sesizare` by recipient (concept A: authority, public, organisation). Dropped for now: the three odd entries are national (`radar-digital` reports to social networks, `votcorect` answers election questions, `piata-de-spaga` is blocked and unread), so the local filter already excludes them. Reopen when more than about 15 entries carry the tag, or when a national filter needs the split.
- [x] Onboarded `civia` and `civiti` as `propus` (2026-11-16, owner said yes). Original note: `civia.ro` (independent, all 41 counties and Bucharest, 933 reports sent, Open311 API and open data, takes donations; the site names no operator) and `civiti.ro` (Bucharest only, built by one person, source code on GitHub). Run `/add-new-url` for each.
- [x] `oradea-city-report` and `domnule-primar` keep their tags (2026-11-16, owner decision): the default view hides inactive entries, so they do not show. Check `civictech_original` of `oradea-city-report` (the city hall's own page) only if the owner asks.
- [x] Shortcut „Sesizări locale” (`cap=functie:sesizare&coverage=local`) in the sidebar and the chips row of the projects tab (`LOCAL_REPORTS`, `presetChip` in `site/app.js`; 2026-11-16). Browser-checked at 1400 and 390 px; `check_preview.py` 145/145. It shows 6 entries and leaves out the inactive `oradea-city-report`, which stays tagged `functie:sesizare` (the default view hides inactive entries). Commit `site/index.html` after the next real build, because `build.py` rewrites its `?v=` hashes.
- [x] `civia` (national, with `detaliere_date=localitati`) is in „Sesizări locale” (2026-11-16, owner decision): the shortcut uses `coverage=local,national-local`. No taxonomy change: `national-local` is an existing coverage group.
- [ ] Not onboarded, on purpose: `volalert.ro` (ECOVOL Ilfov S.A., a company with municipal partners, Voluntari), My BrasovCity (Brașov City Hall), the app of ADP Sector 1, the reader map of HotNews. All are official or commercial, not independent. Add one only if the owner wants official tools too.

## România Interactivă tools — 2026-11-06

- [x] Owner: publish the 30 entries from România Interactivă (2026-11-06): all `acceptat`, in bulk, without a review one by one and without search results.
- [ ] Owner: review the 31 proposed rows in `furnizori.csv` (`stare=propus`, 2026-11-06), and accept them. Three rows have an empty `tip` (Dignitas, Europa Liberă România, Site-urile clasamentelor universitare). Their `nota` says what to check.
- [ ] Owner: decide the four vocabulary proposals in `integrare/propuneri-vocabular.csv`: `subiect:mobilitate-transport`, `subiect:discurs-politic`, `subiect:conditii-de-viata`, `institutie:guvern`. The entries use a provisional subject.
- [x] Portal page lists its tools: `partsHTML` in `site/app.js` reads `parte_din` in the inverse direction (2026-11-06).
- [ ] Run the search for the 30 entries. The owner skipped it for the publication of 2026-11-06, so these entries have no mentions. Serper answered „Not enough credits” on 2026-11-06 (30 requests, 0 results, `mentiuni.csv` unchanged). Top up the credits, then run `uv run scripts/search.py --only <30 slugs>` (about 0.20 US dollars; the dry run shows 48 Serper and 30 Brave requests at most). Then report the kept results per slug.
- [ ] Check the portal periodically for new tools (24 dated tools since 2026-10-10).

## transparenta-eu reassessment — 2026-11-02

- [x] Reassess `transparenta-eu` (production, dev site, public repositories). [Brief](briefs/transparenta-reassessment.md). Done 2026-11-02 (branch `transparenta-eu`): two accepted providers (L230 ANAF, L231 Ministerul Finanțelor), ten open dev-only provider items (D240–D249), ten open classification items (C024–C033), `ai/pnrr-parameters.json` and `api-guide.md` admitted (35 → 60 field records, 4 → 6 sources). 10 requests to the two hosts, 3 to GitHub.
- [ ] Owner: review D240–D249 (providers that only the dev site or the repository names). Accept them when the dev surface ships. D244 (MIPE) may be accepted earlier if a production `/pnrr` page shows the source line: one browser render of that page would settle it.
- [ ] Owner: review C024–C033 (classification of the live site). C027 removes three dev-only subjects and themes from the live entry. C024, C025, C028 and C032 add what the production site shows. C026, C030 and C031 need a live proof first.
- [ ] Structure profile of `transparenta-eu` (the pilot report `docs/reports/site-structure-pilot/` stays frozen): it should list `/pnrr`, `/map`, `/charts`, `/primarie` and `/provocare`, and the PNRR parameters schema. Add them with a recipe after the owner decides C024–C033.
- [ ] Recheck the dev-only features when dev ships: national budget, SEAP procurement, companies, public enterprises, NGOs, legislation, justice (courts), elections, INS statistics. The dev `llms.txt` already lists `/national-budget` and `/public-enterprises`; no `ai/*.json` schema exists for them yet. Then read `llms.txt`, `ai/index.json` and the sitemap again, and add the new schemas.
- [ ] Periodic check (monthly, or when the owner asks): read the production `llms.txt`, `ai/index.json` and `sitemap.xml` of `transparenta.eu` and compare them with the last read (`observatii/inventare/`). A new path or schema means that a dev feature reached production. Then run the recheck of the dev-only features above, and propose the open D240–D249 and C024–C033 items again if the evidence changed. Three requests per check; call `common.forbidden` first and log them in `jurnal-cereri.csv`. Added 2026-11-02 at the owner's request.
- [ ] Reader for `api-guide.md`: the `markdown` reader finds only pipe tables, and the guide lists parameters as bullets. It adds 0 field records; its parameters repeat the `ai/*.json` schemas. Write a reader only if a guide has data that the schemas lack.
- [ ] The owner may want the dev home page retained as documentation (`collect_docs.py --import-saved` with the dev address). Not done: it would mix dev facts into the profile of the live entry (see the activity entry).
- [ ] Other public repositories of the project's author: `transparenta-eu-ins-loader`, `hack-for-facts-eb-maintenance`, `transparenta-eu-server-migration`. Not read. The scraper repository is not public.

## Deployment cache — 2026-11-02

- [ ] Owner, later: purge the Cloudflare cache of `civtech.gov2.ro` after each deploy. Measured on 2026-11-02: HTML and `data.json` are not cached by Cloudflare (`cf-cache-status: DYNAMIC`; GitHub Pages sends `max-age=600`). CSS, JS and images are cached, and Cloudflare tells browsers `max-age=14400` (4 h). CSS and JS carry `?v=<hash>`, so the real gap is the files without a version (`img/`).
      1. Owner: create a Cloudflare API token with the permission *Zone → Cache Purge → Purge*, limited to the zone `gov2.ro`. Add the repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ZONE_ID`.
      2. Add a step after `deploy-pages` in `pages.yml`: `POST /zones/$CF_ZONE/purge_cache` with `{"hosts":["civtech.gov2.ro"]}`. Purge by host, not everything: the zone also serves other subdomains (for example `ins.gov2.ro`). The step checks the token in its script and skips without it (a step `if` cannot read `secrets`).
      3. Owner, optional: Cloudflare → Caching → Configuration → *Browser Cache TTL* = „Respect Existing Headers”. A purge clears the Cloudflare cache only, not the copies in browsers.
      Not fixable here: the 10-minute `max-age` of HTML comes from GitHub Pages.

## CI — 2026-11-02

- [x] Defect: `validate.yml` fails on `main` since 2026-10-31 (run 41209080813; the last success is 41108006979, 2026-10-30). Three checks fail, the same in each run: `test_profile_structure.Engine.test_seed_pilot_is_idempotent_and_has_no_owner_decisions` (error), `test_inventory_datasette.TrackedBaniPartide.test_no_request_was_made_to_a_listed_host_and_the_inventory_keeps_no_value_of_a_row` (failure), and the browser check „topic ancestry subiect:acces-informatii ⊇ subiect:legea-544-2001” of `check_preview.py`. They also fail locally on `b9612a7`, before the views by source. `pages.yml` still deploys.
      Done 2026-11-02 (branch `fix-ci`) for two of the three: the pilot check (`check_structure_pilot.py`) now finds an inventory source by its ID, because commit `5568d69` shifted the list indexes; `check_preview.py` now picks a topic child that has a visible entry, because `b707114` hid `accesinfo` and left only an archived entry.
      Done 2026-11-02 for the third: `test_no_request_was_made_to_a_listed_host...` failed on two browser requests to `hotarari.ro` (lot F, 2026-10-30: a GET with HTTP 403 and a Cloudflare challenge POST with HTTP 200). The host was listed on 2026-10-31 (`5568d69`). The test now compares each request with the `data` of the listed host: any request before that day is allowed, only a 403 on that day, and nothing after it. Two mutations (a later request, a 200 on the listing day) fail the test.

## Views of the projects by source data — 2026-11-02

- [x] Four static pages beside `/date/lista/`: `/date/furnizori/` (providers of `date_din`, normalised by the new hand-edited `furnizori.csv`), `/date/formate/` (five kinds of source format), `/date/licente/` (declared licences) and `/date/gazde/` (hosts shared by two or more entries), with one view switcher. [Brief](briefs/source-views.md).
      Done 2026-11-02 (branch `source-views`): 0 requests. A: `furnizori.csv` with 58 proposed rows (all `propus`) and its checks in `validate.py`. B to E: the four pages. F: links from `/date/` and from each `/date/<slug>/`.
- [x] Owner: review the 58 rows of `data/taxonomy-v2/furnizori.csv`. Done 2026-11-02: the owner accepted all rows that have a `tip` (57) and renamed `seap-sicap` to „SEAP (e-licitatie)”.
- [x] `/date/furnizori/` matrix (owner, 2026-11-02): short provider names in the headers (`nume_scurt` in `furnizori.csv`, derived by `common.provider_short_name`), a background on the checked cells (`--mark-bg`), a pivot (providers in rows) beside the entries-in-rows matrix with a toggle, every provider in both (not the top 12), a full-width frame with a sticky header and first column, and sortable tables (`site/inventory-tables.js`, class `ov-sortable`) on the matrix, `/date/lista/` and `/date/formate/`. Done 2026-11-02 (branch `provider-matrix`): 0 requests.
- [x] `/date/furnizori/` follow-up (owner, 2026-11-02): the count and the sort mark on one line with the header name; entry names on one line, trimmed, with the full name in `title`; a grouped start order on both axes (`inventory_views.grouped_order`: more providers or entries first, then neighbours with the same marks) and a „Furnizori” count column; a jump list to the matrix and to each provider type (`ov-toc`); the entry icon (`img/icon/`, 16 px, on the text line) before every entry name on the pages of `/date/`. 0 requests.
- [ ] Owner idea (2026-11-02): a home page and an image (logo or favicon) for each data provider in `furnizori.csv` (for example new columns `site` and `imagine`), shown on `/date/furnizori/` like the entry icons. It needs one request per provider site through `common.forbidden`, or the owner gives the addresses. Write a brief first.
- [ ] Owner: give a `tip` to „Presă și comunicări oficiale (nespecificate)”, or remove the name from its `date_din` relation. The row stays `propus`: an accepted row needs a `tip`, so it shows as „Neclasificat”.
- [ ] A form for `furnizori.csv` in the review interface (`scripts/review_ui.py`), if the owner wants more than a bulk acceptance in the file. Not built: the owner accepted D189–D210 in bulk.
- [ ] A Sheet tab for `furnizori.csv` (`sheets.py`), only if the owner asks.
- [ ] Owner idea (2026-11-02): a view `/date/complexitate/` that sorts the entries by the size of their data: the count of variables, the count of sources and, later, the estimated total volume of data. Assessment (Opus, 2026-11-02):
      1. **Variables and sources: cheap, no requests.** `campuri.csv` and `seturi-date.json` hold the counts today: field records, distinct field names, groups reached, families reached, sources and source formats per entry. One sortable static table like the other views. Caveat: a count measures what the inventory read, not the data. An API whose schema we read gives many fields; a CSV gives its header only. Show the inventory state (`completitudine`) next to each row.
      2. **Volume: a new measurement, with a basis on each value.** Three kinds of evidence, by cost:
         - declared counts already in the inventory: the table rows of a Datasette base (`randuri`), the INS metadata, the data set facts. No request. Coverage is low (about 10 entries).
         - measured file sizes: `octeti` in `jurnal-cereri.csv` for the files we already fetched, or a `HEAD` request (`Content-Length`) for each file source. This needs one request per source through `common.forbidden`, a budget per entry, and a log row.
         - API totals: many APIs return a total count in the first page (`total`, `count`, a `Content-Range` header). This needs one request per collection, and the terms of some sites forbid it.
      3. **What to store:** a key `volum` on each source in the inventory: `{octeti, randuri, baza: declarat | masurat | estimat, la}`. An entry total is the sum of the known values and says how many sources have none. Never show a total as complete when one source has no value.
      4. **Limits:** single-page apps and sites that only render results on request have no knowable total; the row says „necunoscut”. A sum of bytes across CSV, JSON and a database is not comparable; sort by rows when rows are known, and show bytes as a second column.
      Cost estimate: part 1 is a short brief (one page, tests, like `/date/formate/`). Part 2 is a separate brief with a request budget and an owner decision on which hosts to measure: roughly one source format reader change, one new inventory key, and one request per file source (about 230 sources today).
- [ ] Licence names on `/date/licente/` are shown as the sources write them. Three names stand for CC BY 4.0 (`https://creativecommons.org/licenses/by/4.0/`, `CC Attribution 4.0 License`, `CC BY 4.0`). Decide one normalisation rule, with the owner, before the page merges them.
- [ ] Measure the declared period and geographic level of the sources again when more sources than the seven INS metadata sources declare them. Then decide whether a view by period or level is worth a page.
- [ ] `docs/briefs/source-views.md` says that `publish_variable_pages` skips the slug `lista`. The code raises `ValueError` (tested). The build keeps the error for all five reserved slugs: a collision should stop the build, not hide a page.

## Site structure and entity correspondences — 2026-10-30

- [x] Formalize the separate structure profiler and prepare a four-project pilot. [Spec](specs/site-structure-profiler.md), [brief](briefs/site-structure-pilot.md). Defines collections, page patterns, API operations, identifier namespaces and roles, evidence, and proposed record correspondences.
- [x] Execute the pilot for `transparenta-eu`, `sicap-ai`, `registrul-firmelor` and `romania-transparenta`. [Report](reports/site-structure-pilot/README.md): 14 collections, 19 page patterns, 16 API operations (five tested), seven real record samples, two proposed correspondences and one territory relationship. 44 charged requests, zero to forbidden hosts; 40 offline tests pass.
- [x] Review the pilot's measured schema gaps and settle engine contract version 2. Multi-collection operations, mapping basis, record grain, explicit relationships and security observations are in spec section 8.
- [x] Build the shared structure profiler from the reviewed pilot. [Guide](STRUCTURE-PROFILER.md), [report](reports/site-structure-engine.md): isolated version-2 store, retained/saved imports, bounded discovery, known GET probes, immutable evidence and unchanged owner decisions. The pilot remains unchanged.
- [x] Create `profile-structure` as a skill. Installed a discoverable symlink to the versioned repository skill; validator and independent forward test pass. Repeatable mechanics stay in the shared discovery and curation tools.
- [ ] Later: entity correspondence review, broader identifier mappings and public links between confirmed records. Bulk harvesting and transitive resolution are outside the pilot.
- [ ] Next session: continue enrolling sites in the structure profiler. Check which catalogue sites lack profiles, prioritize sources with useful entity IDs and API endpoints, then profile the next batch. Keep entity matches proposed until reviewed.
- [x] Build an isolated entity lookup and show site sections, collections, URL patterns and APIs in each project profile. Exact identifier scopes, direct accepted correspondences and source receipts preserve the evidence. [Guide](STRUCTURE-PREVIEW.md).
- [ ] Owner: review the local entity lookup and site structure profiles before public integration. The preview includes eleven observed records and four accepted pairs. Publication remains separate.
- [x] Structure schema review: multi-collection API operations, declared versus sampled local-ID mappings, registration cardinality, territory roles and incomplete API security declarations. Version 2 records these distinctions and keeps unknown bindings explicit.
- [x] Obtain real local-ID-to-CUI samples: two igov company records retain opaque local IDs beside CUIs. Antibiotice CUI 1973096 connects igov with a newly checked Registrul firmelor page. The igov extract excludes all people and appointment data.
- [x] Structure curation inputs: five reusable recipes, exact evidence locators, bounded sample extraction, local namespaces, grain-aware match proposals, conflict retention and durable read-only owner-decision overlays. [Report](reports/site-structure-curation.md).
- [x] Structure API reader: resolve bounded local parameter definitions before probing. Cycles, missing targets and external references remain explicit gaps; their probes stay skipped.
- [x] Owner: review the four concrete identity proposals in `docs/reports/site-structure-curation/review.json`. Accepted all four on 2026-10-30. The durable decision file records three CUI pairs and one territory-only SIRUTA pair. Source receipt hashes and recipe aliases remain included.
- [x] Expand structure coverage to lista-firme, DemoANAF, Companiile de stat, Companii Publice and Se golesc de oameni…. Five recipes add 16 records, 20 URL patterns, 67 API operations and four explicit relationships. [Report](reports/site-structure-batch-f.md).
- [ ] Owner: review the 26 new structure identity pairs: Antibiotice CUI 1973096 (14), Active Conexe CUI 31029694 (10), București territory SIRUTA 179132 (2). Existing decisions remain unchanged.
- [ ] Structure gaps: lista-firme's internal company-ID mapping and complete API parameter contract remain unknown. Companii Publice and Se golesc de oameni… have no established per-entity frontend URL; their data locators remain useful.
- [x] Push `8e0febe` and `v0.50.0` to origin. GitHub validation and Pages both passed before the next structure batch.
- [x] Profile Execuții Bugetare, Banii Noștri, Data Expert Forum, Ce cumpără primăria and Hazard seismic 2026. Added 22 records, fifteen URL patterns, four API/data operations and six relationships. [Report](reports/site-structure-batch-g.md).
- [ ] Owner: review thirteen further identity pairs from the institution/territory batch. Four prior decisions remain accepted; 39 pairs remain proposed across both expansion packets.
- [ ] Structure mappings: the hazard explorer's slugs and legacy row numbers have no confirmed shared geographic mapping. Preserve them locally; names cannot establish SIRUTA.
- [x] Enrich igov with public organization APIs, canonical organization IDs, profile URLs, sections and governance tabs. Preserve legacy company IDs; add the observed parent company CUI 8359779. [Report](reports/site-structure-batch-h.md).
- [x] Profile Monitor SAFE, Achiziții directe TI 2026, Onorată Instanță, Biografia localității and A Făcut. Twenty sites now have structure recipes and 64 record references.
- [ ] Owner: review twenty additional direct pairs from igov and Biografia localității. Four decisions remain accepted; 59 pairs remain proposed across the three expansion packets.
- [ ] Structure gaps: A Făcut has aggregate sections without entity IDs. Court and direct-purchase frontend detail routes remain unknown; local codes are not fiscal IDs. Biografia metropolitan routes were declared by code but not sampled.
- [x] Structure batch I: per-locality routes of Civia, orase-digitale and the romaniainteractiva.ro sub-sites, for the `ciulei` UAT links. Five recipes, 18 record references, 34 requests. [Report](reports/site-structure-batch-i.md). [Brief](briefs/site-structure-batch-i.md).
- [x] Owner: confirm the reading of the Civia `ai.txt`. pax (relayed by `ciulei`, 2026-11-29): it is a training rule only, and `civia.ro` stays out of `colectare-interzisa.csv`. Collect no new Civia data; the profile is enough.
- [x] Structure gaps (batch I): `romania-in-puncte` and `harta-notelor` exceeded the 2 MiB body cap. Batch I2 read both in full under a size exception (`--max-body`): `harta-notelor` has a fragment route and no SIRUTA; `romania-in-puncte` has no per-locality route and no SIRUTA. [Report](reports/site-structure-batch-i.md#batch-i2), [brief](briefs/site-structure-batch-i2.md).
- [ ] Structure gaps (batch I): Civia declares 342 cities but its sitemap lists 122. The page list of the other 220 is unknown. The three Civia APIs stay untested because `robots.txt` disallows `/api/`.
- [ ] Structure gaps (batch I): no browser check of the fragment routes of orase-digitale, Orașe vii and Speranța de viață. Their templates are declared from script code.
- [-] Structure: the brief counts 17 romaniainteractiva.ro sub-sites; the catalogue has 16. Reason: the brief miscounted (17 rows on the host include the root `romania-interactiva`). No entry is missing.
- [x] Send the batch I table to `ciulei`: slugs have SIRUTA only in Orașe vii and `comasarea-comunelor` (rows), and in Civia `primarii.csv` (no slug column). The slugs of Civia, orase-digitale and Speranța de viață are name-only.
- [x] Waits for pax: review the batch I files, then commit them. pax asked for the commit on 2026-11-29.
- [ ] Next phase: profile `cate-voturi-aduce-un-primar` (nicolaeurs.ro, 3,186 localities). pax (2026-11-29): leave it for a next phase, because the subject is political.
- [ ] Structure pattern identity uses URL template text. Same-shaped routes across collections need explicit typed placeholder aliases; assess collection-aware keys before automated enrollment.
- [ ] Structure expansion: inspect the 21 catalogue entries without retained documentation bodies. The offline pass covers all 145 entries and makes no requests; missing snapshots do not prove absent structure.
- [x] Existing `inventory_report.py` and inventory tests leave CSV streams open. The full suite emits ResourceWarnings at those readers; use context managers in a separate correction. Fixed 2026-12-17. Three other warnings stay, outside the inventory: `test_data_cards.py` (one) and `test_taxonomy_v2.py` (two).

- [x] Publish the combined inventory, structure profiles and entity lookup. Keep only “Inventar de date” in the menu; link “Entități” from it. Update architecture, methodology, build contracts and deployment checks. Owner authorized publication on 2026-10-30.

## New URLs — 2026-10-30

- [x] Track `.agents/skills/add-new-url/SKILL.md` in the repository.

- [x] Audit, add and publish `hotarari`. Profile, search, inventory and public build completed; 30 search rows remain unpruned because the name is generic.

## New URLs — 2026-10-29

- [x] Audit and add `dimineata` and `gio` as proposed v2 entries, with Gabriel Popa attribution rows. Profile, search, inventory and draft preview completed. [Cell audit](reports/add-new-url-2026-10-29.md).
- [x] Owner: publish `dimineata`. Accepted for publication on 2026-10-29. `gio` stays hidden pending review.
- [ ] Reminder: check gio’s terms with its author, Gabriel Popa. Confirm whether catalogue profiling and documentation collection are permitted before changing the blocklist or publishing gio.
- [ ] Owner: review search noise for `dimineata` and `gio`. Each has 19 retained rows; all 38 look unrelated from titles and snippets. No editor cell changed.
- [ ] `gio`: obtain owner-saved documentation or the exact URL of the public `gio-data` repository. Terms §5.2 exclude automated scraping. The collection blocklist now covers the host.
- [ ] Test fixtures assume that every live entry passes the publication gate. A draft addition causes unrelated tests to fail. Copy only the accepted baseline, or normalize classifications inside each test fixture. Do not accept draft entries to satisfy tests. Partly done 2026-12-17: `data_cards_fixture.accept_drafts()` sets the drafts of three temporary copies to `acceptat`. One draft entry broke 33 checks; now it breaks 14. The 14 build or check the real public root, where the gate is correct to refuse a draft. Next step, if wanted: build them from a temporary copy too.
- [ ] `dimineata`: verify the current project's launch date. The first domain capture is 2021-12-29; it does not prove this project's age.

## Inventory batch E — 2026-10-27

- [~] Add evidence-based data inventories for ten entries still in `/date/lista/` „De analizat”, selected for civic value and confirmed public sources. [Brief](briefs/inventory-batch-f.md). Profiles now contain 785 field records, but `inventory.py --check` reports personal-value overlaps in retained evidence. Resolve those before marking done. Do not accept provider or variable proposals.
- [~] Audit ten more „De analizat” entries for structured data. [Brief](briefs/inventory-batch-g.md). The source pass found two public JSON feeds for `monarh-ai` (21 fields). The other nine remain under investigation; honor each host's access limits.

- [x] Variable inventory for twelve entries of „De analizat”: `monitor-safe`, `igov`, `companii-publice-ro`, `executii-bugetare`, `ce-cumpara-primaria`, `sicap-ai`, `open-budget`, `monitor-social`, `verifica-psiholog`, `portal-just-modern`, `cat-de-tare`, `recontorizarea`. Brief: [inventory-batch-e.md](briefs/inventory-batch-e.md).
      Done 2026-10-27 (lot `E`, branch `inventory-batch-e`): nine entries and the two reserves `de-unde-vine-apa` and `ani-de-pensie` have 30 sources and 775 field records (4,444 → 5,219 in all). `sicap-ai` (HTTP 429) and `open-budget` (no answer) are `blocat`; `portal-just-modern` has no source (its backend needs a key).
      44 direct requests, 6 browser navigations; no listed host was requested. Report: section 3 of `docs/reports/inventory-expansion.md`.
- [x] Owner: decide the 25 provider items D211–D235 (`monitor-safe` 4, `igov` 6, `companii-publice-ro` 2, `ce-cumpara-primaria` 4, `monitor-social` 1, `verifica-psiholog` 1, `cat-de-tare` 3, `de-unde-vine-apa` 2, `ani-de-pensie` 2). Each cites a retained copy and a fragment (verified in the review interface). Three items were not written because the relation is accepted already (`executii-bugetare` L135, `recontorizarea` L120 and L145). Done 2026-10-27 by the owner in the review interface: 18 accepted, 7 rejected (D211, D212, D213 of `monitor-safe`; D220 of `igov`; D229, D230 of `cat-de-tare`; D233 of `de-unde-vine-apa`).
- [x] Owner: review the four new proposed groups `datorii`, `capitaluri-proprii` (family `firme`), `sex` and `grupa-de-varsta` (family `populatie-teritoriu`), and decide the 26 candidate members for reviewed groups (`judet` 6, `cui` 5, `perioada-de-referinta` 4, `cod-caen` 2, `populatie` 2, `localitate` 2, and one each for `cifra-afaceri`, `profit-net`, `numar-salariati`, `uat`, `coordonate-geografice`; `inventar-note.json`, `selectori_candidati`, and section 5 of the report). A reviewed group cannot hold a member that the owner has not confirmed. Note the candidate `profit-net` of `igov` (`net` is the net result, so it can be a loss) and the low-confidence `localitate` of `ce-cumpara-primaria`. Done 2026-10-27 by the owner: the four groups are `revizuit`, with all members confirmed.
- [x] Owner: decide whether `sicap.ai` joins `colectare-interzisa.csv` (HTTP 429 on 4 of 4 requests of 2026-10-24; the row is proposed in section 3 of the report). Without the row, the owner can save the page from a browser and import it with `--import-saved`. `open-budget` answers nothing (timeouts, also in a browser); no row is proposed. Done 2026-10-27: added at the owner's request (it covers `api.sicap.ai`).
- [x] `sicap-ai` without requests to its host: the owner-saved OpenAPI contract (`tmp/sicap.ai-api-1.yaml`, version 0.44.0, `bearerAuth`) through `--import-saved`, and the public repository `ciocan/SICAP.ai` at a recorded commit. The MCP connector needs a Google account and is not used.
      Done 2026-10-27 (branch `sicap-ai`, lot `E` addendum): `sicap-ai` leaves `blocat` and has 6 sources and 1,281 field records, with 0 requests to `sicap.ai` or `api.sicap.ai`. The contract (587 field records) was imported with `--import-saved` (copy saved 2026-10-27 at 21:24 +02:00) and read with the new reader `openapi-yaml` (a strict YAML subset parser; the standard library has none).
      Five files of `ciocan/SICAP.ai` at the commit `6697c80` (2026-09-25) were read with the new reader `typescript` (694 field records): the search types, the three Elasticsearch documents of the datasets and the types of the company indices `onrc` and `onrc_financials`. 10 direct requests, all to GitHub. Section 3 of `docs/reports/inventory-expansion.md`.
- [x] Owner: decide the two provider items D236 (ONRC) and D237 (Ministerul Finanțelor) of `sicap-ai` (each cites a retained file of the repository and a fragment). SEAP is not proposed again: L146 is accepted. Done 2026-10-27 by the owner: both accepted.
- [x] Owner: review the proposed group `autoritate-contractanta` (4 members, one of them from `achizitii-directe-ti-2026`), the two new members of the proposed groups `datorii` and `capitaluri-proprii` (`OnrcFinancialDoc.datorii` and `.capitaluri`; the second one is a deduction from the brief: it writes „equity”, not „capitaluri proprii”), and the 20 candidate members of ten reviewed groups Done 2026-10-27 by the owner: `autoritate-contractanta` is `revizuit` with its 4 members; the members of `datorii` and `capitaluri-proprii` are confirmed. The candidate members stay open (they are not in the review interface).
      (`cui` 4, `judet` 4, `localitate` 3, `cpv` 2, `perioada-de-referinta` 2, and one each for `cifra-afaceri`, `profit-net`, `numar-salariati`, `cod-caen` and `valoare-achizitie-directa`; `inventar-note.json`, `selectori_candidati`, section 5 of the report). A reviewed group cannot hold a member that the owner has not confirmed. Note the candidate `profit_net` (the loss is the separate field `pierdere_neta`).
- [x] Owner: decide the 46 candidate members of batch E and `sicap-ai` (26 + 20). Done 2026-10-27: all confirmed in bulk at the owner's request; they joined their reviewed groups as `confirmat`, and the key `selectori_candidati` left `inventar-note.json`.
- [x] Show the candidate members in the review interface, so that the owner confirms or excludes each one there. Approved by the owner on 2026-10-27. Brief: [review-ui-candidates.md](briefs/review-ui-candidates.md).
      Done 2026-10-27 (branch `review-candidates`): the queue „Candidați”, with Confirm, Exclude and Reset; a decision writes `inventar-concepte.json` and `inventar-note.json` together; the report lists the open candidates, counts the excluded ones and names a candidate that a batch proposes again. Unit tests 1053 → 1102, browser check 75 → 127 checks.
- [x] `validate.py --publication` and `inventory.py --check` do not read `selectori_candidati`. Only the review interface (`validate_candidates`) and `inventory_report.py` do. A batch can leave a malformed or stranded candidate that nothing reports before the owner opens the interface. Done 2026-12-17: `validate.check_candidates` runs in every v2 validation, with 3 tests. `inventory.py --check` still does not read them; CI runs `validate.py`.
- [ ] Owner: decide whether the awarded value of a contract (`awardedValue`, `ronContractValue`, `contractValue`, `closingValue`), the name of the supplier or winner (`supplier`, `winner`, `Ofertant castigator`) and the notice number get groups. `sicap-ai` has these fields and so do `achizitii-directe-ti-2026`, `romania-transparenta`, `statul-digital` and `banii-nostri`. `valoare-achizitie-directa` covers direct acquisitions only, and the SICAP fields cover three procedures.
- [ ] Defect: the OpenAPI reader keeps no `valori_enum` for a parameter (a response member keeps them): `source` of the SICAP.ai contract lists three values, and 35 parameters of two earlier sources have enumerations too (`romania-transparenta` 30, `demoanaf` 5). A change alters earlier records, so it needs a replay check (the replay of the tracked sources was byte-identical after the change of 2026-10-27, which only added the definition of a parameter from its schema).
- [ ] Defect: a member typed with `anyOf` or `oneOf` and no `type` has `tip_declarat` null in the OpenAPI reader (`limit`, `offset`, `supplier`, `supplierCity`, `supplierCounty`, `supplierFiscalNumber` of the SICAP.ai contract: a string or a list). The reader could give the types of the branches as a list, as it does for `type: [string, null]`.
- [ ] Defect: the registry notes of the three Elasticsearch document sources of `sicap-ai` (`licitatii/types.ts`, `achizitii/types.ts`, `achizitii-offline/types.ts`) say which index each one is (`ES_INDEX_PUBLIC`, `ES_INDEX_DIRECT`, `ES_INDEX_OFFLINE`) and what it holds. The files show the three constants and the three folders, not the link: it is a reading of the names (`lib/mcp/index-map.ts` maps them and was not read). No option corrects the note of a registered source (measured 2026-10-27: a new note in the specification is ignored, also after `--retire` and a new addition). The entry note and the report say that it is a reading.
- [ ] `sicap-ai`: five direct requests of the limit of 15 are left. `apps/web/src/lib/mcp/index-map.ts` (the index map, 628 bytes) would settle the previous item. Not read: `apps/web/src/app/api/[transport]/route.ts` (the Zod schemas of the MCP tools), `packages/api/src/es/search-contracts.ts` (the query fields), `docs/superpowers/specs/2026-05-26-mcp-server-design.md` and the `LICENSE`. The database files of the repository (`apps/web/src/db/schema.ts`, the migrations) were not read: the architecture notes call the second migration „the OAuth + rate-limit tables” and the README names Turso for the application database, so they are not the procurement index. `docs/architecture.md` says that `sicap.ai` and `harta-firmelor.ro` share an owner: the owner can decide whether `relatii.csv` should say so.
- [ ] `inventory.contract_document` (the comparison of an API documentation page with a contract) reads the contract with `json.loads`; a YAML contract would fail there. No entry has both today.
- [ ] Owner: decide whether `guvernanta.json` of `igov` is marked `persoane`. It names members of boards. The plain reader keeps no value for it (measured: 88 field records, none of the 1,086 identifying strings of the sample in them), and the mark makes the leak check flag 7 tracked files that hold names of institutions (the same words). The source is not marked.
- [ ] Defect: the render records made before the fix of `render_pages.py` (the commit `7a76dc2`) hold the wrong text: `portal-just-modern` (`/despre` has `[]`, `/institutii` has the rows of three configuration tables), `verifica-psiholog` (the length 4,129 and the hash of its last saved body) and probably some records of lot D. None holds a person. A new render of `portal-just-modern` exceeds the two pages that the brief allows for an entry; decide whether to make it again.
- [ ] `igov`, `companii-publice-ro`: a file can declare the names of the positions of its rows in a list of its own (`fields` of `guvernanta.json` for `appointments` (11) and `companies` (12), `fields` of `financials.json` for the ten yearly measures). The JSON reader gives `appointments[][0]` … `[][10]` and no measure. An editor can add the ten measures through `campuri-editor.csv` (the fragment is in the retained copy); a reader that takes such a list as names would do it for every file.
- [ ] `monitor-social`: read the other three data pages (`statele-ue27-fara-educatie-sexuala-obligatorie…`, `ce-instrumente-financiare-folosesc-romanii…`, `evolutia-sperantei-de-viata…`) with the reader `html-tabele-eurostat` (3 requests), and the `/indicator/…` pages if the owner wants the charts.
- [ ] `trei-din-patru` (lot D): the reader `js-pozitii` could name the positions of the rows of its `places.json` (as it does for `cat-de-tare`); that needs the script of that page, which lot D did not request.
- [ ] `monitor-safe`: read `pipeline/safe.json` if the owner publishes the repository (`Andreim14/companii-stat` answered 404 to the GitHub API); ask for the CSV of contracts with supplier CUIs (llms.txt says it exists on request by e-mail). A reader for the RSS feed (`safe-rss.xml`, the one distribution that the JSON-LD declares) is not written.
- [ ] `portal-just-modern`: ask the owner for an export or a schema (its backend is a Supabase REST API that needs a key; the case data hold persons). `ce-cumpara-primaria`: a data export would give simple columns (the tables have composite cells).
- [x] Readers and options for lot E, each with offline tests and mutation checks: `html-glosar`, `html-tabele-eurostat` (four shapes of monitorsocial.ro), `js-pozitii`, the options `indentate` and `omise` of `js-literale`, and a keyed collection that a range read cut (`json-esantion`). Done 2026-10-27. 54 new tests (981 run, 6 skipped; 927 and 6 before).
- [x] Defect: `render_pages.py` reused the name `text` in the loop that saves the received bodies, so a record could hold the last data body instead of the page text, and `--fara-text` measured that body. Found on `executii-bugetare` (the record held 95,567 characters of one institution's budget). Done 2026-10-27 (`7a76dc2`): the loop has its own name; a test with a fake page that receives one JSON body fails without the fix.

## Inventory batch D — 2026-10-27

- [x] Variables page for each project, data set facts in the field browser, fields added by an editor. Approved by the owner on 2026-10-27. Brief: [variable-pages.md](briefs/variable-pages.md).
      Done 2026-10-27 (branch `variable-pages`): 0 requests. A: a static page `/date/<slug>/` for each entry in scope with fields (42), linked from `/date/lista/` and from the panel „Date & metodă”.
      B: the declared facts of `seturi`, `seturi_ld` and `set_date`, with their basis, under the source. C: `campuri-editor.csv` and `inventory_editor.py`.
- [ ] Review interface: a form for `campuri-editor.csv` (the owner's brief of 2026-10-27 leaves it out on purpose). The form lists a source, shows its retained body to pick the fragment, checks that the fragment occurs
      (`inventory_editor.merge` has the rule) and writes the row atomically, as the other forms of `review_ui.py` do. It never commits.
- [x] Defect: the skip link of `/date/` (`<a class="skip" href="#data-results">` in `scripts/templates/inventory.html`) left the page. The page has `<base href="../">`, so the browser resolved the anchor against the explorer
      (measured with Chromium: the address became `/#data-results`). Done 2026-10-27: the link is `date/#data-results`. `check_data_finder.py` clicks it and checks that `/date/`, `/date/lista/` and `/date/<slug>/` link to no bare anchor.
- [ ] `inventory_site.py` keeps three copies of the labels of the field browser (`TYPE_LABELS`, `ROLE_LABELS`, `FIELD_BASIS_LABELS`) beside `INV_TYPES`, `INV_ROLES` and `INV_BASIS` of `site/app.js` and `stateLabels` of `site/inventory.js`.
      A test keeps them equal. A generated `labels.json` that both sides read would remove the copies.
- [x] Person data in sources and three corrections of the `json` reader (the `persoane` mark, keyed collections with year keys, positional rows, empty containers). Approved by the owner on 2026-10-27. Brief: [inventory-readers-persons.md](briefs/inventory-readers-persons.md).
      Done 2026-10-27 (branch `readers-persons`): the mark, the search of the tracked files, `--fara-text`, the shared keyed rule, positions and empty containers; 0 requests. Field records 5,134 → 4,443 (/date/ 4,845 → 4,154). Open owner decisions: the next three items.
- [ ] Owner: the five GeoJSON files of `dupa-cutremur` are all marked `persoane` because the notes of lot D say so. In the retained samples only `cladiri_complete` and `puncte_complete` have the key `expert`; `arie_colaps_complete`, `_strazi_arie_colaps` (OpenStreetMap road segments) and `adaposturi` (shelter addresses) have none. No tool takes a mark back (a specification without it never unmarks), so unmarking means a change of the registry by a new option. The cost of keeping the mark: the readers keep key names only for three files that show no person field.
- [x] Owner: the search of the tracked files looks for texts that identify (a space, an e-mail address, a date with a time, 10 digits or more), not for single words. A surname alone in a cell would not be found (the readers still keep it out). The brief's literal rule (every string of 4 characters or more) fails on the current tree: it finds GeoJSON words, a coordinate system, road kinds, years and OpenStreetMap identifiers, some of them in pinned evidence of reviewed members and accepted review items (not edited). Decide whether a stricter rule with a list of allowed words is wanted. Done 2026-10-27: the owner keeps the rule and adds a date alone (`1975-03-02`, `02.03.1975`, `02/03/1975`), for birth dates. The check still passes on the tree.
- [ ] (noted by the owner on 2026-10-27, not to do now) Other sources name persons and are not marked `persoane`: `europescope` (`full_name` of members of the European Parliament), `romania-transparenta` (`primar`), `romaniainteractiva.ro/guverne` (3 surnames of prime ministers as `chei_exemplu`), `posturi-gov2` (`contact_email`, `contact_phone`), `bani-partide` (donor columns, header only) and the candidates tab of `data-expertforum` (header only). The owner's rule: start as open as possible and limit step by step when a need shows. Mark a source only when a value about a private person would otherwise reach a tracked file.
- [x] Owner: `seats-index.json` of `sondajeromania.ro` (21 poll identifiers as keys) reads as one collection `${*}` with the corrected reader, so the reason in "Verified limits" no longer holds. Admitting it as a source is a new decision. The owner agreed on 2026-10-27.
      Done 2026-10-27 (branch `caen-seats`): 0 requests. The browser had received the file when lot D rendered `sondajeromania.ro/parlamentare`, so its body was in the cache and the source was registered offline (`adaugari/lot-d-seats-index.json`). One field record (`${*}`, 21 keys; no key is a field name). `sondaje-romania` has 5 sources and 37 field records (4 and 36 before); lot D 37 sources and 638 field records. No group matches the field: no candidate member and no proposed member. No provider item: the institutes of the keys are already named by `llms.txt`, the methodology page and the Institutes page.
- [x] Variable inventory for twelve entries of „De analizat”: `lista-firme`, `dupa-cutremur`, `reciclare-arad`, `onorata-instanta`, `sondaje-romania`, `guvernezi`, `politicieni-corupti`, `unde-locuiesc`, `trei-din-patru`, `statul-digital`, `pe-datorie`, `ce-face-statul-cu-1000-de-lei`. Brief: [inventory-batch-d.md](briefs/inventory-batch-d.md).
      Done 2026-10-27 (lot `D`, branch `inventory-batch-d`): eleven entries have 35 sources and 855 field records; `guvernezi` has no structured source (new state `investigat-fara-surse`). 76 direct requests, 3 browser navigations. No reserve entry was used and no host answered 401, 403 or 429.
- [x] Rename the heading „Fără câmpuri extrase” of `/date/lista/` to „De analizat”. Done 2026-10-27 at the owner's request.
- [x] Owner: decide the 22 provider items D189–D210 (`lista-firme` 2, `reciclare-arad` 2, `onorata-instanta` 3, `sondaje-romania` 7, `dupa-cutremur` 2, `unde-locuiesc` 2, `trei-din-patru` 1, `statul-digital` 1, `ce-face-statul-cu-1000-de-lei` 1, `pe-datorie` 1). Each cites a retained copy and a fragment (verified in the review interface). No item for `guvernezi` and `politicieni-corupti` (see the report, section 3). Done 2026-10-27: all 22 accepted in bulk at the owner's request (L185–L206).
- [x] Owner: decide the two new proposed groups `deficit-bugetar` and `coordonate-geografice`, and the selectors that lot D added to the proposed groups `partid-politic` (3) and `uat` (1). `deficit-bugetar` sits in the family `achizitii` only because no family fits; a family for public finance is the owner's decision. Done 2026-10-27: the two groups are `revizuit` with all their members confirmed; the four lot D members of `partid-politic` and `uat` are confirmed (the two groups stay `propus`). `deficit-bugetar` keeps the family `achizitii`.
- [x] Owner: decide the 14 candidate selectors of five reviewed groups (`cui` 1, `judet` 4, `localitate` 4, `populatie` 2, `perioada-de-referinta` 3; section 5 of `docs/reports/inventory-expansion.md`). A reviewed group cannot hold a member that the owner has not confirmed. Done 2026-10-27: all 14 confirmed in bulk at the owner's request.
- [x] `lista-firme`: request one real response of `GET /api/v1/info?cui=51859625` (the operator's own CUI) to see the keys that the API returns. The owner raised the limit of the entry for this one request on 2026-10-27.
      Done 2026-10-27: HTTP 200, 2,276 bytes of JSON, one request, no key. The 7th source of the entry: 55 field records (key paths and observed types; no value of a person in a tracked file). The API hides `id`, `created_at` and `updated_at` of `companies` and `id`, `company_id`, `created_at` and `updated_at` of `addresses`, and adds `is_active` and the relations `status`, `caen`, `legal_representatives`, `info` (null), `natural_person_representatives` and `eu_branches` (both empty). Section 3 of `docs/reports/inventory-expansion.md`.
- [x] Owner: decide the 3 candidate members from the `lista-firme` API response for the reviewed groups `cui` (`$.cui`), `judet` (`$.address.county`) and `localitate` (`$.address.city`). They are in `inventar-note.json` (`selectori_candidati`) and section 5 of the report. A reviewed group cannot hold a member that the owner has not confirmed. Done 2026-10-27: confirmed at the owner's request.
- [x] Owner: decide whether a group `cod-caen` is wanted. The CAEN code is a field in `lista-firme` (`$.caen[].code`, an integer, with a `version`), `companii-de-stat` (`caen`) and `romania-transparenta` (`caen_principal`, a string). The owner wanted the group (2026-10-27).
      Done 2026-10-27 (branch `caen-seats`): the group `cod-caen` is proposed (`propus`, no review key; family `identificatori`, category `identificator`, as `cpv`). 5 members in 4 entries: `lista-firme` (`$.caen[].code`), `companii-de-stat` (`caen` of the bulletin data file and of the OpenAPI, two members), `romania-transparenta` (`caen_principal`) and `demoanaf` (the path parameter `code` of `GET /api/caen/{code}`, declared CAEN Rev.3 and 4 digits). 12 pinned evidence items verified; 8 ambiguity entries (the two CAEN versions, integer against string codes and the leading zero, one code against a list, whose code it is, the fields kept out). `inventory.py --check` and `Store.errors_of`: 0 errors.
- [x] Owner: review the proposed group `cod-caen` in the review interface (`python3 scripts/review_ui.py`): the definition and the 8 ambiguity entries, the 5 members (none is confirmed; the group cannot become `revizuit` before each member is `confirmat` or `exclus`) and the family (`identificatori`, or `firme`). Decide in particular the DemoANAF member (an input parameter, not a value in a response) and whether the 3-character values of `companii-de-stat` (118 of 1,446) are codes that lost the leading zero. Done 2026-10-27: approved in bulk with the five other proposed groups.
- [x] Owner: the response of the `lista-firme` API names a legal representative with the birth date, the birth place and the current location, and it keeps internal keys (`id`, `company_id`, `created_at`, `updated_at`) on that relation. Decide whether the operator should hear it. No message was sent (batch D rule); nothing was copied. Done 2026-10-27: the owner told the operator.
- [ ] (postponed by the owner on 2026-10-27) Ask project owners for exports. For `dupa-cutremur`, an export of the Drive folder (kml, csv, geojson) from a browser, imported with `inventory.py --import-saved`. For `guvernezi`, an export of the positions of the 28 politicians. For `politicieni-corupti`, an export of the public set (the final fields `geography`, `verified_at` and the sources are in a 3.2 MB script that was not requested).
- [x] Defect: `render_pages.py` keeps up to 20,000 characters of the rendered text of a page in a tracked record. The render of `politicieni-corupti.ro/lista` held the names and legal status of persons, so its record was deleted and is not in git. Add a rule to the helper (an option that keeps no text, or a refusal for a page that lists persons) and a test.
      Done 2026-10-27: `render_pages.py --fara-text` (null text, length, SHA-256; controls and requests stay); a render specification with `persoane: true` and `locate.pagina` makes a render use it; 6 tests with a fake browser. A later render of `politicieni-corupti.ro/lista` needs the option or such a specification.
- [x] Defect: the plain `json` reader treats an object with fewer than 100 keys as a record, so a year-keyed object of 11 members repeats every path 11 times (`ce-face-statul-cu-1000-de-lei`: 333 field records for about 30 paths), and a short object whose keys are values gives field names that are values (`seats-index.json` of `sondaje-romania`, not admitted). `js-literale` uses a threshold of 12 members of one kind. A change would alter earlier sources, so it needs a replay check.
      Done 2026-10-27: one function, `inventory_literals.keyed_collection`, for both readers (100 members; 12 of one kind; 2 or more year keys of one kind). `ce-face-statul-cu-1000-de-lei` 333 → 34 field records. Refined the same day by the coordinator: from 12 to 99 members, an object whose keys are all identifiers (`^[a-z][A-Za-z0-9_]*$`) stays a record (unless the year rule applies), so `$.address` of the `lista-firme` response, `$.counts` of `complet-online` and `inferences[]` of `statul-digital` keep their member names.
- [x] Defect: the plain `json` reader gives `p[][]` for rows of equal width without names (`places.json` of `trei-din-patru`, rows of eight cells); `js-literale` gives one field for each position. Positions would show where SIRUTA and the coordinates are.
      Done 2026-10-27: one field for each position, up to 12 cells. `places.json` gives `p[][0]` … `p[][7]` (integer, string, integer, integer, number, number, string, integer). No name is guessed: the page text does not declare the order, so no candidate for `siruta` or the coordinates.
- [ ] Read the other tables of the `lista-firme` repository (legal representatives, natural-person representatives, EU branches, CAEN codes, the two later migrations of `statuses`) and the middleware of its API, if the limit of the entry is raised. The one response gave the keys of `caen` and `legal_representatives`; for this company `natural_person_representatives` and `eu_branches` were empty lists and `info` was null, so their keys and the 18 columns of `infos` stay unknown. Another company may fill them: that needs a new decision on the limit, and the terms forbid mass collection.
- [x] Defect: the plain `json` reader records only leaves. An empty list or object (`natural_person_representatives: []`, `eu_branches: []`) leaves no field record, so the inventory cannot say that the key exists and is empty. A null gives the type `null` and nothing more (`mark`, `info`). A change would alter earlier sources, so it needs a replay check.
      Done 2026-10-27: a field of the type `array` or `object` with `numar_elemente` 0 (12 fields in 9 sources, among them `natural_person_representatives` and `eu_branches`); a null stays `null`; a cut sample does not read its last empty list.
- [ ] Defect: the notes of the six migration sources of `lista-firme` (`descoperiri.json`, `adaugari/lot-d.json`) still say "The live API was not requested". It was true when they were written. No option corrects the note of a registered source, and a generated file is not edited by hand.
- [x] Defect: no tool marks a source whose body holds persons. The retained body of the `lista-firme` API response (natural persons) is kept safe by the reader (it keeps key paths only), by a hand-written test, and by the git ignore of `surse/`. A flag on the source (for example `contine-persoane`) could drive the test and a refusal to quote a fragment of that body.
      Done 2026-10-27: the key `persoane: true` in a specification (or `--persons`), carried by the registry and the source record; 12 sources are marked; `inventory.py --check` searches the tracked files for their values.
- [x] Fix the collector: a link with letters outside ASCII (`/descarcă-datele`) was an `eroare-retea` ("'ascii' codec can't encode character"). Done 2026-10-27: `collect_docs.wire_url`, 3 tests. The pages `ce-înseamnă-redu` and `sistemul-de-mapare-rapidă` of `dupa-cutremur` are still recorded with the old error until someone runs `collect_docs.py --only dupa-cutremur --force`. Done 2026-10-27 at the owner's request: 5 requests; both pages are collected (`documentatie-gasita`, 3 pages). The D203 evidence still verifies (0 stale).
- [x] New readers and options for lot D, each with offline tests: `json-esantion` (a cut JSON or GeoJSON file), the CSV option `delimitator` `tab`, script files, `window.NAME = {...}` and `Object.freeze(...)` in `js-literale`, `Schema::table` migrations in the `php` reader, and no blob-hash comparison for a partial repository file. Done 2026-10-27.
- [x] `check_data_finder.py`: the check "uninventoried projects remain reachable" looked at the first 24 cards only. Cards with evidence come first, so with more inventories the uninventoried ones are on a later page. The check now opens every page of cards. Done 2026-10-27.

## Relation to data and inventory batch C2 — 2026-10-26

- [x] Column `relatie_date` (`date-publice`, `date-proprii`, `calcul`, `fara-date`, empty), the scope of `/date/` (active, with a value other than `fara-date`; an empty value leaves it out) and the explorer facets `dat` and `st`. Brief: [data-relation.md](briefs/data-relation.md). Steps A to E are done (2026-10-26).
- [x] Step A of the brief: the column, the code list, the checks, `dataRelation` in `data.json`, the `validate.py` warning and the docs. Done 2026-10-26; the column is empty in every row.
- [x] Step B of the brief: `observatii/inventare/relatie-date-propuneri.csv`, 129 rows (128 public entries and the hidden `fiipregatit`). Done 2026-10-26.
- [x] Owner: review `observatii/inventare/relatie-date-propuneri.csv`. Done 2026-10-26: `testvot` became `calcul`; `didi365` and `harta-tv-locale` were marked for removal (now hidden); empty values stay empty and leave `/date/`.
- [x] Step C of the brief: 106 values in `intrari.csv`. Done 2026-10-26.
- [x] Step D of the brief: the scope of the public inventory (`common.inventory_exclusion`, `inventory_site.py`, `/date/` and `/date/lista/`, `inventory_report.py`, `collect_docs.py`, `inventory.py`). Done 2026-10-26: `/date/` lists 85 of 126 projects and resources; the coverage export has the states `fara-date`, `inactiv` and `neevaluat`.
- [x] Step E of the brief: the explorer facets `dat` and `st` in `site/app.js`. Done 2026-10-26.
- [x] Two groups for the relation to data in the explorer and on `/date/` (brief section 9, owner 2026-10-26): the facet `dat` offers `cu-date` and `fara-date` (an empty value joins `fara-date`), and `/date/` and `/date/lista/` count the left-out entries by two reasons, without data and inactive. `common.DATA_GROUPS` is the one definition. `acoperire.csv` keeps `neevaluat`. Done 2026-10-27 (branch `data-groups`).
- [x] Owner: set `relatie_date` for the 5 active entries that the finder leaves out as not assessed (`observatori-votcorect`, `romania-fara-gropi`, `votcorect`, `votez-info`, `presspay`). The public pages count them as without data (`?dat=fara-date`); the coverage export lists them as `neevaluat`. An entry returns to `/date/` at the next build after it has a value. Done 2026-10-27: all five are `fara-date` (owner: „no data”).
- [x] Fix `test_inventory_report.Coverage.test_bani_partide_is_read_from_the_listing_that_the_owner_saved_and_says_what_it_did_not_read`: it pinned 172 fields; the CNP fix `6b4d56c` left 171. Done 2026-10-27: the test compares the count with the tracked source. (The Opus session ran only the reader tests after `6b4d56c`, not the full suite.)
- [ ] Decide whether a new entry should get its documentation collected before an editor assesses it. A new entry has an empty `relatie_date`, so it is out of scope, and the default run of `collect_docs.py` and `inventory.py` skips it. An editor who needs the documentation runs `collect_docs.py --only SLUG`. The alternative is to collect for entries with an empty value too (the scope rule would need a second answer for the collectors).
- [x] Decide whether an entry out of scope keeps its documentation links in the explorer. Done 2026-10-27: it keeps them (owner: „if it holds a url value, other types of projects might still have method, and data they used”). `publish_preview` is not limited by the scope; 81 items have the key `inventory` again (61 before).
- [x] Variable inventory for `data-expertforum`, `bani-partide`, `romania-interactiva`. Brief: [inventory-batch-c2.md](briefs/inventory-batch-c2.md).
      Done 2026-10-26 (lot `C2`): `romania-interactiva` has 10 sources and 269 field records; `data-expertforum` and `bani-partide` were `blocat` (HTTP 403 on three hosts). Part 2 (2026-10-26): `data-expertforum` has 15 sources and 100 field records from the page that the owner saved and its Google Sheets. Part 3 (2026-10-26, brief section 8.1): `bani-partide` has 1 source and 172 field records from the Datasette listing that the owner saved. Follow-up items are in "Inventory batch C2 follow-up".
- [-] Inventory `harta-banilor-publici`, `parlament-transparent`, `bani-pierduti`. Reason: inactive (`offline`) in the build; the owner removed inactive entries from the variable inventory on 2026-10-26.

## New entry destrajă.ro — 2026-10-28

- [x] Add `destraja` (`intrari.csv`), profile it and search it. Accepted on 2026-10-28 at the owner's request to publish it (commit `3807ccd`).
- [x] Add `destraja` to the inventory (`collect_docs.py`, `inventory.py`, `inventory_report.py`). The first push skipped this and `validate` failed with `KeyError: 'destraja'`; fixed in `7ed0d41`.
- [ ] Prune the search results of `destraja`: 28 of 30 stored rows are unrelated (the word „strajă”: a ski resort, hotels, Bible verses, dictionaries). Only the two `destraja.ro` rows belong. Mark them in `editor`, then run `search.py --prune-only`. `profil.csv` shows `mentions` 19 until then, and the score counts it.
- [ ] Find the author of `destraja`. The site names nobody; the repository owner is the GitHub account `eek`. No `relatii.csv` row exists. The site links to the author's other project `droneincidents.eu`; check whether it fits the catalogue.
- [ ] `destraja.ro` has `since` from the repository (created 2026-10-27) and no Wayback capture. Check `since` and `stale` in the build after the first week.

## New entry fiipregatit.ro — 2026-10-26

- [x] Decide `fiipregatit` (`intrari.csv`). Accepted by the owner on 2026-10-26, then hidden the same day (`clasificare_stare` `ascuns`): it is an official state platform and does not belong in the catalogue. The data stays; the public site does not show it. To show it again: set `acceptat`, then run `uv run scripts/profile.py --force --only fiipregatit` to make the two images again.
- [x] Add the code `ascuns` (hidden) to the list `clasificare_stare`: a hidden entry stays in the data and out of the public build. Done 2026-10-26 (gate, `common.public_catalogue`, `build.py`, 4 tests, docs). A hidden entry needs a full classification; no rule lets it stay incomplete.
- [-] Fix `since` and `stale` for `fiipregatit` (`since` 2008-12-08 from pre-project Wayback captures; `stale` 2022 from the old repository). Dropped 2026-10-26: no public page shows the entry. Reopen if it is shown again.
- [-] Prune the 15 kept search results of `fiipregatit`. Dropped 2026-10-26 for the same reason.
- [x] Add `tehnologie:ai` to `fiipregatit`: the assistant „Întreabă-l pe FiiPregătit” is on the home page and the terms say it is based on ChatGPT. Done 2026-10-26.
- [-] Check the alerts of `fiipregatit` (the menu has a button Alerte that the rendered pages do not show). Dropped 2026-10-26 for the same reason.
- [-] Retake the og screenshot of `fiipregatit` (it shows the site's cookie dialog). Dropped 2026-10-26: the two images are removed from `site/img/`.
- [ ] Decide on a `CivicNet` entry (`organizatie`): it built the previous version of the site (2018–2023). `civicnet.ro` serves a `surge.sh` certificate; check the site first.
- [ ] Vocabulary: no `institutie` concept fits the DSU, the IGSU or the Ministry of Internal Affairs. Add a proposal to `propuneri-vocabular.csv` if more entries need it.

## New entry lista-firme.info — 2026-10-26

- [x] Decide `lista-firme` (`intrari.csv`). Accepted by the owner on 2026-10-26; `validate.py --publication` passes.
- [x] Prune the 7 kept search results of `lista-firme` (`editor`=`0`; `search.py --prune-only` recomputed `mentions` to 0). Done 2026-10-26.
- [ ] `search.py --prune-only` also flips `regula` on 6 rows of `gov2`, `incentru`, `ethicalmedia` and `accesinfo` (stored rules differ from the current rules). Not applied; review before the next full prune.
- [x] Fix `since` for `lista-firme`: 2024-05-04 from the repo, not 2011-05-19 from a GoDaddy parking page. Done 2026-10-26 with `EARLIER_DOMAIN_USE` in `build.py`.
- [-] Check `harta-tv-locale` for an earlier use of its domain. Dropped 2026-10-26: the entry is hidden (`ascuns`).
- [x] Update `.claude/commands/add-new-url.md` for v2: write `intrari.csv` (facets, `clasificare_stare=propus`) and `relatii.csv` (attribution row), not the frozen `proiecte.csv` / `orgs.csv`. Add the steps `collect_docs.py --only`, `inventory.py --only` and `inventory_report.py` after the profile and search steps. Done 2026-10-28; described in `README.md` and `docs/ARCHITECTURE.md`.
- [ ] Review the facts of `lista-firme`: the terms claim the source code for the operator, but `tudorr89/info-firme` is MIT-licensed; the owner attests the repo belongs to the site, but the site does not state the link between the repo owner (Tudor Rusu) and the operator. The API has no documentation page.

## Inventory batch C2 follow-up — 2026-10-26

- [x] Decide how to reach `banipartide.ro`, `data.expertforum.ro` and `expertforum.ro`. Done 2026-10-26: the owner chose the list. `colectare-interzisa.csv` has rows for `banipartide.ro` and `expertforum.ro` (the second one covers `data.expertforum.ro`, so also `efor` and `ghiduri-efor`).
- [x] Owner: save the page of `data.expertforum.ro` from a browser. Done 2026-10-26 (20:23 +02:00): imported with `collect_docs.py --import-saved` and `inventory.py --import-saved`; part 2 of the batch C2 brief then read its 14 Google Sheet tabs (see below).
- [x] Owner: save `https://db.banipartide.ro/banipartide.json` from a browser (brief section 8). Done 2026-10-26 (20:30 +02:00): imported with `inventory.py --import-saved`; see part 3 below.
- [ ] Owner (optional): save the pages of `banipartide.ro` (home, data or methodology pages) from a browser. Then import them, run `inventory.py --only bani-partide` and look for the AEP and Monitorul Oficial in the text. The copy of the listing names no provider except the Ministry of Finance by its initials (D187). The page of `data-expertforum` links `https://www.banipartide.ro/` as the related report of the political finance data set (a relation between the entries, not a source).
- [ ] Owner (optional): save the JSON pages of the four views of the database (`Alegeri extra`, `Subvenții anuale`, `Venituri cheltuieli alegeri`, `Venituri cheltuieli alegeri - total`) if their columns are wanted. The listing names them and gives no column. It is assumed, not verified, that the page of a view lists its columns.
- [x] Batch C2 part 2 (brief section 7, `data-expertforum`): the saved page and its Google Sheets. Done 2026-10-26: new reader `html-lista-seturi` (15 data sets of the page), CSV header options (`rand_antet`, `coloane_fara_nume`), 14 tabs requested once each at `docs.google.com` (10 parsed, 100 field records; 4 over 2,000,000 bytes, not parsed), sheet titles in the field browser, three proposed groups, D186.
- [x] Owner: decide the provider item D186 (Guvernul României, from `HG 1088/2021` and `HG 1264/2021`; D181 was rejected as too generic for another entry). Done: `respins` (Respins 2026-10-26).
- [x] Owner: decide the three proposed groups of part 2 (`uat`, `partid-politic`, `beneficiar-fonduri-publice`; 38 groups in all after part 3). `partid-politic` and `uat` also got a `bani-partide` selector in part 3. `beneficiar-fonduri-publice` has the family `achizitii` only because the test needs a family; no existing family fits (a new family such as „Bani publici” is the owner's decision). Done 2026-10-27: `revizuit` in bulk at the owner's request, all members confirmed.
- [x] Owner: decide the eight candidate selectors of five reviewed groups (`siruta`, `cui`, `judet` (three selectors), `localitate`, `voturi-valide` (two selectors); the selectors are in section 5 of `docs/reports/inventory-expansion.md`). Done 2026-10-27: all 24 candidates confirmed in bulk at the owner's request („I'll untangle if I spot mistakes later”).
- [x] Batch C2 part 3 (brief section 8.1, `bani-partide`): the owner's saved Datasette listing. Done 2026-10-26: new reader `baza-datasette` (172 field records in 18 tables, the row count of each table, the 4 views by name, the declared source and licence), the field browser shows the tables and credits the licence, `--import-saved` caches the copy before `--add-sources-file` is resolved, 0 requests.
- [x] Owner: decide the provider item D187 (Ministerul Finanțelor, from the table title `Venituri anuale partide de la MF`; priority `mica`; the listing writes only „MF”). Reject it if a table name is not enough evidence. Done: `acceptat` (Acceptat 2026-10-26 (rând L183)).
- [x] Owner: decide the two groups proposed in part 3 (`subventie-partid`, `donatie-partid`; family `alegeri`, a new family such as „Finanțarea politică” is the owner's decision) and the two new selectors of the proposed groups `partid-politic` (the column `Partid` of 12 tables) and `uat` (`Legenda partide.UAT`). Done 2026-10-27: `revizuit` in bulk at the owner's request, all members confirmed.
- [x] Owner: decide the six candidate selectors of three reviewed groups (`cui` 3, `judet` 2, `perioada-de-referinta` 1; section 5 of `docs/reports/inventory-expansion.md`). The same rule applies as for the earlier candidates: a reviewed group cannot hold a member that the owner has not confirmed. Done 2026-10-27: all 24 candidates confirmed in bulk at the owner's request („I'll untangle if I spot mistakes later”).
- [x] Hide the column `CNP` of `Donatori persoane fizice`. Done 2026-10-26 (owner: „hidden, discarded”): `inventory_datasette.PERSONAL_IDS` discards it; the table counts it in `coloane_omise`. `Nume donator` stays, as the owner named only the CNP.
- [-] Owner, on `db.banipartide.ro`: drop the column `CNP`. Dropped 2026-10-27: another project; the owner handles it there.
- [ ] (postponed by the owner on 2026-10-26) Decide whether a Google Sheet tab over 2,000,000 bytes may be read for its header with `--sample-bytes`. Four tabs of `data-expertforum` answered with more than 2,000,000 bytes (gid 0, 2098148876, 1630617809 and 1272308734) and have no header. Google ignores a byte range, so a bounded read starts the same request again (the first 2,000,001 bytes of each response were read once already).
- [ ] Owner: export the Drive file of the political finance data set and the Drive folder of the three health data sets as CSV from a browser, if their headers are wanted, and import them with `inventory.py --import-saved`. The finance data set holds donor data about persons (keep the header only). The page does not say that the Drive file is a spreadsheet, and a folder cannot be listed without the API.
- [x] Show the facts of a page-declared data set (category, description, related reports) in the field browser. They are in `seturi-date.json` (`seturi` of the page source); the preview shows only the title of the tab. Done 2026-10-27 (v0.39.0, brief `variable-pages.md` part B).
- [x] Review the provider items D176–D185 and the groups `casatorii`, `divorturi`, `studenti`. Done 2026-10-26: the owner decided the providers (7 accepted, 2 rejected, D185 postponed); the three groups were marked `revizuit` in bulk at the owner's request, with their 10 members confirmed.
- [x] Owner: decide D185. Done 2026-10-26: rejected („too specific”). D186 rejected too; the owner's note names Monitorul Oficial, so D188 proposes it.
- [x] Owner: decide D188. Done 2026-10-26: accepted (L184).
- [x] Owner: decide the candidate members of four reviewed groups (19 field records, 10 selectors; the selectors are in section 5 of `docs/reports/inventory-expansion.md`): `perioada-de-referinta`, `judet`, `localitate`, `populatie`. A reviewed group cannot hold a member that the owner has not confirmed, so the new members need the review interface (`Amân`, then `confirmat`) or a decision to confirm them in the file. Done 2026-10-27: all 24 candidates confirmed in bulk at the owner's request („I'll untangle if I spot mistakes later”).
- [ ] Read more tools of `romaniainteractiva.ro` (15 of 22 catalogue tools are not read; the limit of ten sources per entry was reached): `1vot.ro` (campaign spending per vote, 2019–2025: it may use AEP party and campaign finance data, so it matters for `bani-partide`), `geamanuleuropean.ro` (Eurostat regions), `sondajeleromaniei.ro`, `satulcaresestinge.ro` (census 2011 and 2021) and the paths `UniRankingRO/` (in `sitemap.xml`, not in the catalogue).
- [x] (postponed by the owner on 2026-10-26; answered 2026-11-23) Decide whether a response of more than 2,000,000 bytes may be read whole (`locale/` and `harta-notelor/` hold their data in a script of that size). The range read of 600,000 bytes ends before the script. A third option is the browser render of the page with a listing of its literals; the helper keeps only data responses today. Answer of 2026-11-23: a source may exceed the limit when its specification says so (`max_octeti`, hard cap 10,000,000 bytes). Done in batch I2: `locale/` and `harta-notelor/` are read whole.
- [x] Show `seturi_ld` (name, period, licence, `isBasedOn` of a page's schema.org `Dataset`) in the field browser. The facts are in `seturi-date.json`; the preview does not read them. Done 2026-10-27 (v0.39.0, brief `variable-pages.md` part B).
- [ ] Ask the project for the source of the population of a city in Orașe digitale (`pop`, no named source) and for the licence of the index.
- [x] Run the three browser checks of the preview against a build of this branch: `check_preview.py` 111/111, `check_inventory_preview.py` 31/31, `check_data_finder.py` 40/40. Done 2026-10-26.
- [x] Reader for the data that a page script holds as literals, and for the schema.org `Dataset` of JSON-LD (`inventory_literals.py`, format `js-literale`, 21 tests). Done 2026-10-26.
- [x] Make the coverage export and the report know lot `C2` and the state `blocat` for an entry with a recorded blocker and no source. Done 2026-10-26.

## Filter simplification and data provenance — 2026-10-25

- [x] Combine subjects and themes in one `Subiect` filter. Keep old topic URLs working.
- [x] Sort each facet by its current count. Hide options with at most three matches under `Mai multe`.
- [x] Move geography to secondary filters. Stop adding national projects to each named locality's count.
- [x] Separate national totals, nationwide data with local detail, and local reach. Preserve unverified detail explicitly.
- [x] Add evidence-backed data sources, separate from authors and monitored institutions: 26 accepted relations for 11 entries.
- [x] Add 15 source proposals for review. Proposed sources stay out of the public filter.
- [x] Compact the sidebar: inline tags, 260 px width, shorter source labels, grouped Parliament, sources before format.
- [x] Fix the 320 px overflow: the sort controls forced 347 px. The result column and select can now shrink to the viewport.
- [x] Preview inventories in the explorer: result markers, a Date & metodă panel, lazy field search, sources and evidence.
- [x] Add a dedicated data finder preview: all projects/resources, shared variables, accepted sources and target institutions, with evidence and shareable selections.
- [x] Extend the seven proposed business-variable groups in `inventar-concepte.json` with explicit project/field evidence (milestone D, v0.17.0): 30 groups now,
      selector constraints on source, path and role, evidence pins checked by `inventory.py --check`.
- [x] Review the 30 proposed groups (23 are new). Decide each `ambiguitati` entry and each unit fact. A group is a discovery aid, not a join key. Done 2026-10-26: decided by the owner, the rest in bulk at the owner's request (see the commit "record provider and group decisions").
- [ ] Review the inventory preview labels and business meanings before enabling it in the public build.
- [x] Pilot project data inventories: purpose, source datasets, variables/types/units, user inputs, transformations, and outputs.
      Collected documentation for 140 entries; drafted five profiles and 19 field candidates with evidence and completeness.
- [ ] Review the five `observatii/documentare/pilot-inventare.json` profiles. Confirm types and units from data dictionaries or schemas.
- [x] Extend inventory drafts to all 140 entries. Reuse source records and shared schema models; keep evidence kinds distinct.
- [ ] Review the 2,302 structured field records and 308 control candidates. Map technical paths to business variables, meanings and units.
- [ ] Resolve unconfirmed inventories for 62 entries; a missing static schema does not prove that the project has no data.
- [ ] Inspect the protected Monitor Energie contract only if public documentation becomes available; the linked URL returned 401.
- [x] First structured-source pass beyond the pilot: 25 retained source URLs, 14 projects with field records.
      A Făcut?’s three edition pages now contribute an actual search control; their raw data schema remains unconfirmed.
- [ ] Correct or report INS llms examples: POP101A is absent (earlier measurement); ACC102B is workplace accidents, not GDP (measured again 2026-10-25,
      same body hash). The list route and the ACC102B, POP107D, LOC101B, TRN139A and GOS104A metadata routes work.
- [ ] Add browser rendering or document-format extraction where static HTML and llms.txt leave gaps.
      Done in v0.14.0: the fetcher detects binary bodies (`format-binar`) instead of decoding them. No spreadsheet or PDF reader yet.
- [x] Review D132–D146 in `data/taxonomy-v2/integrare/revizuire.csv`. Confirm the provider and evidence before accepting each relation. Done 2026-10-26: decided by the owner, the rest in bulk at the owner's request (see the commit "record provider and group decisions").
- [ ] Continue provenance and geographic-detail review. 129 entries have no accepted source; 130 have no verified data detail.
      Empty fields can also mean not applicable. Do not infer a provider from monitored institutions or authors.
      Do not infer complete county or locality coverage from national reach.

## Inventory review and public data finder — 2026-10-25

- [x] Local review interface for provider items and variable groups (brief: [review-ui.md](briefs/review-ui.md); v0.20.0).
      `python3 scripts/review_ui.py` serves it on 127.0.0.1. It adds per-group and per-selector review states to `inventar-concepte.json`
      (the finder hides `respins` groups and `exclus` members and shows a state badge). No real item or group was decided.
- [ ] Run `node --check scripts/templates/review_ui.js` and `scripts/check_review_ui.py` in `validate.yml`. A workflow change was outside the brief.
- [ ] Decide whether accepting a provider should pin the hash of its evidence page. D132–D146 record no hash, so the tool shows them as `fără amprentă`
      (readable, never `verificat`). A pin needs a convention or a column; `relatii.csv` has none today.
- [ ] `inventory_report.py --check --data-dir <other root>` still compares `docs/reports/inventory-expansion.md` under the repository root.
      The review tool's check panel shows that report as out of date on a copy of the data root whose decisions differ. Add a `--report` path if copies need a clean check.
- [x] Owner review: decide D132–D162 and the 30 groups with the interface. Done 2026-10-26: decided by the owner, the rest in bulk at the owner's request (see the commit "record provider and group decisions").
- [x] Group the variable groups into families (identifiers, geography, time, then subject areas); the finder groups its variable facet by family.
- [x] Per-project table of variables at `/date/lista/`: one row per entry with fields, one column per family, normalised names only, and a count of ungrouped fields ("Altele").
      Desktop first; the table scrolls horizontally in its frame.
- [x] Project variables profile page: the source field names (`source:field`) of one project, by family and by source. The table above leaves them out on purpose. Done 2026-10-27: `/date/<slug>/` (brief [variable-pages.md](briefs/variable-pages.md), part A).
- [x] Let an editor add a field that the extractors missed: a hand-edited file with slug, source URL, name, locator, role, declared type, unit,
      description and an evidence fragment; `inventory.py` merges it as an editor-added field and `--check` verifies the fragment. Entry from the review interface.
      Done 2026-10-27: `observatii/inventare/campuri-editor.csv` (brief [variable-pages.md](briefs/variable-pages.md), part C). The form in the review interface is the item at the top of this file.
- [x] Publish `/date/` on the public build. Done 2026-10-26 (v0.25.0) at the owner's request, without a brief: the review was complete,
      so the labels follow the review state; the Pages workflow builds with `--with-inventory`, and CI runs the inventory browser checks.

## Inventory expansion — implemented 2026-10-25 (milestones A–E, v0.14.0–v0.18.0)

Implementation handoff: [inventory-expansion.md](briefs/inventory-expansion.md).
The brief fixes the batch, evidence rules, preservation requirements and acceptance report.

Baseline: 127 projects/resources; 14 have structured field evidence. Another 113 have no extracted structured fields.
The 2,302 field records are source paths, not independent business variables. Seven business groups are proposed.
The 62 unconfirmed profiles cover the full 140-entry catalogue, including organisations; this is a different measure.

- [x] Batch H, owner downloads of 2026-11-01: `harta-digitalizarii-primariilor` (the map is an iframe on GitHub Pages that loads `digitalizare_data.json`; 38 fields) and `monitor-energie` (saved page of the archive; 241 field records, of which about 70 are interface configuration, not data). `accesinfo` hidden (Google Play test link, beta; owner decision). `ong-camera-deputatilor`: the owner says that the address does not exist; the entry is an official register of the Chamber, so no profile is planned. Review the entry (dead address) in the catalogue.
- [ ] `hotarari`: the saved statistics page (aggregate counts only) is kept in `tmp/`. The site's usage policy reserves text and data mining and bars systematic extraction of the structure of the site. No profile; the owner decides if one counts as citation.
- [ ] `evermed`: the saved result page shows clinic cards (distance, specialty, legal entity, address, schedule, a phone code) with no key names. Needs a generic reader for card layouts; the search inputs are `specialty`, a place and a radius.
- [x] `monitor-energie`: the saved `llms.txt` is imported with the new reader `llms-api` (12 fields: five endpoints, example parameters and the key names). Done 2026-11-02.
- [ ] Batch H, tools to build: (a) a persons-safe reader for the key mapping of a script bundle (`465`: one-letter keys mapped to named fields in code; schema only). (b) A reader for the form fields of a PDF template (`econtractauto`). Not planned: Firestore and Supabase sources (`radar-digital`, `tipizatul`, `amscapat`) need the key in the bundle; the inventory never uses it.
- [x] Batch I: source audit of twelve entries with an inventory row and no field ([brief](briefs/inventory-batch-i.md)). Done 2026-11-23. Ten entries now have structured sources (24 sources, 985 field records); `cat-costa-un-vot` and `cate-voturi-aduce-un-primar` stop at the persons rule (see below and Verified limits). Report: `docs/ACTIVITY.md`.
- [x] Batch I2: persons mode of `js-literale`, size exception `max_octeti`, range read of three large CSV files, one `lipseste` per-measure file ([brief](briefs/inventory-batch-i2.md)). Done 2026-11-23. Report: `docs/ACTIVITY.md`.
- [ ] Batch I, open decisions for the owner: (a) the collection `partid` of `sondajele-romaniei` (`date.js`) maps names of candidates to parties, and the reader copies three example keys. Decide whether the source needs the persons mark; with the mark it has no reader (`js-literale` has no persons mode), and `--retire` removes it. (b) `satul-care-se-stinge`: three CSV files of the repository (`uat_etnie`, `uat_religie`, `uat_activitati_2021`) are over 2,000,000 bytes; the postponed decision on large responses decides whether they are read. (c) `lipseste`: the file `data/solicitari-544.csv` and the 370 files `data/masuri/<id>.json` are not added. (d) `civiti`: decide whether to look for a public API of the reports (needs the bundle of the web app; the persons mark would apply). Answers of 2026-11-23 (batch I2): (a) `sondajele-romaniei` carries the persons mark and the new persons mode of `js-literale`; (b) the three CSV files are read by a range read of 200,000 bytes; (c) one per-measure file is added, `solicitari-544.csv` is not. (d) is still open.
- [x] Batch I, tool to build (extends item (a) of batch H): a reader of script literals and data islands with a persons mode. It blocks `cat-costa-un-vot` (candidates with name, party, spending and votes, as a script literal), `cate-voturi-aduce-un-primar` (names of mayors in a JSON data island of a page of 2,163,390 bytes; the island ends at byte 690,546, so a 700,000-byte range read reaches it) and `465`. The persons rule allows only `csv`, `json`, `json-esantion` and `rsc-json` for a marked source. Done 2026-11-23 (batch I2): the persons mode of `js-literale`; `cat-costa-un-vot` and `cate-voturi-aduce-un-primar` have sources. The item `465` is not part of batch I2.
- [~] Batch G: finish the source audit for ten entries of „De analizat”. AI Aflat and Monarh AI have 455 field records, `destraja` 80 (2026-10-31, reader `rsc-json`); seven entries still need a structured export, a stable schema, or an unblocked source. See [batch G](briefs/inventory-batch-g.md).
- [x] Implement [inventory evidence storage](briefs/inventory-storage.md), including `observatii/inventare/randare/`. Prefer keeping raw browser captures outside Git. Preserve compact discovery evidence and committed profiles required for offline builds. Define how original captures are retained, retrieved, and verified. Report unavailable evidence explicitly.

- [x] Write the implementation specification and a copyable prompt for a fresh session.
- [x] Fix targeted/offline preservation before new collection (milestone A, v0.14.0). `inventory.py` now reads the tracked state first.
      `--only` changes only the selected projects. A smaller file limit keeps earlier members. A failed refresh keeps the last evidence.
      `descoperiri.json` holds 59 discoveries (25 active, 34 found but not admitted). 34 new offline tests cover the failure modes.
- [x] Deepen INS (milestone B, v0.15.0): the dataset listing (3,368 datasets; llms.txt says about 3,600) and five verified metadata records
      (ACC102B, POP107D, LOC101B, TRN139A, GOS104A) with dimensions, unit options, period, geographic levels and the declared source note.
      Each dataset has the project-use evidence that named its code. 6 requests. The mirror's period ends earlier than the projects cite (see ACTIVITY).
- [x] Deepen the other existing inventories where a named gap exists: six more sources (data index, 2025 company financials, parameter index,
      law source manifest, two Romania Transparentă files). 6 requests. 28 documented candidates stay unfetched (codurbanism 26, one each elsewhere).
- [ ] Fetch the 26 codurbanism data files only if a reviewer needs them; its `source-manifest.json` already names the sources.
- [ ] Verify the INS `POP101A` example route again with a fresh request. The 404 in the brief is not re-measured here.
- [x] Investigate the bounded batch of 12 entries (milestone C, v0.16.0): all 12 have structured sources now; see `docs/ACTIVITY.md` for outcomes and blockers.
- [x] Inspect rendered pages and their public data requests where static collection is incomplete (4 navigations). Repository files at recorded commits are read
      for 5 repositories. HTML and markdown tables are read; spreadsheets and PDF files are not (no selected entry needed them).
- [ ] Tell the `desprefemicid.ro` owners that the page script contains an Airtable access token. This pass did not contact them.
- [ ] Re-run the `aerlive.ro` render with a third navigation and keep the data response (`/wp-json/api/v1/data?city=BUC`, 12,647 bytes). It needs permission beyond the two-page limit.
- [ ] Read the other 74 Dignitas patches (or its running database) to complete the table list; read the Scramble API documents of Rezultate Vot if they are public.
- [ ] Ask for the working EuropeScope API documentation (`/api/docs` returns 404) and the Registrul Firmelor API schema (a free key is needed; none was requested).
- [x] Add the DemoANAF `api-docs` page to its inventory (v0.21.0, reader `html-api-docs`): 60 operations, 113 inputs and 6 response members, compared with `openapi.json`
      (14 operations and 22 inputs only on the page). 4 requests. See `docs/ACTIVITY.md`.
- [x] Count a record that restates another source (`in_contract`) once. `inventory_state.counted_fields` drives the profile and report counts;
      the preview folds the restatement into the restated record as `also` evidence. DemoANAF: 221 → 130 counted fields; finder card 85 → 57; `cui` evidence 5 → 3.

- [x] `harta-firmelor.ro/date` lists "Surse" for each dataset: provider evidence for D136–D139 (ONRC, ANAF, SICAP/SEAP, Monitorul Oficial). Done 2026-10-25 (v0.24.0) from copies that the owner saved
      from their browser (`/date` and `llms.txt`, 20:39 +02:00), kept with `inventory.py --import-saved` and `collect_docs.py --import-saved`: no request was made. Reader `html-carduri-csv`: 8 datasets,
      40 fields with a declared description, 1 unit, no type. D136–D139 now cite the retained text (`verificat`); D170–D173 propose the other providers the page names (Ministerul Finanțelor, the courts portal, BPI, ANRM).
      Every automated request gets HTTP 429 from a Vercel Security Checkpoint, and `llms.txt` forbids automated extraction (see Verified limits).
- [x] Decide D136–D139 and D170–D173 in the review interface. The page labels are `ONRC — Registrul Comerțului`, `ANAF — evidența fiscală`, `SICAP — achizițiile publice`, `Monitorul Oficial, partea a IV-a`,
      `MFP — bilanțurile`, `Justiție — dosarele`, `BPI — Buletinul Procedurilor de Insolvență` and `ANRM — licențe și permise miniere`; `Geocodare — adresele pe hartă` names no provider and has no item.
      The page does not name the operator of the courts portal or the publisher of the BPI; D171 and D172 say so. Done 2026-10-26: decided by the owner, the rest in bulk at the owner's request (see the commit "record provider and group decisions").
- [ ] Group candidates from the `harta-firmelor` columns, for the owner to review (nothing was added to `inventar-concepte.json`): the seven `year` columns look like members of `perioada-de-referinta`
      (the reference year of an aggregate row; each file dates a different event). `employees_reported` (a sum over balance sheets) and `median_turnover_lei` (a median) are not `numar-salariati` / `cifra-afaceri`:
      those groups hold the value of one company, and their notes already keep national aggregates out.
- [ ] If more columns are needed than the page lists: ask `harta-firmelor.ro` for a key to the official API (`https://api.harta-firmelor.ro/docs`, keys on request) or for the CSV headers. Do not download the CSV files.
- [ ] Show the origin of an owner-saved copy in the review interface. The evidence panel says "sursă păstrată" for it; the record has `origine` `copie-salvata-de-proprietar`.
- [x] `registru.horecaos.org/surse` names nine sources. D153–D156 (ONRC, ANAF, Ministerul Finanțelor, SEAP) already cited it; done 2026-10-25 (v0.24.1): D174 proposes OpenStreetMap and
      D175 proposes the courts portal (Ministerul Justiției, marked „în lucru” on the page). The retained text of 2026-10-24 (sha256 `81cd22875d06a3b4`) holds every source, so the owner's copy of 2026-10-25 was not imported.
      D140 and D141 (candidates from the description, with rows L140 and L141) now point at D153 and D154, which carry the evidence.
- [x] Decide D140/D153 and D141/D154 for `registrul-firmelor`: each pair names the same provider. Accept the item with evidence and close the other one as a duplicate. Done 2026-10-26: decided by the owner, the rest in bulk at the owner's request (see the commit "record provider and group decisions").
- [-] Propose BPI and Monitorul Oficial Partea a IV-a for `registrul-firmelor`. Reason: the page marks both „cerut oficial”, so the project does not have their data yet. Its insolvency state comes from the ONRC
      status codes (D153). Propose them when the page says that the data arrived.
- [ ] Shorten the provider names that the bulk acceptance of 2026-10-26 made public. Some carry the route or the scope in parentheses, for example
      „SICAP / SEAP, distribuit de data.g4d.ro”, „Ministerul Finanțelor (situații financiare, prin data.gov.ro)” and „INMH (presiunea atmosferică, stația meteo Rădăuți)”.
      The same provider then has several public names. Edit `obiect_literal` in `relatii.csv`, or add a canonical provider list.
      Done for SEAP on 2026-10-26 (owner decision): the six accepted rows that said „SICAP / SEAP” in three forms now say „SEAP”.
- [ ] Check the four accepted providers that cite only the project's home page as evidence: D140 and D141 (ONRC and ANAF, `registrul-firmelor`), D142 (SICAP / SEAP, `achizitii-directe-ti-2026`)
      and D146 (SICAP / SEAP, `sicap-ai`, no retained copy). D140 and D141 could cite `https://registru.horecaos.org/surse` instead (D153 and D154 hold that evidence).
      Since 2026-10-27 D146 has a retained text: the README of `ciocan/SICAP.ai` (at the commit `6697c80`) says „folosind date din Sistemul Electronic de Achiziții Publice (e-licitatie.ro)”; it is in the cache and in the registry of `sicap-ai` as evidence of its repository sources. The relation L146 still cites the home page.
- [x] A guard for sites that forbid automated access (brief: `docs/briefs/do-not-fetch.md`). Done 2026-10-26 (v0.26.0). `data/taxonomy-v2/colectare-interzisa.csv` lists the hosts; `common.forbidden(url)` is the one check.
      `profile.py`, `review.py`, `collect_docs.py`, `inventory.py` (also `--probe`) and `render_pages.py` call it before every request and for each redirect hop. A listed host gets no request; the state is
      `colectare-interzisa` with the `motiv`, never an error, a failed attempt or `offline`. `validate.py` checks the file. First row: `harta-firmelor.ro`. `search.py`, `sheets.py` and `form.py` request only APIs (checked).
- [ ] A test that finds a new request path without the guard. Today a person must remember to call `forbidden()` in a new script (the rule is in `CLAUDE.md`). A stdlib test could scan `scripts/*.py` for
      `urlopen`, `httpx`, `.goto(` and `chromium.launch`, and require the import of the guard or an entry in a short allow-list (`search.py`, `sheets.py`, `form.py`, `check_*.py`, `cutover_v2.py`).

### DemoANAF — paused 2026-10-25

**Conclusions.** Three sources: `openapi.json` (46 operations, 95 parameters, no response schemas), the `api-docs` page (60 operations, 14 and 22 inputs
only on the page, response envelope only) and the INS dataset POP107D that the site cites. 130 counted fields, all request inputs except the envelope.
DemoANAF is a strong source of request keys (CUI, CPV, county, locality, year), and an unknown source of returned fields. Every operation needs a Pro key
(some accept x402 per-request payment), so nothing was called.

**Hint for resuming.** First run `python3 scripts/inventory.py --only demoanaf` and read `comparatie_contract` in `seturi-date.json`: a contract that gains
response schemas answers the main gap without contact. Otherwise ask the project for a response schema or an example for `company`, `financials` and `health`,
and mention the untranslated keys `ep.seap-cpv-top.description`, `ep.seap-cpv-analysis.description` and `cache.6h`.

- [ ] Use `https://demoanaf.ro/surse-date` as provider evidence. The page is collected (kind `metodologie`, 2026-10-24, sha256 `fcef2fc7f9b21d35…`), but only its
      POP107D line was used. It lists 12 sources with publisher, fields, refresh rate, the feature that uses each, and a "Sursă" link:
      ANAF contributor data and balance sheets (`webservicesp.anaf.ro`), ONRC via data.gov.ro, Ministerul Finanțelor (financial statements; local budget execution),
      INS (POP107D, FOM104D, FOM106E, RPL 2021), MIPE/AFIR, OpenStreetMap, BNR, VIES (European Commission), Monitorul Oficial Partea IV ("disponibilitate neverificată"), ANAF press releases.
      Re-point D132–D134 (ANAF, BNR, ONRC) to this page with exact fragments, and add proposals for the others. It also declares balance-sheet fields
      (cifră de afaceri, profit net, număr angajați): text evidence for `cifra-afaceri`, `profit-net`, `numar-salariati`. DemoANAF also offers an MCP connector (`/conector-mcp`).
- [ ] (paused) Response fields of DemoANAF: schema or example from the project.
- [ ] (paused) Review the 22 inputs that only the page documents and the 4 contract inputs that the page lacks (`comparatie_contract`).
- [ ] (paused) Group candidates: `cuis` (batch body, `string[]`) → `cui`; `year` → `perioada-de-referinta` (`dateFrom`/`dateTo` are filter bounds, keep them out);
      `metric (cifra|profit|angajati)` is a parameter value, not evidence for turnover, profit or employees.

### Related catalogues

- [ ] Look for correspondences with [ro-api-hub](https://github.com/Jamaalx/ro-api-hub) (catalogue of 125 Romanian public and private APIs).
      It is already a catalogue entry (`ro-api-hub`) whose `catalog.json` and `catalog.schema.json` are inventoried (53 fields). Next: map its services to
      catalogue entries and accepted providers (ANAF, BNR, ONRC, INS, AEP, SEAP), and its declared request fields to the variable groups. Correspondence only; no import.
- [~] Baby INA: an MCP server that finds the catalogue entries for a question (owner request, 2026-12-04; the earlier idea of this item).
      Spec: [`specs/baby-ina.md`](specs/baby-ina.md). Version 1 returns the entries, the reason of each match and an access recipe; it calls no model and no upstream.
      - [x] Spec, briefs and the drafted evaluation set (50 questions), 2026-12-04, branch `baby-ina`.
      - [x] Prepared the [routing pilot](../ina/eval/routing-pilot/README.md) at `b776add`. The lexical probe found 10/10 routes and abstained on 0/2 unsupported tasks.
      - [x] Prepared the [local implementation handoff](briefs/baby-ina-build.md) for v0.94.0. It covers index admission, replay, recipes, both MCP transports and the three evaluation counts.
      - After the first working build, use the [post-alpha review](#baby-ina-post-alpha-review).
      - [x] Owner, 2026-12-05: an index outage can delay an author's opt-out by 24 hours at most. Built: `INA_INDEX_MAX_AGE_S` (default 86400) in `ina/server.py`, spec 5.6, class `AgeBound` in `scripts/test_ina_server.py`.
      - [ ] Collect six independently worded user questions. Have a second reader label them before the builder runs the holdout. Score usable next steps with the first working MCP client.
      - [x] Owner, 2026-12-04: the evaluation set is accepted as a start; the recommendations O1 to O6 of the spec are accepted (host `api-civtech.gov2.ro/mcp`, licence sentence, bulk acceptance of drafts, all four sections, API links decided one by one, the call log not published); the opt-out by `ascuns` is confirmed.
      - [x] Build: [`briefs/baby-ina-build.md`](briefs/baby-ina-build.md) (index, checks, tool layer, adapters, evaluation, drafts), 2026-12-05, local branch `baby-ina-build`, not yet committed. Report: [`reports/baby-ina-build.md`](reports/baby-ina-build.md). Actual index (generation `02e9234302f4`, 201 entries): answer 39/41, none 4/4, hidden 2/2, broad 3/3, target met. Pilot at tool level: discovery 10/10, usable next steps 10/10, refusals 2/2. Baseline B: 41/41, 4/4, 2/2, 3/3. `ina/check_server.py`: 26 of 26.
      - [x] Designer: spec 5.4 and Appendix B state the evidence rule (2026-12-05; report section 15).
      - [ ] Two answer questions fail on the actual index: A13 (court file) and A25 (road pothole). They need vocabulary; see section 6.2 of the report.
      - [x] Owner: drafts accepted in bulk, minus weak rows, 2026-12-05: `intrebari.csv` 340 `acceptat` and 7 `respins`; `ina-alias.csv` 507 `acceptat` and 8 `respins` (report section 15).
      - [x] Owner (O5), 2026-12-05: 16 typed links on 15 entries in `intrari.csv`; access items 263 to 274 (report section 15).
      - [ ] Owner: the access links of `lista-firme`, `banii-nostri` and `statul-meu` stay untyped: the only address on record is an example call. Done on 2026-12-05 (owner): `ins-gov2` has `api:https://ins.gov2.ro/api.html` and `mcp:https://api-ins.gov2.ro/mcp`; `insseption` has `api:` on its reference page.
      - [ ] Owner: confirm the typed links of `org-gov2` and `solomonar`; they rest on the inventory only. Done on 2026-12-05: the owner gave the `monitorul-ai` endpoint, `mcp:https://monitorul.ai/mcp/server`.
      - [x] Owner, 2026-12-05: the 27 example questions Q348 to Q374 are `acceptat` (16 projects). Index at reference date 2026-12-04: generation `2b854df9cc6a`, 367 example questions; answer 41/41, none 4/4, hidden 2/2, broad 3/3; the pilot refuses P11 and P12.
      - [ ] Editor: `bani-pierduti` has no description, so no example question can come from the catalogue. Write its description first.
      - [ ] Designer: update the P09 key of the routing pilot. `insseption` now has a typed API address, so the client can give it.
      - [x] Phrase rule decided, 2026-12-05: `hybrid` (a one-word phrase needs the exact folded word; two or more words can match on stems); setting `phrase_match` with 4 tests (report section 15).
      - [ ] Designer: add a token-overlap warning to `validate.py`. The current warning catches only exact folded equality.
      - [x] The six aliases that the phrase table cannot use (`how-to`, `MF`, `MJ`, `MO`, `IT`, `IA`) are `respins` (2026-12-05). The stop list still applies to both languages for every `lang`.
      - [ ] Note for the deployment brief: behind a proxy that is not on 127.0.0.1, all clients share one rate-limit key. `get_project` for `sicap-ai` is 30,242 of 32,768 bytes; more accepted cards will trigger the shortening path.
      - [ ] Owner: confirm the O2 licence sentence as it appears in the index (`licence.text`).
      - [ ] Designer: should spec section 8 check the values of `sursa`? The build has no such check.
      - [ ] Designer: the prefix5 limits (words of 4 letters or fewer; `department`/`departe`). A fourth variant is a spec change.
      - [ ] Run the routing pilot through a real MCP client application. An approximation ran on 2026-12-05 (12 agents with the local tools; report, section 16): discovery 10/10, usable next steps 10/10 by the key, correct refusals 2/2. Freeze the retrieval settings before scoring the six independent questions.
      - [x] Deployment brief, part A, 2026-12-05: `ina/deploy/` (unit, settings example, tunnel ingress lines, `deploy.sh`, steps for the owner) and `scripts/test_ina_deploy.py`. No step ran on the VPS.
      - [~] Owner: part B of the [deployment brief](briefs/baby-ina-deploy.md). Done on 2026-12-05: Baby INA answers at `https://api-civtech.gov2.ro/mcp` (v0.95.1, tunnel `tempo-api`). Measured from outside: GET 405, four tools, a search answers with generation `cb93de4d9412`, a 70,000-byte body gets 413, a burst of 70 calls gets 60 answers and then `busy`. The limit is for each client (2026-12-05, 16:15 to 16:18 UTC): one network sent about 470 calls each minute and got 60 answers each minute, then `busy`; in the same minutes 12 calls from the VPS got no `busy`. Limit of this check: the VPS loop read only the word `busy`, not the full answer. Open: DEP02, DEP03, DEP05 and DEP06. Steps and problems seen: [ina/deploy/README.md](../ina/deploy/README.md).
      - [x] Present Baby INA on the site (owner's request, 2026-12-05): a link in the header and a link in the footer, both to `docs/baby-ina/explicatie.md` on GitHub; section 11 of `docs/METODOLOGIE.md`; a line in `llms.txt`. Done 2026-12-05 (branch `ina-site-links`, v0.96.0). The owner decided: do it now, and link to the GitHub document. The acceptance checks of the hosted service are not all complete; the documents say "alpha".
      - [x] Owner, 2026-12-05: P07 of the pilot stays as it is. `get_project` returns the address of an access item with `automatedAccess: interzis`, with that condition. Reason: the fastest route to a usable answer. Cost: a client can repeat the address of an API or an MCP server that it must not request.
      - [ ] Pull request #10 (`baby-ina` → `main`) is open. The merge publishes `site/ina/index.json`.
      - [ ] Pre-existing defect at `v0.94.0`: `test_inventory_report.Coverage.test_the_tracked_files_are_current` fails (a tracked generated file is stale). Regenerate it with `scripts/inventory_report.py`.
      - [x] Merge, 2026-12-05: `baby-ina-build` is merged into `baby-ina` (`072edfe`), local only. The post-alpha review queue was committed first (`2d8876f`); `ACTIVITY.md` keeps both texts.
      - [ ] Hosting: [`briefs/baby-ina-deploy.md`](briefs/baby-ina-deploy.md) (draft; waits for the build).
      - [ ] Version 2, places: read the per-UAT links of `ciulei` (`data/uat-links/`, 8 services, 16,339 observed rows) so that a locality in a question returns the direct page of each project. Needs a brief in `ciulei` and a spec section (spec section 10).
      - [ ] Report to the owner of `ciulei`: two `civtech_slug` values of `data/uat-links/services.csv` differ from the catalogue slugs (`cecumparaprimaria` → `ce-cumpara-primaria`, `romaniatransparenta` → `romania-transparenta`).
      - [x] Explainer and documentation (owner request, 2026-12-04; session `baby-ina-evanghelist`): `docs/baby-ina/explicatie.md` (RO, public), `cum-functioneaza.md` (RO, scope and logic), `note-for-authors.md` (EN, for each project's author). Placeholders for O1 and O2.
      - [ ] Owner: review the three documents of `docs/baby-ina/` before the note goes to the authors (owner, 2026-12-04: "a bit later"). Committed as `e8e08f2` (v0.92.0).
      - [x] Replace the placeholders O1, O2 and O6 in `docs/baby-ina/` with the decided values (spec section 12), 2026-12-04.
      - [ ] Owner: decide whether an opt-out that keeps an entry on the site is necessary (not in the spec).
      - [ ] Defect found on 2026-12-04, not from this work: `test_inventory_report.Coverage.test_the_tracked_files_are_current` fails at `88f4c7b` (the tracked report lacks the row of `acelasi-drum-cu-trenul`). Fix: run `scripts/inventory_report.py` and commit its files.
      - [ ] Later: direct answers through adapters declared in data, with the consent of each project (spec section 10); a step for example questions in the skill `add-new-url`.
- [ ] Idea, not decided: a static, read-only JSON API over the inventory (variables, projects, sources, evidence), generated by `build.py` and described by an OpenAPI file.
      Preconditions: the owner review, stable group ids, and a state on every assertion so that proposals are never served as facts.
- [x] Extend the business dictionary with evidence-backed aliases, descriptions, roles, units, periods and geographic levels (milestone D).
      Identifiers, dimensions, measures and one derived output are separate categories. Review each proposed equivalence before treating it as a join key.
- [x] Record newly verified providers as proposals: 16 review items D147-D162 (producer, distributor and project author kept apart). No live relation changed.
- [ ] Review the 15 pending provider relations D132-D146 and the 16 new items D147-D162. Keep source organisations separate from target institutions.
- [x] Report coverage by entry, variable definition, type, unit and provider evidence (milestone E, v0.18.0): `observatii/inventare/acoperire.csv` and
      `docs/reports/inventory-expansion.md`, regenerated by `scripts/inventory_report.py`. Blockers and sampling limits are listed per entry.

### Baby INA post-alpha review

Start with the first working MCP and the index built from actual editorial states. Record the code revision, index generation and client version with each result.

- [ ] Run the [12-question pilot](../ina/eval/routing-pilot/README.md) through a real client. Score discovery (/10), usable next steps (/10) and correct refusals (/2). For each failure, compare the tool response with the client's final advice. Recheck the ONRC, passport appointment and emergency waiting-time cases together.
- [ ] After freezing the settings, score the six independently worded questions once. Record the expected action, what the person could actually do and the first step that failed. Report these results separately from tuning.
- [ ] Inspect the actual index on both transports. Try an accepted download, an API description, an external file belonging to a blocked project and an archived entry. Check the URL, access condition and status shown to the person. Use the recorded evidence without fetching project URLs.
- [ ] In an isolated catalogue copy, hide a visible fixture entry and publish a new test index. Check search, direct lookup, variable lists and refinement counts after refresh and restart. During a simulated outage, measure how long the old entry remains visible against the owner's cache-age decision.
- [ ] Measure cold startup, warm search and the largest project response. Record sample size, median and p95 latency, process memory, envelope bytes and full MCP response bytes. Check whether a client still receives the access recipe at the response limit. Use those measurements to prioritize optimization.
- [ ] After the first hosted day, compare the client-visible logging notice with the application log and rotation settings. Use synthetic calls to verify the fields recorded for accepted and rejected requests. Report aggregate call counts and the share of `no_match`. Keep raw questions in the private log.

## v2 migration completion — execution checklist (brief: `docs/briefs/v2-migration-completion.md`)

Branch `taxonomy-v2-migration`. Production stays on v1. No Google, workflow, deploy or release action.

- [x] A. Enrichment on explicit roots: `profile.py`, `search.py`, `review.py --data-dir`; profile merge; label hashes and coverage; copyright date.
- [x] B. Sheets and Form for v2: new tabs, `_sync` marker as the base, 3-way pull, blocking validation, offline round trips, Form plan and importer.
- [x] C. Frontend audit defects in `site-v2/`: failed data load, noscript, canonical, observed dates, methodology page.
- [x] D. Review queue: reconcile R001–R066 with the integration copy; `tehnic` state for non-editorial items; a recommendation on every open item.
- [x] E. CI: tests, v2 validation and preview build, JS syntax, browser checks, workflow lint; path filters for `site/`, `site-v2/`, workflows.
- [x] F. Cutover preparation: runbook, a dry-run check of the cutover, documentation of the v2 model.

### Owner decisions and external activation (nothing here was done; each needs the owner)

Editorial, in this order (runbook `docs/briefs/cutover-taxonomy-v2.md`):
- [x] Merge `taxonomy-v2-migration` into `main` and push (2026-10-22, owner instruction; this deploys the v1 site with the noscript block, the footer methodology link,
      and the `last_activity` correction: 2 `stale` and 19 `score` changes). Then push. Optional: bump `pages.yml` and the Sheets workflows' action versions after the first green `validate.yml`.
- [x] Detach the integration copy: the owner ran `--detach` on 2026-10-21 (recorded commit 97304fa); `integrare/pachet.json` committed on 2026-10-22.
- [x] Decide the 66 open review items (2026-10-22, owner delegated the decisions): 65 closed with their recommendations; C009 left the queue with `incentru`.
- [x] Moldova area ID `tara:MD` and vocabulary proposals (2026-10-22): accepted `tara:MD`, `tehnologie:retea-de-senzori`, `scop:sustenabilitate-presa`;
      deferred 6; rejected `regiune:europa-de-est`. `form.py --write-map` ran; `data/form-v2.json` did not change.
- [x] C013 `nu-astepta-supereroi`: set to `national` + `tara:RO` (2026-10-22).
- [ ] Write a tagline or description for the 12 live entries without text (see the audit item); decide whether that becomes a publication rule.
- [x] Accept the entries (`clasificare_stare=acceptat`). 2026-10-22: 121 accepted in bulk on the owner's instruction, not one by one. The owner gave up `incentru` (parked domain, no text, no evidence), so it left the catalogue. 140 entries, all accepted.
- [ ] Product: introduction text and audience, the rotating jokes, the sort options, and a curated launch date (all in the audit section).

External (Google, GitHub), after the editorial work:
- [ ] Sheets v1: allow Actions to create PRs; decide the `demoanaf` cell; run `sheets-push` with `force` once to create `_sync`. Do not require `validate / sheets-pull` in branch protection.
- [x] Sheets v2: tab `v2-intrari` (gid 541482181 in `setari.json`) holds the 140 entries; marker 3989209 (2026-10-22).
- [x] Form v2: option B chosen on 2026-10-22. The live Form keeps the v1 questions; an editor copies each proposal into `intrari.csv`. Open: implement `form.py --apply` for a v2 root, or edit the Form by hand (option A).
- [x] Cutover: applied by the owner on 2026-10-22, merged as pull request #4 (merge commit fda9545) and deployed. Post-deploy checks passed (see ACTIVITY). Rollback: revert the merge commit.
- [ ] Protect the v1 Sheet tabs `proiecte` and `orgs` (by hand in Google Sheets; runbook step 4).
- [ ] Rewrite the documents for v2 as the public model: the README section "Editing the data", the contributor routes in CONTRIBUTING.md (confirm the route: Form or issue, then an editor copies into `intrari.csv`), the v1 diagrams in ARCHITECTURE.md, and the "preview" wording in DATA-SCHEMA.md and the specification.

## mariuscomper.uk import (2026-10-21)

- [x] Add the 20 pages to `proiecte.csv` (v1), profile them, search them. 19 remain.
- [x] Classify the 19 entries in the v2 integration copy (2026-10-22, after the detach; accepted, confidence `medie`; profile and search rows copied into `observatii/`). Review the facets.
- [-] `tuneluri-feroviare`: dropped by the owner on 2026-10-22 (weak civic fit: a rail-engineering map, no public-interest question).
- [x] At the cutover, put the 19 entries' profile and search rows into `observatii/` (19 rows in `profil.csv`, 213 in `mentiuni.csv`). Done on 2026-10-22, after `--apply` dropped `--baseline`.
- [x] `sheets-pull`, then push, so the v1 tabs get the 19 rows (2026-10-22; see ACTIVITY).
- [ ] Review the 3 entries in `altele` (`ani-de-pensie`, `pensie-din-bursa`, `trei-din-patru`); v1 has no pensions or education domain.
- [ ] Review the kept search results for name collisions: `iqads.ro` (6) and `republica.ro` (3) name a "Marius Comper"; the law-coverage results of `codurbanism` discuss the law, not the page.
- [ ] Decide the `--prune-only` drift: on `HEAD` it changes `regula` on 53 rows and `mentions` on 10 other entries. The import reverted it; review it as a separate change.

## Taxonomy v2 — isolated proposal (spec: `docs/specs/taxonomy-v2.md`)

- [x] Copy all 122 entries into `data/taxonomy-v2/intrari.csv`, with separate subject, purpose, capability, format, technology, and geography facets.
- [x] Supply 125 defined concepts, including 13 local browsing subjects, and a complete crosswalk for the used v1 terms.
- [x] Preserve all eight original top-level data files as hashed snapshots. Keep working observation copies separate.
- [x] Verify 22 EuroVoc target identifiers and Romanian/English labels through the official endpoint. Leave semantic mappings proposed.
- [x] Preserve 86 source attributions without guessing their roles. Supply 66 specific review items and the initial assignment evidence.
- [x] Document the column contract, editing process, integration functions, migration order, and acceptance checks.
- [x] Validate the initial copy and JSON export. Run 12 focused integrity checks on temporary copies.
- [x] Add the Mermaid model overview and complete vocabulary diagrams, with an exporter that reads all 125 concepts.
- [x] Specify the visible filter labels, progressive disclosure, multi-select logic, counts, and grouping behaviour.
- [x] Record the agreed draft.2 revision: single-valued maturity with four stages, CSV-owned code lists/roles, and structural JSON rules.
- [x] Prepare the fresh-session implementation handoff and the automated classifier prompt with its JSON output schema.
- [x] Consolidate all 122 original entries into a single inference input CSV, without leaking the manual v2 classifications into the experiment.
- [x] Implement core handoff slice 1: upgrade the isolated package and validator to draft.2 without reclassifying entries.
- [x] Classify all 122 original entries and evaluate against the withheld draft. Preserve the sealed run in `data/taxonomy-v2/runs/2026-10-19-reasoned-evidence/`.
- [x] Resolve the evaluation's three semantic concerns in a separate integration copy (`data/taxonomy-v2/integrare/`, change log `modificari.csv`).
- [ ] Owner review of the integration queue: 66 open items (27 high priority: 26 R "description absent" + C009 `incentru`), each with a recommendation; 37 closed `tehnic`. Then accept entries one by one (122 are unaccepted). Publication gate: 149 errors on 2026-10-20.
- [x] Rewrite or close review items R001–R066 against the integration copy. Their texts describe the draft.1 manual proposal.
      Done 2026-10-20 (slice D): `integrare/reconciliere.csv`; 29 R open with current values, 37 items `tehnic`.
- [ ] Choose the ID style for proposed areas before accepting them (`tara:republica-moldova` now; existing countries use ISO codes, `tara:RO`).
      Recommendation (S001, V009, V010): `tara:MD` with `cod_iso_3166_1=MD`, like `tara:RO`. Owner decision.
- [ ] Implement an automated inference runner and no-call dry run if a later repeatable experiment needs them. This does not block the current preview.
- [x] Implement the v2 loaders, validator branch, build contract, and browser facets together. Keep the current data source as the default until cutover.
- [x] Verify the isolated preview: 40 unit tests (`scripts/test_taxonomy_v2.py`) and 63 browser checks (`scripts/check_preview.py`).
- [x] Run `scripts/test_taxonomy_v2.py` in `validate.yml`, with the CI slice. Include `site-v2/` changes in PR validation.
      Done 2026-10-20: `validate.yml` runs every `scripts/test_*.py` and the browser checks.
- [~] At the cutover, replace `site/app.js` with `site-v2/app.js`, merge `site-v2/v2.css` into `style.css`, and remove `site-v2/`.
      Prepared 2026-10-20: `scripts/cutover_v2.py --apply` does it; `--rehearse` checks it in CI.
- [~] Adapt enrichment, Sheets, Form, and CI to the accepted schema. Use separate v2 Sheet tabs during migration.
      Done 2026-10-20 for explicit v2 roots (slices A, B, E, F). Open: applying the v2 Form questions to the live Form.

The public site does not consume this package. `common.PUBLIC_ROOT` is `data/` (v1); the scripts read v2 only with `--data-dir` until `cutover_v2.py --apply`.

## Audit — 2026-10-19

- [~] `site/app.js`: a quick click on a choice just after opening a facet can close that facet again. The `toggle` event
      arrives after the re-render, so `closed` still lists the facet. `site-v2/app.js` reads the open state from the page first.
      Fixed in `site-v2/app.js`; production gets it with the cutover (`scripts/cutover_v2.py` replaces `site/app.js`).

- [x] Make Sheets validation a blocking check. `sheets-pull.yml` records both exit codes, but opens the PR even when either command fails.
      The workflow uses `GITHUB_TOKEN`; its PR does not start the normal validation workflow.
      Done 2026-10-20: the job fails after it opens the PR and sets the status `validate / sheets-pull` (slice B).
- [~] Add data-load error handling and a retry to `site/app.js`. An aborted `data.json` request leaves the results blank.
      Offer the static archives when JavaScript fails. The home page also has no main content without JavaScript.
      2026-10-20 (slice C): `site-v2/app.js` shows a message, a retry button and the archives; `site/index.html` has a `<noscript>` block.
      Production JS gets the retry with the cutover.
- [~] Repair dialog focus. Ctrl/Cmd+K can focus the background search while a dialog stays open.
      Shift+Tab from Close selects a hidden link inside the collapsed report panel; focus stays on Close.
      Changing a mobile filter rebuilds the sheet and drops focus to the body.
      `site-v2/app.js` fixes all three (v0.6.1, with browser checks); `site/app.js` keeps them until the cutover.
- [~] Separate observed dates from confirmed launch dates. `isLaunched` uses `since`, which comes from Wayback, repo creation, or TLS.
      Rename inferred badges or add a curated launch date. Do not treat the first observed trace as a confirmed launch.
      2026-10-20 (slice C): `site-v2/` says "prima urmă observată" and "apărut recent", with "nu este data lansării".
      Owner decision: a curated launch-date column. Recommendation: none until a "lansat" badge is wanted again; the observed wording is accurate.
- [x] Remove the future date from `last_activity`. A 2026 copyright footer produces `2026-12-31` during October.
      Give copyright evidence less weight than a dated content update.
      Done 2026-10-20 (slice A): a dated update wins; the copyright year is `<year>-01-01`, never after today.
- [x] Explain the status and ranking methodology. HTTP reachability does not confirm an operating service.
      A source-code link does not establish an open-source licence. The score favours age, page count, and visibility.
      Done 2026-10-20: `docs/METODOLOGIE.md` (Romanian), linked from the footer.
- [ ] Fill the 12 live entries with neither a tagline nor a description in the audit build.
      Validation passes with 28 warnings. Separate publication requirements from optional enrichment.
      Measured 2026-10-20 (12): reciclare-arad, centrul-pentru-cariere, ce-zice-legea, scoala-pentru-democratie, companii-publice-ro,
      data-expertforum, e-cutremur, observatori-votcorect, onorata-instanta, open-budget, rezultate-vot, sanatate-mintala.
      Owner: write the texts (editorial). In v2, the open high-priority R items ("descriere absentă") already block publication.
      Recommendation: make "a live entry has a tagline or a description" a publication rule of `--publication`; keep the rest as enrichment warnings.
- [x] Invalidate review labels when the input URL set or entry changes. `review.py` only detects the old format without `mentiuni_map`.
      Report label coverage: once any label exists for a slug, `reach_features` ignores its unlabelled mentions.
      Done 2026-10-20 (slice A): input hashes per answer; per-URL label join; coverage line in `review.py` and `build.py`.
- [~] Keep canonical and share metadata aligned with SPA navigation. Opening Factual directly, then closing it, leaves its canonical URL on the home view.
      Fixed in `site-v2/app.js` (slice C, with browser checks); production at the cutover.
- [ ] Clarify the primary audience and catalogue scope in the visible introduction. Review the rotating political jokes against that audience.
      Simplify the competing relevance sorts and explain the abbreviated date columns.
      2026-10-20: the date columns have tooltips in `site-v2/`. Owner decisions: the introduction text, the jokes, and the sorts
      (the owner's note under *Misc*: one "Relevanță" sort, remove "Active și relevante", add "Cele mai vechi").
- [x] Add focused regression checks for profile preservation, label invalidation, score dates, dialog focus, and failed data loads.
      Include site changes in PR validation; the current workflow filters only `data/**` and `scripts/**`.
      Done 2026-10-20: `scripts/test_enrichment.py`, `scripts/check_preview.py` (98 checks), `validate.yml` paths and jobs.

Existing items below also cover profile refresh data loss, Sheets merge conflicts, proposal intake, inactive discovery, and sitemap generation.

## Search → relevance (spec: `docs/specs/search-relevance.md`)

- [x] `scripts/search.py`: Serper + Brave, full results in `data/mentiuni.csv` (D1, D3, D4).
      First full run 2026-10-18: 3386 rows, ≈ $0.81.
- [x] Rule-based pruning with an `editor` override column (D5)
- [x] Remove `--search` / `--gdelt` from `profile.py`; drop the `gdelt` column (D1, D2)
- [~] `review.py`: label kept results; write `data/mentiuni_etichete.csv` (D6). Code and dry run
      done; not run against the API yet (next item)
- [x] `build.py`: reach features and new `reach` weights (D7)
- [~] Editor: prune `data/mentiuni.csv` (first pass 2026-10-18: Haiku + Opus set 2,194 cells; 1,149 rows still empty for the editor) before the first labelled review run (column `editor`;
      extend the rules in `search.py` from the top hosts, then `search.py --prune-only`)
- [ ] Run `review.py` against the API (needs `ANTHROPIC_API_KEY`; the key in
      `~/devbox/ePtm/puzzes/.env` is empty). Then check `build.py` output: until labels exist,
      `reach.indep` is the kept-host count and the score is provisional
- [x] `README.md` line 54 still lists `profile.py --search --gdelt --opr` (flags removed)
- [x] `declic`: `url` de-clic.ro is offline; the search finds the live site at declic.ro. Editor
      decides whether to change the url. The `url` is now declic.ro
- [x] `profile.py --force` replaces the whole profile row and drops `mentions`, `search_social`
      and `opr`. Run `search.py --prune-only` after it, or make `profile.py` keep these columns
      Done 2026-10-20: `common.merge_profile` keeps the columns of other stages (slice A).
- [ ] Name-collision noise (`465`, `the-sponge`, `declic`, author names such as "Gabriel Popa"):
      check what the labels fix; if too much remains, add per-entry `search_exclude` terms
- [ ] UI: show the reach features (independent mentions, news, latest mention) on the entry card
- [ ] Run Open PageRank (`--opr`, needs `OPR_API_KEY`, free signup)

## Google Sheets sync (brief: `docs/briefs/sheets-sync.md`)

- [x] `scripts/sheets.py`: `diff`, `pull`, `push [--since REF] [--force]` (D1–D4). Tested on two
      temporary tabs of the real spreadsheet; see `docs/ACTIVITY.md`.
- [x] Workflows `sheets-pull.yml` and `sheets-push.yml`, shared `concurrency` group (D5–D7).
      Not run on GitHub yet: the brief forbids triggering workflows.
- [x] README: section "Editing in Google Sheets" describes how it works now.
- [ ] Owner: turn on Settings → Actions → General → "Allow GitHub Actions to create and approve
      pull requests"; check the secret `GOOGLE_SA_KEY` and the variable `SHEET_ID`; then run
      `sheets-pull` by hand once.
- [ ] Owner decides on the real tab `proiecte`: it differs from the CSV in one cell
      (`demoanaf` / `descriere`: the Sheet lacks "Proiect independent." and the line breaks; checked
      2026-10-18). Keep it: `sheets.py pull`, review, commit. Drop it: `sheets.py push --force`.
      The first `push` to the real tabs is not done yet.
- [x] Trim the trailing space in `orgs.csv`, `descriere_scurta` of `code4ro` and `techsoup`. `pull`
      strips it (D2), so the next pull otherwise rewrites the file.
- [x] `pull` copies the Sheet over the CSVs with no base. A CSV edit on `main` that `sheets-push` has
      not written yet shows as a revert in the next pull request. Option: a 3-way merge with the last
      synced commit (needs a marker: a git tag or a cell in the Sheet).
      Done 2026-10-20: the Sheet's `_sync` tab names the last pushed commit; `pull` merges three ways and stops on a conflict (exit 3).
- [x] `push --since REF` stops with "row 1 differs" when the columns changed between REF and now.
      Run `push --force` once after a column change (README says so). Option: detect this case.
      Done 2026-10-20: `push` reads by column name and clears stale columns; `--force` is no longer needed after a column change.
- [x] GitHub keeps one pending run per concurrency group. If `sheets-push` runs are superseded, the
      next run's `before` is not the state the Sheet was synced from, and the check can give a false
      exit 3. Recovery: run `sheets-push` by hand with `since` or `force`.
      Done 2026-10-20: `sheets-push` uses the `_sync` marker, not `before`.
- [ ] The Sheet has a third tab, `propuneri` (Form responses). `sheets.py` ignores it. The
      "Propune un proiect" form is not wired to the pipeline.
- [x] `CLAUDE.md`: add `sheets.py` to *Commands*, the pipeline sketch and the *Deployment* section.

## Proposal Form (brief: `docs/briefs/form-generator.md`)

- [x] `scripts/form.py`: plans the 13 questions from `data/taxonomy.json`; default mode prints them and
      reads the Form; `--apply` replaces all items in one `forms.batchUpdate` (D1–D3). Tested read only
      on 2026-10-18; the owner ran `--apply` the same day.
- [x] Owner: read the dry run (`uv run scripts/form.py`), then run `--apply` once.
- [ ] After `--apply`: check row 1 of the tab `propuneri`. Before it, it holds `Timestamp` and
      `Untitled Question` (the Form's one default question). The deleted question may leave its column;
      delete that column by hand (0 responses).
- [ ] Importer for `propuneri`: map the answers to a `proiecte.csv` / `orgs.csv` row with `ANSWER_KEYS`
      in `form.py` (needs a `slug`; the editor accepts each row by hand, as for `review.py`).
- [x] Order the Form questions like the `proiecte` columns, so one paste moves a `propuneri` row to
      the tab `proiecte`: Ce propui? (`fel`), Nume, Pe scurt, Descriere, Adresa (URL), Alte linkuri,
      Domeniu, Tip, Acoperire, Oraș, Autor. Today "Adresa (URL)" comes before "Pe scurt". The first
      row pasted by hand (`registrul-firmelor`, 2026-10-18) has `descriere_scurta` and `descriere`
      swapped; it is not known whether the swap came from the Form or from the paste.
      Done for v2 2026-10-20: `form.py --data-dir` plans the questions in `intrari.csv` column order. The live v1 Form is unchanged.
- [ ] The Form's first question ("Ce propui?") offers only Proiect, Resursă and Organizație. It does not
      offer `articol`, `ghid`, `campanie` or `cercetare`. Decide whether to add them (`FEL_CHOICES` in
      `form.py`, then `form.py --apply`) or to let the editor set `fel` when copying a row.
- [x] Authors that look like a slug but have no row in `orgs.csv`: `gabriel-popa` (3 entries) and `gov2`
      (3 entries; the entry `gov2` is no longer in the Sheet). Add the rows to `orgs.csv`, or write the
      names in full. `validate.py` warns about each. The names are now written in full (Gabriel Popa, GOV2).
- [ ] Filter by `fel` in the "Resurse & liste" tab (article, guide, campaign, research). The label shows on
      each entry, but there is no facet yet.
- [ ] Owner: set `email` in `data/site.json`, or the report-a-problem panel has no e-mail option. Check that
      the Sheet's sharing lets the people you want edit it (or only comment); the panel links to its row.
- [ ] `sitemap.xml` and `robots.txt`, written by `build.py`, so that search engines find the
      `/<kind>/<slug>/` pages and the three archives. The home page lists the entries only through JavaScript
      (the footer links the archives).
- [ ] `site/404.html` for a removed slug: send `/<kind>/<old-slug>/` to `/?p=<old-slug>` or to the
      home page. Today a removed entry returns the GitHub Pages 404.
- [ ] The og images are WebP. Check a link preview on the networks that matter (Facebook, LinkedIn,
      Telegram, WhatsApp) once the pages are live.
- [x] `docs/DATA-SCHEMA.md` can drift from `scripts/common.py`. Add a check to `validate.py` (or CI) that
      every column in `PROIECTE_COLS`, `ORGS_COLS`, `PROFIL_COLS`, `MENTIUNI_COLS` and `ETICHETE_COLS` appears
      in that file.
      Done 2026-10-20: `scripts/test_docs.py` (also the v2 headers), run by `validate.yml`.
- [ ] The longest help text (Domeniu, 11 hints) has 772 characters. If the Forms API or the layout
      rejects it, set `HINT_MAX` in `form.py` to 0 to drop the hints from the help text.

## Link icons and GitHub stats (brief: `docs/briefs/link-icons-github-stats.md`)

- [x] Drawer: a link to a network shows its logo (inline SVG, Simple Icons, `currentColor`) with
      `aria-label` and `title` (D1, D2)
- [x] `profile.py` stores the favicon of each non-network link host in `site/img/linkicon/`; `build.py`
      adds `icon` to the link (D3). 12 hosts, 0 failed.
- [x] `profile.py`: the entry icon prefers a candidate of 64 px or more; header logo images are
      candidates (D4)
- [x] GitHub stats in `profile.py --extra` (6 new `profil.csv` columns) and the "Cod" row in the
      drawer (D5, D6). 19 repos.
- [ ] A logo that is an SVG is skipped: Pillow cannot decode it (factual.ro has an SVG logo and a
      32 px favicon). Option: rasterise it with Playwright in the browser pass.
- [x] `profile.py --only` / `--force` drops `cert_first` while crt.sh answers 502 (2026-10-18:
      factual, code4ro; restored later with `--extra --only`). `extras_one` keeps an old value only
      when the profile row survives.
      Done 2026-10-20: the merge keeps `cert_first` when the new fetch has none.
- [ ] `profile.py --extra` runs a GitHub search for every live entry without a repo, on every run
      (about 75 requests, about 3 minutes at the 30 per minute limit). Store the miss to skip it.
- [ ] A link host whose favicon fails is fetched again on every run (no stored miss). Today: 0 failures.
- [ ] Orphans: 23 files in `site/img/icon/` and 12 rows in `profil.csv` have no entry in the CSVs
      (deleted entries, e.g. `rescue-4x4`). Nothing shows them.
- [x] `CLAUDE.md` pipeline sketch names `site/img/{og,icon}/`; add `linkicon`.

## Site (from README *Backlog*)

- [ ] "Vezi și proiectele inactive (N)" link: at the end of each domain section (sort "Pe domenii"),
      or at the end of the list (other sorts). It opens a list of only `arhivat` / `offline` entries
      of that section or tab, for all three tabs (proiecte, resurse & liste, organizații). Today the
      only way in is the "Ascunde proiecte inactive" toggle (`ina=1`), which mixes them into the list.
      Open question: does the inactive-only list replace `ina=1`, or does it get its own URL value
      (e.g. `ina=doar`)?
- [x] Keyboard navigation: `j`/`k` or `←`/`→` step through results (and the open entry),
      `o` opens the entry's own site; key hints in the footer
- [x] Mark fresh projects: `nou` tag when `since` is under 183 days, plus a "Doar proiecte noi"
      toggle (`nou=1`)
- [x] Sort by age: "Cele mai noi" (`o=nou`), by `since`; entries without a date go last
- [x] Update logo: `site/img/logo.png` from `docs/reference/logo/civtech-ro-favicon-2.png`,
      resized to 180 px (apple-touch-icon size)
- [x] GitHub link (icon) in the header instead of "Despre", and in the footer
- [x] Self-host the fonts: `site/fonts/` (latin + latin-ext woff2, 150 KB). The site now loads
      no third-party resource.
- [x] Logo at 40/44 px (no `scale()`); title text with a tricolour sweep and seven swap effects
- [x] "Pe domenii" sorts each group by last sign of life (last update, or launch date if later)
- [x] "Lansat recent" tag (under 60 days), separate from "nou" (60–183 days)
- [x] Sort "Active și relevante" (`o=top`): `score × (0.5 + 0.5·e^(−days/365)) + 8` for a recent launch
- [ ] Move the "Active și relevante" formula into `build.py` once the reach labels exist, if it
      stays; tune the half-life and the bump on real use
- [-] "Remove catalog column": no such column in `proiecte.csv` or the UI. Owner dropped it
      on 2026-10-18.
- [ ] Bookmarks in the browser, with CSV export (site-only; README marks it "later")
- [ ] Wait for search → relevance: static page per project, more than one domain per
      entry, "Altele" domain, methodology text. Each one changes `build.py` or the score.

- [x] Show `arhivat` when the profiler says `offline` and the last Wayback capture is over a year old
      (`build.py` `status_of`). 7 entries switched on 2026-10-18.

- [ ] Profiler: a connection timeout gives `blocat` → "Neconfirmat", which the main list shows.
      Two such entries were dead (parlament-transparent, piata-de-spaga; set `stare=offline` by hand
      2026-10-18). Retry from a second network, or count repeated timeouts as `offline`.
- [~] CI: actions target Node.js 20 (deprecated); bump `actions/checkout` and the Pages actions.
      `validate.yml` uses checkout v7, setup-python v7, upload-artifact v7, setup-uv v10 (latest majors on 2026-10-19; not yet run on GitHub).
      `pages.yml` and the Sheets workflows still use v4/v5: bump them after the first green `validate.yml` run.

## Editorial checks

- [ ] Check doubtful GitHub matches (`rescue-4x4` is deleted): `harta-banilor-publici` → `initiativaromania/HBP-Android`,
      `harta-tv-locale` → `geospatialorg/geospatialorg.github.io`
- [ ] Decide `stare=arhivat` for sites up with no edit in 3+ years: monitor-social,
      calitate-aer-radauti, data-expertforum, onorata-instanta. (pmb-plus and median-research-centre are
      deleted; parlament-transparent has `stare=offline`.)

## Verified limits

- [-] Read `sicap.ai` automatically. All four requests of the documentation pass (2026-10-24, 100 ms apart: the page, `llms.txt`, `/metodologie/`, `/despre/`) answered HTTP 429. Lot E did not request the host again (the batch rule). The name servers are Vercel's, as for `harta-firmelor.ro`. Use a copy that the owner saves, or list the host in `colectare-interzisa.csv`.
      Still valid on 2026-10-27: the owner listed `sicap.ai` (it covers `api.sicap.ai`), and no script requests it. The alternatives, with 0 requests to the host: the OpenAPI contract that the owner saved from `https://api.sicap.ai/v1/openapi` (`--import-saved`, read as `openapi-yaml`),
      and the public repository `ciocan/SICAP.ai` read at a recorded commit (README, architecture notes and the TypeScript types of its Elasticsearch documents). The MCP connector (`sicap.ai/api/mcp`) needs a Google account and is not used. The API needs a key (`bearerAuth`): do not request one.
- [-] Read `www.openbudget.ro`. Four requests (2026-10-24), one direct request and one browser render (2026-10-27) ended in a read timeout (25 s in the browser). DNS resolves; no HTTP answer came, so there is no refusal. Do not retry before the owner says the site is up.
- [-] Read the cases of `portaljustmodern.ro` (Magistrum). The pages are a shell; the data are in a Supabase REST backend that needs the application key, which the page script holds. Do not request a key and do not guess protected endpoints (brief of lot E). The two browser renders made only configuration requests.
- [-] Read the repository that `monitorsafe.ro/llms.txt` links (`Andreim14/companii-stat`). The GitHub API answered 404 (2026-10-27). The repository `cosettechichirau/companiipublice` is not linked from the page of `companii-publice-ro`, and the brief's „probably” is not evidence: it was not requested.
- [-] Guess the address of the data files of `igov` from the report name. `/guvernanta.json` returned an HTML page; the files are under `/reports/` and the page code names them (`const DATA_URL = 'guvernanta.json'`, relative to `/reports/guvernanta.html`). Read the page code first (3 requests lost).
- [-] Read the Google Drive folder and the bit.ly link of `dupa-cutremur` for the kml, csv and geojson sets. A Drive folder cannot be listed without the API (as for `data-expertforum`), and the short link leads to the same folder. The five GeoJSON files that the live map loads were read instead (2026-10-27).
- [-] Read `seats-index.json` of `sondajeromania.ro` with the plain JSON reader. Its keys are poll identifiers (institute and date), 21 members, so the reader would make field names from values (measured 2026-10-27). Not admitted as a source. Superseded on 2026-10-27: the corrected reader (keyed collections) reads it as one field, `${*}`, and the owner admitted it as a source (see "Inventory batch D").
- [-] Render `politicieni-corupti.ro` to find its data requests. Measured 2026-10-27 with one navigation of `/lista`: no data request (the data is in the page bundle), and the record keeps 20,000 characters of text that list persons. The data is read from the repository named in its JSON-LD.
- [-] Read `banipartide.ro`, `data.expertforum.ro` and `expertforum.ro` automatically, with a plain request or with a headless browser. All three answer HTTP 403 to automated requests (2026-10-24 and 2026-10-26; four pages of each of the first two,
      the home pages again, and two pages of the third). A browser would work around the refusal, as for `harta-firmelor.ro`. Use pages that the owner saves, or list the hosts in `colectare-interzisa.csv`.
- [-] Read the data of `romaniainteractiva.ro/locale/` and `/harta-notelor/` with a range request. Each page is over 2,000,000 bytes, and a range read of 600,000 bytes stops at the last complete line, before the data script Superseded 2026-11-23: the owner allowed a size exception per source (`max_octeti`); batch I2 reads both pages whole.
      (measured 2026-10-26: 12,844 and 32,622 characters). The two renders in the browser made no data request: the data is inside the page.
- [-] Collect `harta-firmelor.ro` automatically (the site, `/date`, the eight CSV files, `api.harta-firmelor.ro`). Every automated request gets HTTP 429 from a Vercel Security Checkpoint (2026-10-24 and 2026-10-25),
      and its `llms.txt` says that automated mass extraction is not allowed (the terms of use and `robots.txt` protect the database). Do not pass the checkpoint with a headless browser.
      Use a copy that the owner saves from their browser (`--import-saved`), or the official API with a key that the project issues on request.
- [-] Stop a redirect to a listed host with a Playwright route handler alone. A route handler sees the first request of a navigation, not the redirect hop of a request that it let through
      (measured 2026-10-26 with Chromium against a loopback server: the server received the request for the listed name). The browser passes therefore also start Chromium with
      `--host-resolver-rules` (`common.browser_args()`), which makes a listed host unresolvable inside the browser. A browser behind a proxy would ignore that rule; the scripts start it without a proxy.
- [-] Read the script files of `demoanaf.ro/api-docs` for response fields. `ApiDocsPage-*.js` holds the same endpoint list as the page plus translation keys and no schema;
      `/en/api-docs` repeats the page. Measured 2026-10-25 with 3 requests; nothing to gain from more.
- [-] GDELT news counts. GDELT answered "please limit requests" at 12 s spacing, and the
      queries that passed returned 0, also for factual.ro. Dropped (spec D2).
- [-] ROTLD WHOIS for domain age. Their terms forbid automated queries.
- [-] Quoted phrases on Serper's free tier: the API rejects them with HTTP 400. Use Brave for
      phrase queries.
- [-] SerpApi as a provider: ~$25 per 1k queries, 25× Serper.
- [-] Format the cells as text before writing the values. A `values.update` with `RAW` resets the
      number format of the cells it writes (measured 2026-10-18). `sheets.py` writes first and
      formats after.
- [-] A scratch spreadsheet for tests. The service account gets 403 on `spreadsheets.create`. Tests
      used two temporary tabs (`zz-test-*`) of the real spreadsheet, deleted after each run.
- [-] URL validation on "Adresa (URL)" in the Form. The Forms REST API (v1 discovery document,
      checked 2026-10-18) has no text validation: `TextQuestion` has only `paragraph`. `validate.py`
      checks the URL when a person copies an answer to a CSV.
- [-] A dry run of `forms.batchUpdate`. The API has none. The body was checked offline against
      the discovery schema (a scratch check, not in the repo); the first real test is `--apply`
      (all or nothing, guarded by the revision ID).
- [-] Host rules alone against name collisions. Measured 2026-10-18: after all rules, generic
      news sites (digi24.ro, hotnews.ro, adevarul.ro) stay in 21–24 entries each, because the
      name or author query matches common words. Only the page text can decide; that is the LLM
      step.

---
- [-] Read `cat-costa-un-vot` (1vot.ro). The data is the script constant `E` (candidates with name, party, declared spending and valid votes). A source with records about named persons must carry the persons mark, and a marked source is read only as `csv`, `json`, `json-esantion` or `rsc-json`. No reader of script literals has a persons mode, so no source was added (2026-11-23). No other file or API exists on the page. Superseded 2026-11-23: `js-literale` has a persons mode, and batch I2 added the source (48 field records).
- [-] Read `cate-voturi-aduce-un-primar`. The page is 2,163,390 bytes, over the 2,000,000-byte limit, and its data island (`date-uat`) holds the names of the mayors of 3,186 localities. Same persons rule as above: no reader, no source (2026-11-23). The page declares its providers (AEP for 2016-2025, the Code for Romania archive for 1996-2012).

## Misc / unfilled
- [ ] add Hack4Facts tag/flag/filter
- assign a resource to more than one domain (and more keywords per resource; the Tip filter is already multi-select)
- maybe an "Altele" domain for things that fit nowhere
- [x] ranking by popularity / relevance — `score` in `build.py`, "Relevanță" sort; reach signals being reworked (`docs/specs/search-relevance.md`)
- [x] sort by age — "Cele mai noi" sort, by `since`
- [x] RSS feed — `site/feed.xml` from `build.py`: 40 newest live projects by the date each entry became public (git history of the catalogue CSVs; `since` without it), with subjects and topics as categories, the description and the original URL (2026-11-18)
- [x] `site/llms.txt` from `build.py` (llmstxt.org): summary, data links, every entry linked to its page
- [x] update logo — `site/img/logo.png` from `civtech-ro-favicon-2.png` (180 px)
- [x] og image / description — `site/img/share.png` (1200×630), og/twitter tags in `index.html`
- [ ] initial ranking: by domain, then by relevance x last updated x age x novelty – we cam call this "relevanță". Remove active și relevante. Add "cele mai vechi"
- add manual ranking - recomandarea redacției?
- [x] mark fresh projects — `nou` tag (under 6 months) and "Doar proiecte noi" filter
- [x] navigate projects with keyboard, left/right, j/k, open original (`o`)
- [x] more links per resource, plus stats: social media, GitHub, search-engine result counts
- international mirror (projects, orgs, tools — seed: `data/international.csv`), shown contextually next to related Romanian resources
- "Propune un proiect", two ways in: a PR on GitHub, or a Google Form feeding a Google Sheet. Two-way sync via a GitHub workflow: (built 2026-10-18: see *Google Sheets sync*; the Form is not wired yet)
  - auth: Google service account, key stored as a GitHub Actions secret (or keyless via Workload Identity Federation); share only this one Sheet with the service account
  - Sheet → repo: new/changed rows become a PR, checked by `scripts/validate.py`; never commit straight to main
  - repo → Sheet: after merge, rewrite the mirror tabs from `proiecte.csv` / `orgs.csv` and mark proposals as accepted/rejected
  - runs on schedule / push to main only (secrets aren't available to PRs from forks)
- [x] hosting: GitHub Pages mirror, or host there with its own domain
- static HTML page per project at build time (own share preview, indexable)
- profiler: detect donation, terms, about/contact and data-access (download / API / MCP) pages from homepage links, feeding the same `links` roles
- write methodology? In Romanian. 
- later: allow bookmarks. saved in browser, but allow csv export.
