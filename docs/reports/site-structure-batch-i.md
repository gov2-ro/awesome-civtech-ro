# Per-locality routes of Civia, orase-digitale and romaniainteractiva.ro — 2026-11-29

This batch looks for URL templates that open one page for one UAT, locality or county.
It records each key, its SIRUTA mapping (only when the site shows one) and the coverage.
The `ciulei` session consumes the table below. `ciulei` makes the crosswalks.

[Review packet](site-structure-batch-i/review.json) · [Request journal](site-structure-batch-i/requests.jsonl) · [Brief](briefs/site-structure-batch-i.md)

## Coverage

| Project | Collections | URL patterns | Record references | Source of the records |
| --- | ---: | ---: | ---: | --- |
| Civia | 4 | 4 | 6 | sitemap slugs, `primarii.csv` |
| orase-digitale | 1 | 3 | 3 | script array `dataScript` |
| Orașe vii | 1 | 2 | 3 | script array `R` |
| Speranța de viață pe județe | 1 | 2 | 3 | script object `P.shapes` |
| Comasarea comunelor | 1 | 1 | 3 | script object `D.U` |

The batch adds five recipes, eight collections and twelve patterns. It adds 18 record references.
The 25-recipe set has 82 records and 89 proposed pairs; it has no conflict and no sample gap.
The new records add three proposed pairs, all on SIRUTA (1017, 1213, 54975).
No owner decision changed. No recipe has an API operation.

## Civia terms gate

The engine read `/robots.txt` first. It then read `/ai.txt` and `/legal/termeni`. All three came before any other civia request in the journal.
No rule forbids reading a few public pages. The batch continued with at most 13 civia requests.

- `robots.txt`, group `User-agent: *`: `Allow: /` and `Disallow: /api/`. The same group has `Content-Signal: search=yes,ai-train=no,use=reference`.
  The engine agent (`CivTech-Structure`) matches this group only.
- `ai.txt`: "Training: disallow", "Inference: allow", "Citation-Required: yes".
  Its comment says: "They may be read to answer a question and cited, not collected to train models."
  The file also has `User-Agent: *` and `Disallow: /`, placed under the comment "Training: not allowed". The comment says that this line is the training rule. The assumption below rests on that reading.
- `/legal/termeni`, clause 3: "nu accesezi sistemul în mod neautorizat, nu rulezi scraping masiv, nu efectuezi atacuri DoS și nu ocolești limitele de utilizare".
- `/legal/termeni`, clause 10: "Datele agregate publice (sesizări publice marcate ca atare, statistici) sunt licențiate CC BY 4.0, deci le poți reutiliza cu atribuire."

Assumed (no owner answer): reading 13 pages for route structure is not "scraping masiv" and is not training.
The report keeps only slugs, counts and territory labels. It keeps no report text, photo or address.
The owner can still decide to list `civia.ro` in `colectare-interzisa.csv`; no script did it.

Because `robots.txt` has `Disallow: /api/`, the engine does not call `/api/public/sesizari`, `/api/v2/open311/requests.json` or `/api/v1/stats`.
Those three stay declared only (evidence `civia-llms-declaration`). The engine did not call `/api/mcp`.

## romaniainteractiva.ro triage

The catalogue holds 16 sub-site rows, not 17 as the brief says (`intrari.csv`, `url` below the root).
The engine read each main page once (HTTP 200). Each page holds its script inline; the only external script is `ri-stats.js`, a visit counter.
Two pages exceeded the 2 MiB body cap and stayed partial reads.

| Slug | Grain | Reason |
| --- | --- | --- |
| `orase-vii` | uat | Array `R` has SIRUTA, name and county for 319 cities. The page writes `#<slug>` with `history.replaceState` and reads it with `location.hash`. Recipe written. |
| `speranta-viata-judete` | county | The script writes and reads `#<county name>`. 42 county keys. Recipe written. |
| `comasarea-comunelor` | uat | Array `D.U` has 3,180 UAT rows with SIRUTA. The retained HTML has no `location`, `hash` or `history` call, so no route for one UAT. Recipe records the SIRUTA rows and the page only. |
| `romania-in-puncte` | locality | The page says 13,447 localities and has a search box `q`. The body stopped at 2 MiB inside the data block, so the router code is unread. No route known. No recipe. |
| `harta-notelor` | locality | Rows have name, county and coordinates, and the page names localities, counties and schools. The body stopped at 2 MiB; the router code is unread. No SIRUTA field in the first rows. No recipe. |
| `distanta-spital` | locality | Search box `q` ("Caută localitatea ta"). No URL state call. No route. |
| `harta-vaccinarii` | county | County selector `sel` (42 units). No URL state call. |
| `judetul-tau-in-8-recensaminte` | county | Selector `sel`. No URL state call. |
| `parc-auto-judete` | county | Picker `pick`. No URL state call. |
| `pacienti-medic` | county | Selector `county`. No URL state call. |
| `universitatile-romaniei` | locality | Selector `centreSel` for university cities. No URL state call. |
| `guverne-dupa-1989` | national | One list of governments; only a sort control. |
| `calendar-strategic` | national | One list of strategies; search and sort only. |
| `generatiile-romaniei` | national | Selector by birth year; no territory. |
| `mortalitate-evitabila` | national | EU country comparison; no inputs. |
| `uniranking-ro` | national | Tabs `#now`, `#evo`, `#rk`; the grain is the university. |

Only two sub-sites have a per-entity address. Seven more have a `uat`, `county` or `locality` grain and no address (`comasarea-comunelor`, `distanta-spital`, `harta-vaccinarii`, `judetul-tau-in-8-recensaminte`, `parc-auto-judete`, `pacienti-medic`, `universitatile-romaniei`). They have no template to record. Two are unread (`romania-in-puncte`, `harta-notelor`).
The root page `romania-interactiva` has only page fragments (`#instrumente`, `#proiect`, `#despre`, `#contact`).

## Table for `ciulei`

Counts are rows, rows with SIRUTA, rows with county, slugs in more than one county.
"Observed" means the template or the list was read in a live response of this batch.
"Declared" means the template comes from site code that the engine did not run, or from a retained documentation line. No browser ran.

| Template | Key | SIRUTA in the slug list | Coverage counts | Observed or declared | Parameters | Note |
| --- | --- | --- | --- | --- | --- | --- |
| `https://civia.ro/sesizare/{territory_slug}` | `civia:territory-slug` | no | 122 city slugs + 6 sector slugs in the sitemap; SIRUTA 0; county 0 in the list (the page shows text "Județul Cluj"); more than one county: not measurable from the list | observed: three pages (HTTP 200) and the sitemap | slug: lowercase ASCII with hyphens; seven homonyms carry a two-letter county suffix (`floresti-cj`); sectors are `sector-1` to `sector-6` | The llms.txt says 342 cities; the sitemap lists 122. The gap of 220 is open. The same path holds category slugs. |
| `https://civia.ro/sesizare/{category_slug}` | `civia:category-slug` | no | 23 category slugs + 2 authority slugs (`garda-de-mediu`, `politia-locala`) in the sitemap | observed: one page and the sitemap | slug: lowercase ASCII with hyphens | Not a territory. Do not link it to a UAT. `politia-locala` also appears as the first segment under `/sesizare/`. |
| `https://civia.ro/sesizare/{category_slug}/{territory_slug}` | both slug namespaces | no | 191 pairs in the sitemap; 24 first segments, 48 second segments | observed: one page (`groapa-in-asfalt/cluj-napoca`) and the sitemap | two slugs | The page labels the territory "Cluj-Napoca · județul Cluj". |
| `https://civia.ro/date-deschise/primarii.csv` | `ro:siruta` | yes (field `siruta`) | 3,187 rows; 3,187 with SIRUTA; 3,187 with county; 257 of 2,802 UAT names occur in more than one county | observed: HTTP 200 | none | Not a route. It lists all 3,187 UAT with SIRUTA, but it has no Civia slug column. The site does not join the file to the route slugs. Licence CC BY 4.0 (site page). |
| `https://orase-digitale.ro/#oras/{city_slug}` | `orase-digitale:city-slug` | no | 325 rows; SIRUTA 0; county 0; 325 distinct slugs; 0 collisions | declared: script code (`routeHref`, `gaSlug`) and the city array, both read in the live page; the route did not run | fragment: slug from the name (`gaSlug`: lowercase, no diacritics, hyphens); the page also accepts the plain name | `?lang=en#city/{city_slug}` is the English form. `#city/{city_slug}` is a declared alias (nicolaeurs.ro llms.txt, retained 2026-11-06) and the script accepts it. Bucharest and six sectors (`sector-1` to `sector-6`) are in the array. The slug depends on the name only. |
| `https://romaniainteractiva.ro/orasevii/#{city_slug}` | `orase-vii:city-slug` | yes (array position 0, the page comment names it `siruta`) | 319 rows; 319 with SIRUTA; 319 with county; 1 slug (`stefanesti`) in more than one county | declared: script code read in the live page; the route did not run | fragment: slug from the name (lowercase, no diacritics, hyphens); county is a column, not a parameter | The page opens the first match for a colliding slug. The data holds 216 towns (`O`) and 103 municipalities (`M`). |
| `https://romaniainteractiva.ro/speranta-viata/#{county_name}` | `speranta-viata:county-name` | no | 42 keys; SIRUTA 0; county code 0; 22 keys with diacritics | declared: script code read in the live page; the route did not run | fragment: county name, percent-encoded UTF-8 (`#Maramure%C8%99`) | 41 counties and București; the key `România` is national. |
| `https://romaniainteractiva.ro/comasare/` (no per-UAT route) | `ro:siruta` | yes (array position 0, the page comment names it `siruta`) | 3,180 rows; 3,180 with SIRUTA; 3,180 with county (index into `D.J`); 257 UAT names in more than one county | observed: HTTP 200, array in the page | none | No address for one UAT. Use as a SIRUTA source only. |

No template carries a year, a county code or a language parameter, except the `lang=en` query of orase-digitale.

## Proposed identity pairs

The three new proposals join SIRUTA 1017 (Alba Iulia), 1213 (Aiud) and 54975 (Cluj-Napoca).
Two pairs are between `civia` (`primarii.csv`) and `comasarea-comunelor`; one is between `orase-vii` and `comasarea-comunelor`.
All three stay proposed. They are territory-to-territory pairs on one SIRUTA value read from the site fields.
No pair comes from a name. The orase-vii sample records Cluj-Napoca (54975) and București (179132) with their slugs and SIRUTA.

## Measurement and checks

The offline pass covered 19 slugs and made no request (`profile_structure.py --offline`, 19 projects, 21 evidence records).
The live work sent 34 GET requests. All returned HTTP 200. No request was skipped.

| Host | Requests | Status |
| --- | ---: | --- |
| `civia.ro` | 13 (3 robots, `ai.txt`, terms, 3 territory pages, 1 category page, 1 category-in-city page, `sitemap.xml`, `date-deschise`, `primarii.csv`) | 200 |
| `orase-digitale.ro` | 2 (robots, main page) | 200 |
| `romaniainteractiva.ro` | 19 (2 robots, root, 16 sub-site pages) | 200 |

The budgets hold: 13 of 20, 2 of 15, 19 of 60, 34 of 100. The journal has no request to a forbidden host.
Two civia robots requests and one romaniainteractiva.ro robots request were redundant; the helper fetched the file once by hand and once in its own check.
Two pages (`locale`, `harta-notelor`) stopped at the 2 MiB cap and stayed partial reads (`truncated: true`).
The Python 3.12 test results and the build results are in the activity entry of 2026-11-29.

## Gaps and open questions

- `romania-in-puncte` and `harta-notelor`: the router code lies beyond the 2 MiB cap. A larger cap needs an owner decision. A SIRUTA field is not confirmed for either.
- Civia: the llms.txt declares 342 cities; the sitemap lists 122. The page list that holds the other 220 is unknown.
- Civia: the three APIs stay untested because `robots.txt` disallows `/api/`. The owner can ask Civia for permission.
- Civia: a county is only text on the page. A county for each slug needs one request per page (not done: bulk crawl is out of scope).
- Routes read in script code did not run. Their addresses are `declared`. A browser check stays unchecked.
- `orase-digitale` and `orase-vii` slugs depend on names. `ciulei` must not treat them as SIRUTA keys.

## Batch I2

[Brief](briefs/site-structure-batch-i2.md) · requests 35 to 37 of the [journal](site-structure-batch-i/requests.jsonl)

The owner raised the body cap for one exact URL (spec section 8). The engine now takes `--max-body URL BYTES`.
The batch read the two pages that batch I cut at 2 MiB, once each. Neither page was truncated.

| Request | Status | Bytes | `max_bytes` | Truncated |
| --- | ---: | ---: | ---: | --- |
| `https://romaniainteractiva.ro/robots.txt` | 200 | 124 | none | no |
| `https://romaniainteractiva.ro/locale/` (`romania-in-puncte`) | 200 | 2,115,832 | 2,500,000 | no |
| `https://romaniainteractiva.ro/harta-notelor/` (`harta-notelor`) | 200 | 8,151,144 | 9,000,000 | no |

Three requests in total, one of them the robots file. Only the two page rows carry `max_bytes`.

### Triage

| Slug | Grain | Route | SIRUTA | Recipe |
| --- | --- | --- | --- | --- |
| `harta-notelor` | locality | yes (declared from script code): `#{locality_slug}`, `#jud-{county_slug}`; the page also has `#reg-{region}`, `#sc-{school_code}` and compare `#a~b` | no | `harta-notelor.json` |
| `romania-in-puncte` | locality | no. The only fragment is the map mode (`#primar`, `#cl`, `#cj`, `#difcl`, `#difcj`, `#pcj`). A locality opens by search or click without a URL change. | no | none |

### Table for `ciulei`

| Template | Key | SIRUTA in the slug list | Coverage counts (rows, with SIRUTA, with county, slugs in more than one county) | Observed or declared | Parameters | Note |
| --- | --- | --- | --- | --- | --- | --- |
| `https://romaniainteractiva.ro/harta-notelor/#{locality_slug}` | `harta-notelor:locality-slug` | no | 3,130; 0; 3,130; 0 | declared: script code (`slug`, `fromSlug`, `norm`) and the array `D.U`, read in the live page; the route did not run | fragment: `norm(name + " " + county)` with hyphens, for example `abrud-alba` | The slug holds the county, so it is unique. 255 locality names occur in more than one county. `D.U` has 3,130 rows: name, county, lat, lng, flag. |
| `https://romaniainteractiva.ro/harta-notelor/#jud-{county_slug}` | `harta-notelor:county-slug` | no | 42 keys; 0; 42; 0 | declared: same code | fragment: `jud-` and the county name, normalised | No county code. |
| `https://romaniainteractiva.ro/locale/` (no per-locality route) | none | no | 13,447 localities (V), 3,181 units (U), 3,187 election units (N); 0; 3,181 units with county; 267 unit names in more than one county | observed: data block read in full | `#{mode}` is the map mode, not a locality | Use as a name list only. Never derive SIRUTA from it. |

The page `harta-notelor` also has a school route (`#sc-{school_code}`). The recipe does not declare it, and no school value is kept.
The data fields at positions 4 and 5 of a `romania-in-puncte` row are numbers (1 to 374,737 and -1 to 385,439) that the page code does not read. They are not SIRUTA (assumed from the range and from the code).
The page `romania-in-puncte` shows names of mayors and candidates. The evidence keeps none of them: it keeps counts, field types, the mode ids and router code.

### Checks

- The 26-recipe set replays to 26 projects, 86 records (82 before) and 89 proposed pairs (as before); 0 conflicts, 0 sample gaps. `profile_structure.py --check` passes.
- The new recipe alone replays to 1 project, 4 records, 0 proposals.
- The engine tests: 64 in `test_profile_structure.py` (8 new).

