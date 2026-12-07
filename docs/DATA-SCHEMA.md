# Data schema

This file explains every column of every data file, and the rules that check them.
[ARCHITECTURE.md](ARCHITECTURE.md) shows how the files connect.
[CONTRIBUTING.md](../CONTRIBUTING.md) tells a contributor (in Romanian) how to fill in a row.

The file documents two generations:

- **Frozen taxonomy v1 files.** The first table and sections up to [data.json](#datajson) describe the rollback model.
- **Public taxonomy v2 files.** Since 2026-10-22, scripts default to `data/taxonomy-v2/integrare/` and its vocabulary.
  These sections start at [Taxonomy v2 package](#taxonomy-v2-package).
  The accepted classifications, observations, inventories and structure projections supply the public site.

The v1 column lists are in `scripts/common.py` (`PROIECTE_COLS`, `ORGS_COLS`, `PROFIL_COLS`,
`MENTIUNI_COLS`, `ETICHETE_COLS`). When a v1 column changes, change that file, `validate.py`,
`build.py` and this file together. The v2 column lists are in `data/taxonomy-v2/schema.json` (`headers`)
and in the `pachet.json` of an overlay (`headers`). No Python constant repeats them.
[Keeping this file complete](#keeping-this-file-complete) shows how to check that every column is described.

## Production files (v1)

| File | Written by | Section |
| --- | --- | --- |
| `data/proiecte.csv` | a person | [proiecte.csv](#proiectecsv) |
| `data/orgs.csv` | a person | [orgs.csv](#orgscsv) |
| `data/taxonomy.json` | a person | [taxonomy.json](#taxonomyjson) |
| `data/profil.csv` | `profile.py` and `search.py` | [profil.csv](#profilcsv) |
| `data/mentiuni.csv` | `search.py`; a person sets `editor` | [mentiuni.csv](#mentiunicsv) |
| `data/mentiuni_etichete.csv` | `review.py` | [mentiuni_etichete.csv](#mentiuni_etichetecsv) |
| `data/review/raw.jsonl`, `data/review/sugestii.csv` | `review.py` (the repository ignores them) | [mentiuni_etichete.csv](#mentiuni_etichetecsv) |
| `data/form.json` | `form.py --save` | [form.json](#formjson) |
| `data/site.json` | a person | [site.json](#sitejson) |
| `site/data.json` | `build.py` | [data.json](#datajson) |
| Sheet tabs `proiecte`, `orgs`, `propuneri`, `_sync` | `sheets.py`, a person, the Form | [Google Sheet tabs](#google-sheet-tabs-and-the-sync-marker) |

## Taxonomy v2 files (preview)

| File or folder | Written by | Section |
| --- | --- | --- |
| `data/taxonomy-v2/intrari.csv` | a person | [intrari.csv (v2)](#intraricsv-v2) |
| `data/taxonomy-v2/concepte.csv` | a person | [concepte.csv](#conceptecsv) |
| `data/taxonomy-v2/valori.csv` | a person | [valori.csv](#valoricsv) |
| `data/taxonomy-v2/roluri-linkuri.csv`, `gazde-linkuri.csv` | a person | [Link roles and hosts](#link-roles-and-hosts) |
| `data/taxonomy-v2/integrare/relatii.csv` | a person | [relatii.csv](#relatiicsv) |
| `data/taxonomy-v2/arii.csv` | a person | [arii.csv](#ariicsv) |
| `data/taxonomy-v2/revizuire.csv` | a person | [revizuire.csv (v2)](#revizuirecsv-v2) |
| `data/taxonomy-v2/mapari-externe.csv` | a person | [mapari-externe.csv](#mapari-externecsv) |
| `data/taxonomy-v2/colectare-interzisa.csv` | a person | [colectare-interzisa.csv](#colectare-interzisacsv) |
| `data/taxonomy-v2/furnizori.csv` | a person | [furnizori.csv](#furnizoricsv) |
| `data/taxonomy-v2/integrare/intrebari.csv`, `data/taxonomy-v2/ina-alias.csv` | a person | [intrebari.csv](#intrebaricsv), [ina-alias.csv](#ina-aliascsv) |
| `data/taxonomy-v2/judete.csv` | a copy of `core-assets` | [judete.csv](#judetecsv) |
| `site/ina/index.json` | `build.py --with-ina` | [Baby INA index](#baby-ina-index-siteinaindexjson) |
| `data/taxonomy-v2/setari.json`, `schema.json`, `versiuni.json`, `manifest.json`, `catalogue.json` and the history files | a person, or `validate.py --export` | [Settings, contract and history](#settings-contract-and-history) |
| `data/taxonomy-v2/integrare/` | `integrare.py` and a person | [Integration overlay](#integration-overlay-integrare) |
| `data/taxonomy-v2/observatii/` | `profile.py`, `search.py`, `review.py` | [Observations](#observations-observatii) |
| `data/form-v2.json` | `form.py --write-map` | [form-v2.json](#form-v2json) |
| Sheet tabs `v2-intrari`, `v2-revizuire` | `sheets.py` | [Google Sheet tabs](#google-sheet-tabs-and-the-sync-marker) |

The model is in `docs/specs/taxonomy-v2.md`. The editing guide (in Romanian) is `data/taxonomy-v2/README.md`.
[Taxonomy v2 package](#taxonomy-v2-package) says which parts are draft.

## Rules for every CSV

These rules are for the v1 files. A v2 table follows the [conventions of the v2 files](#conventions-of-the-v2-files).

- Encoding is UTF-8. The separator is a comma. A cell that holds a comma, a quote or a new line
  has quotes around it. Google Sheets and Excel do this on their own.
- A **list cell** (`linkuri`, `repos`, `mention_hosts`) holds values separated by a space, a new
  line or `|`. It can also hold a JSON array. A comma at the end of a value is ignored, because
  people type lists that way.
- The cell `tip` is different: it is comma-separated, and the main type comes first.
- A generated file never gets a hand edit. The exception is the column `editor` in `mentiuni.csv`.
- An empty cell means "unknown" or "not applicable". The scripts never write the text `null` or `n/a`.

## proiecte.csv

One row for each **project** (`fel` = `proiect`) or **resource** (every other `fel`: a list, an article, a
guide, a campaign, research). Order of columns: as in the table.

| Column | Meaning | Format and rules |
| --- | --- | --- |
| `slug` | Unique name of the entry. It is also the address, `/<kind>/<slug>/`. | Lower-case letters, digits and single hyphens. **Unique across `proiecte.csv` and `orgs.csv`.** Error if wrong or repeated. |
| `fel` | What the entry is. | One key from `taxonomy.json` → `fel`: `proiect`, `resursa`, `articol`, `ghid`, `campanie` or `cercetare`. Error if anything else. Every value but `proiect` puts the entry on the "Resurse & liste" tab; the site shows the label ("Articol", "Ghid", …) next to the entry. |
| `nume` | Name, as the project writes it. | Required. |
| `descriere_scurta` | One sentence for cards and lists. | About 90 characters at most. Free text. |
| `descriere` | What it does, for whom, from which data. | Free text. `build.py` ignores a description that is only boilerplate, and then uses the site's own meta description. |
| `url` | Main address. | A full address; `https://` is added when missing. Warning if empty. Error if invalid. Warning if another entry has the same address. |
| `linkuri` | **All other links**, in one cell. | List cell. Write `role:URL` to name the role (`donatii:`, `despre:`, `contact:`, `termeni:`, `date:`, `api:`, `mcp:`, `cod:`). Without a role, the host decides (Facebook, GitHub, …); the rest are `web`. The first GitHub, GitLab or `cod:` link is the source code. The roles and hosts are in `taxonomy.json`. Error for an unknown role or an invalid link. |
| `domeniu` | Subject area. | One key from `taxonomy.json` → `domenii`. Required. |
| `tip` | Kind of tool. | One or more keys from `tipuri`, comma-separated, main type first. Error for an unknown key. Warning for a project with no type. |
| `cuvinte` | Keywords. | Comma-separated. `build.py` drops the ones in `cuvinte.ignora` and rewrites the ones in `cuvinte.alias`. It drops `local:*` keywords, because `oras` holds the city. |
| `acoperire` | Geographic reach. | One key from `acoperire`: `national`, `local` or `international`. Empty means `national` (the site shows it so); error for an unknown key. |
| `oras` | City, for local entries. | Free text. Warning if `acoperire` is `local` and this is empty. |
| `autor` | People or organisations behind it. | Separate names with ` / ` (a comma or ` & ` also works). **A name that is the `slug` of a row in `orgs.csv` links the entry to that organisation**: the entry page shows the organisation, and the organisation page lists its entries. Any other name stays plain text; the site shows other entries with the same name under "De același autor". Warning when a name looks like a slug but is not in `orgs.csv`. |
| `contact` | A contact point. | Optional. Free text. |
| `civictech` | The entry is civic tech: made by civil society, volunteers, journalists or researchers. | `1`, `0` or empty. Error for any other value. |
| `stare` | Manual state. | Empty (the profiler decides), `arhivat` or `offline`. A manual value wins over the profiler, and the site then ignores what is live at the old address. |
| `nota` | Internal note. | Never shown on the site. |

A row with no `descriere_scurta` and no `descriere` gives a warning.

## orgs.csv

One row for each **organisation**. It has the same columns as `proiecte.csv`, **minus** `fel`,
`tip`, `autor`, `contact` and `civictech`. An organisation has no kind (`build.py` sets it to
`organizatie`), no type, and no author. The rules for the shared columns are the same. A slug
cannot repeat a slug of `proiecte.csv`.

Order of columns: `slug`, `nume`, `descriere_scurta`, `descriere`, `url`, `linkuri`, `domeniu`,
`cuvinte`, `acoperire`, `oras`, `stare`, `nota`.

## taxonomy.json

The lists of allowed values. `validate.py` checks the CSVs against it. `app.js` builds its filters
from it. `form.py --apply` copies it into the Google Form's choices.

| Key | Holds | Fields |
| --- | --- | --- |
| `domenii` | Subject areas. The order is the order on the site. | `key`, `label`, `short` (a short label), `hint` (a line under the area, listing its topics) |
| `tipuri` | Kinds of tool. | `key`, `label`, `hint` |
| `acoperire` | Geographic reach. | `key`, `label` |
| `fel` | The values of the column `fel`. | `key`, `label`, `kind` (the tab the entry goes to: `proiect` or `resursa`) |
| `kinds` | The tabs: `proiect`, `organizatie`, `resursa`, `publicatie` (v1 has the first three). The key is also the folder of the entry's page. | `key`, `label` |
| `cuvinte` | Keyword clean-up. | `ignora` (a list of keywords to drop), `alias` (a map: variant → canonical form) |
| `linkuri.roluri` | Link roles. | `key`, `label`, `hosts` (hosts that give the role without a prefix) |

A new `key` in `domenii`, `tipuri` or `acoperire` works at once in `validate.py` and on the site.
Run `uv run scripts/form.py --apply` to refresh the Form's choices. A role in `linkuri.roluri` that shows
a network logo must also be in `NETWORK` in `site/app.js` and in `NETWORK_ROLES` in
`scripts/common.py`.

## profil.csv

What `profile.py` saw on the entry's site, one row for each slug. **Generated.** It holds the
column names of `PROFIL_COLS`. A site that is offline keeps the fields that did not need the site.
`build.py` reads this file, applies the entry's manual `stare`, and writes `data.json`.

**Liveness**

| Column | Meaning |
| --- | --- |
| `slug` | Key; the same as in `proiecte.csv` / `orgs.csv`. |
| `url` | The address that was fetched (from the CSV). |
| `final_url` | The address after redirects. |
| `http_status` | Last HTTP status code; `0` when no answer came. |
| `status` | `activ`, `mutat` (it redirects to another registered domain), `offline` (an error, an HTTP error, or a subpage that now redirects to the home page), `parcat` (a parked domain) or `blocat` (bot protection or a timeout, which the browser pass then decides). |
| `error` | Text of the network error, if there was one. |
| `ssl_error` | `1` when the certificate check failed and the profiler fetched the page without it. |
| `parked` | `1` when the page looks like a parked domain. |
| `fetched_at` | UTC time of the fetch, ISO 8601. |

**Page metadata**

| Column | Meaning |
| --- | --- |
| `title` | The page's `<title>`. |
| `og_title` | `og:title` or `twitter:title`. |
| `site_name` | `og:site_name`. |
| `description` | The meta description. `build.py` uses it when the curated description is missing or boilerplate, and the site is `activ` or `mutat`. |
| `lang` | The language the page declares (`ro`, `ro-RO`, …). |
| `generator` | The `<meta name="generator">`, up to 60 characters (`WordPress 6.5`). |
| `words` | Number of words in the home page body. |
| `copyright_year` | The newest year in a © notice. |
| `feed` | Address of the RSS or Atom feed. |
| `sitemap_urls` | Number of addresses in the sitemap. |

**Links and images**

| Column | Meaning |
| --- | --- |
| `repos` | GitHub addresses found for the entry, space-separated, at most 5. |
| `social` | JSON: social-network links found on the home page, `{"facebook": "https://…"}`. Keys are link roles. |
| `img_src` | Path of the entry's image, `img/og/<slug>.webp` (under `site/`). |
| `img_kind` | `og` (the page's share image), `logo` (an image with a width under 1.3 times its height: a logo or a square image), or `screenshot` (taken in a browser when no usable image exists). |
| `img_w`, `img_h` | Size of the image in pixels. |
| `img_color` | Dominant colour, `#rrggbb`. |
| `img_source` | Where the image came from: the image address, the page address for a screenshot, or `manual` for a file that a person put in `site/img/og/<slug>.webp`. The profiler keeps a `manual` image and never fetches over it. |
| `icon` | Path of the favicon, `img/icon/<slug>.webp`. The profiler replaces it while it is under 64 px and a bigger one exists. |

The favicons of the entry's *other* links are in `site/img/linkicon/<host>.webp`. No column holds them.

**Age and activity**

| Column | Meaning |
| --- | --- |
| `wayback` | Address of the Wayback Machine capture. Only filled for `offline` and `parcat` entries. |
| `first_seen` | Date of the first Wayback capture, `YYYY-MM-DD`. |
| `last_capture` | Date of the last Wayback capture. |
| `archive_months` | Number of months with a Wayback capture. |
| `cert_first` | Date of the first TLS certificate issued for the host (crt.sh). Only for entries on their own domain. |
| `updated` | The newest date among the signals below. It must be older than yesterday: a page that reports today's date is not a real edit. |
| `updated_src` | Where `updated` came from: `cod` (last push to the repository), `feed`, `wordpress`, `sitemap`, `server` (the `Last-Modified` header) or `arhiva` (the last Wayback capture, for a site that is down). |

`build.py` shows the older of `first_seen` and `repo_created` as the entry's age (`since`). It uses `cert_first` only when both are empty, because a domain can be older than the project that now lives on it.

**GitHub**

Filled from the first repository in `repos`. All are empty when there is no repository.

| Column | Meaning |
| --- | --- |
| `repo` | `owner/name`. |
| `repo_created` | Date the repository was created. |
| `repo_archived` | `1` when the repository is archived. |
| `stars`, `forks` | Counts. |
| `open_issues` | Open issues, **without** pull requests. |
| `commits` | Number of commits on the default branch. |
| `contributors` | Number of contributors, anonymous ones included. |
| `last_commit` | Date of the last commit. |
| `license` | SPDX identifier (`MIT`). Empty when GitHub reports no licence. |
| `language` | The main language of the repository. |

**Reach**

| Column | Meaning | Written by |
| --- | --- | --- |
| `wiki_refs` | Number of Romanian and English Wikipedia articles that link to the site's domain. | `profile.py --extra` |
| `opr` | Open PageRank score of the domain. | `profile.py --opr` |
| `mentions` | Number of different hosts (`host`) among the **kept** rows of `mentiuni.csv`. | `search.py` |
| `mention_hosts` | Those hosts, space-separated, at most 12, in the order of the file. | `search.py` |
| `search_social` | JSON: social profiles and a GitHub profile that the search found, `{"instagram": "https://…"}`. Only handles that carry the entry's name count. | `search.py` |

A refresh of a profile row (`profile.py`, also with `--force`) keeps the columns that other stages wrote:
`mentions`, `mention_hosts` and `search_social` (`search.py`), `opr` (`--opr`), and each `--extra` signal for which
the new fetch found nothing (`cert_first`, `wiki_refs`, the repository columns, and so on). A failed call never turns a
known value into a blank. A row for a changed `url` keeps only the three `search.py` columns. The rule is
`merge_profile` in `scripts/common.py`.

## mentiuni.csv

Every search result for every entry, **kept or not**. One row for each (`slug`, `url`). `search.py`
writes it. A person reads it and sets `editor`.

| Column | Meaning |
| --- | --- |
| `slug` | The entry the search was for. |
| `provider` | `serper` (Google) or `brave`. |
| `query` | The query that returned the result. |
| `rank` | Position in that query's results; `1` is first. |
| `url` | Address of the result, without `#fragment`. |
| `host` | Host of the address, without `www.`. |
| `title` | Title the engine showed. |
| `snippet` | Text the engine showed, at most 300 characters. |
| `date` | Date the engine showed, when it showed one. |
| `regula` | The first rule that would drop the row. Empty when no rule drops it. Values: `magazin` (app stores, online shops), `social` (social networks), `cod` (code hosts; the repository is profiled already), `registru` (company registries), `ferma` (sites that build a page for any domain), `zgomot` (sites that answer any name: dictionaries, job boards, databases), `propriu` (the entry's own site, its linked sites, its author's sites). The regexes are in `RULES` in `scripts/search.py`. |
| `editor` | The editor's verdict. `1` keeps the row even if a rule dropped it. `0` drops it even if no rule did. Empty: the rule decides. Error for any other value. `search.py` keeps this column on every rewrite. |
| `fetched_at` | UTC time of the request. |

A row is **kept** when `editor` is `1`, or when `editor` is empty and `regula` is empty
(`is_kept` in `scripts/common.py`).

## mentiuni_etichete.csv

Claude Haiku's labels for the kept results. **Generated** by `review.py`; the file does not exist
until the first run. One row for each (`slug`, `url`). `build.py` turns the labels into the reach
counts that feed the relevance score.

| Column | Meaning |
| --- | --- |
| `slug`, `url` | The row of `mentiuni.csv` that was labelled. |
| `despre_proiect` | `1` only when the page is about this project or organisation. `0` for a page that only mentions the name by chance. |
| `tip_sursa` | `stire` (news), `cercetare`, `guvern`, `raport_ong`, `director` (a directory or listing), `social` or `altul`. |
| `independent` | `1` when the page is not run by the project itself, by its author, or by a partner. |
| `model` | The model that wrote the label. |
| `labelled_at` | UTC time of the label. |

`review.py` also writes `data/review/raw.jsonl` and `data/review/sugestii.csv`. Those files are
suggestions for corrections to `proiecte.csv`. A person accepts them by hand. Git ignores them.
Each answer in `raw.jsonl` carries `inputs`: five hashes (the entry text, the set of result URLs sent, the vocabulary,
the prompt with its answer schema, and the model). `review.py` reviews an entry again when one of them changes.
A v2 root keeps these files in its `observatii/review/` folder, with `propuneri-vocabular.csv` for terms that no
concept covers.

`build.py` counts a label only for a kept row of the same `slug` and `url`. It reports the label coverage (labelled
kept rows over all kept rows) in its last line, and `review.py` reports it after every run.

## form.json

The template of the proposal Google Form: a list of questions. `form.py --save` reads it from the
Form; `form.py --apply` writes it to the Form. The Form's answers go to the tab `propuneri` of the
Google Sheet, and **the title of a question is the column name there**. Rename a question with care.

| Field | Meaning |
| --- | --- |
| `title` | The question, and the column name in `propuneri`. |
| `required` | `true` when the visitor must answer. |
| `kind` | The question type (`radio`, text, …). |
| `choices` | The answers to pick from. `form.py --apply` refreshes the choices of "Domeniu", "Tip", "Acoperire" and "Ce propui?" from `taxonomy.json`. |

The columns of `propuneri` do not match the columns of `proiecte.csv`: a person copies each
accepted row by hand and adds `slug`, `fel` and the other missing cells. See `docs/BACKLOG.md`
for the plan to order the questions like the CSV. The planned v2 Form does not use this file: see [form-v2.json](#form-v2json).

## site.json

Where a visitor can report a problem with an entry: the entry page's "Semnalează o problemă". `build.py`
copies the file into `data.json` as `site`. An empty value hides that option.

| Key | Meaning |
| --- | --- |
| `issues` | Address of GitHub's "new issue" page. The site adds a title and a body that name the entry. |
| `sheet` | Address of the Google Sheet, ending in `/edit`. The site adds the tab and the entry's row. |
| `tabs` | The Sheet's tab ids, `proiecte` and `orgs`: the number after `gid=` in the Sheet's address. |
| `email` | An address for the "send an e-mail" option. Empty by default, so that option is hidden. |

A v2 root keeps the same keys in `setari.json`, under `site`. There `tabs` holds `intrari` instead.

## data.json

What the browser loads: `generated` (time), `checked` (the newest `fetched_at`), `taxonomy`
(`taxonomy.json` without `cuvinte`), `site` (`site.json`) and `items`. **Generated** by `build.py`; the field list is in
`main()` of `scripts/build.py`. Some fields do not copy a column:

- `status`: `activ`, `offline`, `arhivat`, `necunoscut` or `neverificat`. A manual `stare` wins over
  the profiler. The profiler's `mutat` becomes `activ` (the entry then gets `movedFrom` and the new
  address), `parcat` becomes `offline`, and `blocat` becomes `necunoscut`. `neverificat` means no
  profile row exists. An `offline` site with no Wayback capture for over a year becomes `arhivat`.
- `row`: the entry's row in its Sheet tab (`proiecte` or `orgs`): the CSV order plus the header row.
- `fel`: the column `fel` (empty for an organisation). `kind` is the tab, from `fel`.
- `authors`: the `autor` cell as a list of `{name, org}`. `org` is the slug of an organisation when the cell
  named one (then `name` is that organisation's name), else empty.
- `score`: 0 to 100 for the "Relevanță" sort. Activity counts 30, reach 25, volume 15, longevity 15
  and documentation 15.
- `stale`: the year of the last sign of life, when an active site shows no sign of an edit for three
  years, or its repository is archived. A dated update (`updated`) is the last sign of life. Only without one, the
  `copyright_year` stands in, as `<year>-01-01`, and never after today.
- `reach`: `indep`, `stiri`, `cercetare`, `guvern` and `ultima` (see `search.py` and `review.py`). With labels for only some
  of the kept rows of an entry, `indep` also counts the hosts of the unlabelled kept rows, the other counts come from the
  labels alone, and the entry has `provisional: true`. Without any label, the kept hosts stand in for `indep`.

## Google Sheet tabs and the sync marker

The Google Sheet `civtech.gov2.ro` mirrors CSVs. [ARCHITECTURE.md](ARCHITECTURE.md#editing-in-google-sheets) shows the workflows.
`scripts/sheets.py` writes the tabs. Every cell is plain text. Row 1 holds the column names, in the order of the CSV.

| Tab | Root | Holds | Written by |
| --- | --- | --- | --- |
| `proiecte` | v1 | `data/proiecte.csv`; row 1 is `PROIECTE_COLS` | `sheets.py` (push and pull), a person |
| `orgs` | v1 | `data/orgs.csv`; row 1 is `ORGS_COLS` | `sheets.py`, a person |
| `propuneri` | none | The answers of the proposal Form. The title of a question is the column name. | the Form |
| `v2-intrari` | v2 | `intrari.csv`; row 1 is `headers["intrari.csv"]` of `schema.json` | `sheets.py --data-dir` |
| `v2-revizuire` | v2 | `revizuire.csv`; only with `--tabs v2-intrari,v2-revizuire` | `sheets.py --data-dir` |
| `_sync` | both | The sync marker, below. | `sheets.py push` |

- A root accepts only its own tabs: `proiecte` and `orgs` for v1, `v2-intrari` and `v2-revizuire` for v2. `sheets.py` refuses
  every other name in `--tabs`, `propuneri` and `_sync` included. Only `push` creates a `v2-` tab.
- The sync never reads or writes `propuneri`.
- A row is found by its key: `slug` in `proiecte`, `orgs` and `v2-intrari`; `id` in `v2-revizuire`.
- Drop-downs. A column with one code or one concept gets a strict drop-down. A v2 column that takes several IDs gets a list
  that only suggests, and only when the list has at most 40 values. A pick from a suggestion list may replace the whole cell with
  that one value (not tried in Google Sheets). The v1 columns `fel`, `domeniu`, `acoperire`, `stare` and `civictech` are strict; `tip` only suggests.

**The tab `_sync`.** The marker has one row for each synced tab. `push` creates the tab and writes it last. The base of a
three-way comparison is the CSV that the marker names.

| Column | Meaning |
| --- | --- |
| `tab` | The name of the synced tab (`proiecte`, `orgs`, `v2-intrari`, …). One row for each tab. |
| `commit` | The full commit hash that held the pushed CSV. |
| `sha256` | The SHA-256 of the CSV bytes that `push` wrote. A reader runs `git show <commit>:<path>` and compares it. |
| `time` | UTC time of the push, `YYYY-MM-DDTHH:MM:SSZ`. |

`push` writes a marker only when the CSV it pushed is the file at `HEAD`. Otherwise it warns and keeps the old row.
A marker that names an unknown commit, or a commit with other bytes, is an error. A row without `tab`, `commit` or `sha256`,
or two rows for one tab, is an error. A person deletes a row to make `sheets.py` forget that tab. Do not edit the tab by hand.

## Taxonomy v2 package

`data/taxonomy-v2/` is the draft `2.0.0-draft.2` (`schema.json` → `version`). It is a **preview and the migration
target**. Every classification in it is a proposal. The production site, `data/` and the default root of every script stay on v1.

Three kinds of root hold v2 data. A script that gets `--data-dir` finds out which kind with `common.data_schema`:

| Root | Marker file | Holds |
| --- | --- | --- |
| v1 | `proiecte.csv` and `taxonomy.json` | The production files above. The default (`data/`). |
| v2 package | `schema.json` | The vocabulary and tables below. `data/taxonomy-v2/`. |
| v2 overlay | `pachet.json` | Only entry-level tables. It takes every other file from its `base`. `data/taxonomy-v2/integrare/` is the one overlay. |

`validate.py --data-dir <root>` runs the package checks of `scripts/taxonomy_v2.py`. `data/taxonomy-v2/validate.py` runs
the same checks (add `--baseline`, `--export` or `--publication`).
`validate.py` also warns, and never fails, when an entry with `relatie_date` `fara-date` has extracted fields:
it reads `campuri_din_surse` in `observatii/inventare/rezumat.csv`. One of the two records is wrong, and the editor decides which.

### Conventions of the v2 files

- Encoding, separator and quoting are the same as for the v1 CSVs.
- A list cell holds IDs separated by `|`, with no space. The v1 rule (space, new line or comma) does not apply.
- A classification cell holds an ID, never a label. Labels live in `concepte.csv`, `valori.csv` and `arii.csv`.
  An ID has no diacritics. A concept ID is `<scheme>:<name>` (`subiect:finante-publice`).
- An empty cell means unknown or not applicable. A code list has no row for "empty".
- A code with `statut` `retras` cannot be used any more.
- The column lists are in `schema.json` → `headers`. `field_rules` gives each column a rule. A rule has a `kind`
  (`slug`, `text`, `links`, `integer`, `code`, `concept`, `area`, `role`, `lifecycle`, `concept_id`, `concept_ref`, `text_list`)
  and, as the kind needs: `required`, `list` (a code list of `valori.csv`), `scheme` (a concept scheme), `min_items`,
  `max_items` (`null` means unbounded), `level` (`root` or `narrower`), `empty_allowed_when` and `private`.
  A `private` column never reaches the public `data.json`.
- The key of each table is in `schema.json` → `keys`. A missing or repeated key is an error.
- The lifecycle codes are `propus` (proposed), `acceptat` (accepted) and `retras` (withdrawn).

### intrari.csv (v2)

One row for each entry (project, organisation or resource). Today it holds the 122 entries of the v1 catalogue, with the same slugs. Order of columns: as in the table.

| Column | Meaning | Rule |
| --- | --- | --- |
| `slug` | Unique name of the entry; the join key of `observatii/`. | Same format as v1. Required. |
| `tip_entitate` | What the entry is. | Code list `tip_entitate`: `proiect`, `organizatie`, `resursa`, `publicatie`, `set-date`, `campanie`. Required. |
| `sectiune_url` | The site section and the folder of the entry's page. | Code list `sectiune_url`: `proiect`, `organizatie`, `resursa`, `publicatie` (tab "Analize & investigații"). Required. `tip_entitate` `organizatie` needs `sectiune_url` `organizatie`. No other rule ties `tip_entitate` to `sectiune_url`: the section follows this column, row by row. A moved entry keeps a stub page at its old address (`MOVED` in `build.py`: slug → old section). An entry that left `proiect` keeps its old GUID in `feed.xml`, which lists every section. |
| `nume`, `descriere_scurta`, `descriere`, `url`, `linkuri` | The original text and links of the v1 row. | Copied without rewriting. `nume` is required. A role prefix in `linkuri` must be an `id` of `roluri-linkuri.csv`. |
| `subiect_principal` | The one top-level subject that places the entry in the grouped list. | One concept of the scheme `subiect`, top level. It must be in `subiecte`. Empty only when `clasificare_stare` is `de-revizuit`. |
| `subiecte` | The top-level subjects the entry covers. | At least one concept of `subiect`, top level. Empty only in `de-revizuit`. A value needs a `subiect_principal`. |
| `teme` | Narrower subjects. | Concepts of `subiect` that have a broader concept. The top-level subject of each topic must be in `subiecte`. |
| `scopuri` | The civic purpose. | Concepts of the scheme `scop`. |
| `functionalitati` | What a user or the organisation can do. | Concepts of `functie`. |
| `formate` | The form of the content or tool. | Concepts of `format`. |
| `tehnologii` | A technology the entry uses or offers. A subject mention is not enough. | Concepts of `tehnologie`. |
| `institutii_vizate` | The institution types it discusses, serves or uses as a data source. It does not assert ownership. | Concepts of `institutie`. |
| `tip_organizatie` | The kind of organisation. | Concepts of `organizatie`. Only when `tip_entitate` is `organizatie`. |
| `maturitate` | The stage, when the sources show one. | Zero or one concept of `maturitate`: `experiment`, `prototip`, `pilot`, `operational`. |
| `nivel_acoperire` | How far the entry reaches. | Code list `nivel_acoperire`: `national`, `local`, `international`, `necunoscut`. Required. `local` needs an area of type `judet` or `localitate`. |
| `arii_acoperite` | The areas it covers. | IDs of `arii.csv`. |
| `detaliere_date` | The geographic detail of the data, independent of project reach. | Optional code: `agregat-national`, `judete`, `localitati`, `judete-localitati`. Empty means unverified or not applicable. |
| `dovada_detaliere` | The evidence page for the recorded data detail. | An HTTP(S) URL is required when `detaliere_date` is set. |
| `relatie_date` | How the entry relates to data. | Optional code: `date-publice`, `date-proprii`, `calcul`, `fara-date`. Empty means not assessed, and an empty value leaves the entry out of the variable inventory (`/date/`), like `fara-date` (see "Scope of the variable inventory"). The explorer and `/date/` show two groups: `cu-date` (the first three codes) and `fara-date` (that code and an empty value). Only a project or a resource has one: a value on an organisation is an error. `fara-date` and `detaliere_date` exclude each other. When two codes apply, use the first one in the list order. The Form has no question for it. |
| `localitate_originala` | The v1 `oras`, unchanged. | Text. It does not limit the coverage. |
| `autor_original` | The v1 `autor`, unchanged. | Text. `relatii.csv` holds the structured form. |
| `contact` | The v1 `contact`. | Text. |
| `civictech_original` | The v1 `civictech`, kept as legacy data. It is not a new certification. | Code list `civictech_original`: `0`, `1` or empty. |
| `stare` | The v1 manual state. | Code list `stare_manual`: `arhivat`, `offline` or empty. It does not describe maturity or review. |
| `nota` | Internal note. | Text. Private. |
| `clasificare_stare` | Is the classification ready? Does the entry go on the public site? | Code list `clasificare_stare`: `propus`, `acceptat`, `de-revizuit`, `ascuns`. Required. It is not an HTTP status. `ascuns` (hidden) keeps the entry, its classification and its observations in the data. The public build leaves the entry out (see the publication gate). A hidden entry still needs a full classification. |
| `incredere` | How well the sources support the classification. In the overlay it is the lowest confidence among the entry's claims. | Code list `incredere`: `mica`, `medie`, `mare`. Required. It is not a calibrated probability. |
| `sursa_fisier`, `sursa_rand` | The source of the v1 row: `proiecte.csv` or `orgs.csv`, and the CSV record number (the header is record 1). | Private. `sursa_rand` is an integer. |
| `nota_clasificare` | Internal note on the classification. | Text. Private. |

`validate.py --baseline` proves that the text columns equal the rows of `source/` that `sursa_fisier` and `sursa_rand` name.
A list in `intrari.csv` has no repeated, blank or padded item.

### concepte.csv

The controlled vocabulary. One row for each concept. The model follows SKOS, but the files are not an RDF export.

| Column | Meaning | Rule |
| --- | --- | --- |
| `id` | `<scheme>:<name>`. | Unique. The part before `:` must equal `schema`. Lower case, no diacritics. |
| `schema` | The concept scheme. | Code list `concept_schema`: `subiect`, `scop`, `functie`, `format`, `tehnologie`, `institutie`, `maturitate`, `organizatie`. |
| `eticheta_ro`, `eticheta_en` | The preferred labels. | Required. A label is unique in its scheme and language (case ignored). |
| `alternative_ro` | Other Romanian labels the search should find. | `\|`-separated text. Optional. |
| `definitie_ro` | The definition. | Required. |
| `mai_larg` | The broader concept. | A concept of the same scheme. The hierarchy has no cycle. A top-level subject has none. |
| `asociate` | Related concepts. | Concept IDs. |
| `statut` | Lifecycle. | Code list `concept_statut`: `propus`, `acceptat`, `retras`. |

A new concept needs a new `id`. Do not change an `id` to correct a label.

### valori.csv

The code lists of the package. One row for each code.

| Column | Meaning |
| --- | --- |
| `lista` | The name of the code list. |
| `cod` | The code. `lista` and `cod` together are unique. A code has no `\|` and no padding. |
| `eticheta_ro`, `eticheta_en` | The labels. `eticheta_ro` is required. |
| `definitie_ro` | The meaning of the code. |
| `statut` | `propus`, `acceptat` or `retras`. The checks refuse a `retras` code in data. |
| `ordine` | An integer, unique in the list. It sets the order on the site and in the Form. |

Every list is used by a column of `schema.json`, and every list that `schema.json` names exists. Both directions are errors.

| List | Used by | Codes |
| --- | --- | --- |
| `tip_entitate` | `intrari.csv` `tip_entitate` | `proiect`, `organizatie`, `resursa`, `publicatie`, `set-date`, `campanie` |
| `sectiune_url` | `intrari.csv` `sectiune_url` | `proiect`, `organizatie`, `resursa`, `publicatie` |
| `detaliere_date` | `intrari.csv` `detaliere_date` | `agregat-national`, `judete`, `localitati`, `judete-localitati` |
| `relatie_date` | `intrari.csv` `relatie_date` | `date-publice`, `date-proprii`, `calcul`, `fara-date` |
| `nivel_acoperire` | `intrari.csv` | `national`, `local`, `international`, `necunoscut` |
| `clasificare_stare` | `intrari.csv` | `propus`, `acceptat`, `de-revizuit`, `ascuns` |
| `incredere` | `intrari.csv` | `mica`, `medie`, `mare` |
| `stare_manual` | `intrari.csv` `stare` | `arhivat`, `offline` |
| `civictech_original` | `intrari.csv` | `0`, `1` |
| `concept_schema` | `concepte.csv` `schema` | `subiect`, `scop`, `functie`, `format`, `tehnologie`, `institutie`, `maturitate`, `organizatie` |
| `concept_statut` | `concepte.csv` `statut` | `propus`, `acceptat`, `retras` |
| `relatie_predicat` | `relatii.csv` `predicat` | `atribuit_in_sursa`, `creat_de`, `mentinut_de`, `publicat_de`, `finantat_de`, `parte_din`, `ofera`, `foloseste`, `date_din` |
| `relatie_stare` | `relatii.csv` `stare` | `rol_neconfirmat`, `propus`, `acceptat`, `respins` |
| `tip_arie` | `arii.csv` `tip` | `tara`, `regiune`, `judet`, `localitate` |
| `prioritate` | `revizuire.csv` | `mare`, `medie`, `mica` |
| `revizuire_stare` | `revizuire.csv` `stare` | `deschis`, `acceptat`, `respins`, `amanat`, `tehnic` |
| `mapare_relatie` | `mapari-externe.csv` `relatie` | `closeMatch`, `exactMatch`, `broadMatch`, `narrowMatch`, `relatedMatch` |
| `mapare_stare` | `mapari-externe.csv` `stare_mapare` | `propus`, `acceptat`, `respins` |
| `granularitate_set` | `fise-date.csv` `granularitate` | 22 codes, one for each `record_grain` value of `structura/recipes/*.json` but `unknown`: `subiect-juridic`, `teritoriu`, `agregat`, `contract`, `achizitie-directa`, `firma-an`, `firma-perioada`, `institutie-an`, `instanta-an`, `document`, `raport`, `set-de-date`, `proiect`, `propunere`, `canal`, `numire`, `observatie-guvernanta`, `plati-agregat`, `curs-valutar-zi`, `cod-clasificare`, `cont`, `inregistrare-registru` |
| `acces_set` | `fise-date.csv` `acces` | `web`, `fisier`, `api`, `api-cheie`, `la-cerere` |
| `rol_identificator` | `fise-date.csv` `identificatori` (the part after the colon) | `autoritate-contractanta`, `furnizor`, `firma`, `institutie`, `uat`, `obiect`, `contribuabil`, `creditor` |

A column that holds a list of codes cannot have a field rule. `schema.json` → `list_columns` names the list of such a column (`{"fise-date.csv": {"granularitate": "granularitate_set", ...}}`), so that the rule "every list is used" holds. `validate.py` checks the cells (`data_cards.py`).

### Link roles and hosts

`roluri-linkuri.csv` lists the link roles. `gazde-linkuri.csv` says which host gives which role. Together they replace
`linkuri.roluri` of `taxonomy.json` for a v2 root.

| File | Column | Meaning |
| --- | --- | --- |
| `roluri-linkuri.csv` | `id` | The role (`github`, `donatii`, …). Lower-case letters only, because it appears in a `role:URL` token. The role `web` must exist: it is the fallback. |
| | `eticheta_ro`, `eticheta_en`, `definitie_ro` | Labels and meaning. |
| | `statut`, `ordine` | Lifecycle and order, as in `valori.csv`. |
| `gazde-linkuri.csv` | `gazda` | A plain lower-case host, such as `facebook.com`. No scheme, path or wildcard. Unique. |
| | `rol` | The `id` of a role. |

A role that shows a network logo also needs code in `NETWORK_ROLES` (`scripts/common.py`) and `NETWORK` in the browser code.

### relatii.csv

Structured relations between an entry and a person, an organisation or another entry. The predicate `date_din` records a named data provider or source publication.
It remains separate from authorship and monitored institutions.

| Column | Meaning | Rule |
| --- | --- | --- |
| `id` | The relation (`L001`, …). | Unique. |
| `subiect` | The entry the relation is about. | A `slug` of `intrari.csv`. |
| `predicat` | The kind of relation. | Code list `relatie_predicat`. `atribuit_in_sursa` means "named in the source, role unknown". |
| `obiect` | The entry on the other end. | A `slug` of `intrari.csv`. Fill exactly one of `obiect` and `obiect_literal`. |
| `obiect_literal` | The other end as text, when it is not an entry. | Text. |
| `camp_sursa`, `valoare_sursa` | The v1 column and value that the relation comes from. | An accepted role other than `atribuit_in_sursa` needs `valoare_sursa`. |
| `stare` | Has an editor confirmed it? | Code list `relatie_stare`. `rol_neconfirmat` means the role is not confirmed; the site then shows the name neutrally. |

For `date_din`, use `obiect_literal` for the canonical provider name, or `obiect` for a catalogue entry.
Set `camp_sursa=surse_date` and put the evidence page URL in `valoare_sursa`.
The public build exports accepted rows as `dataSources: [{name, evidence}]`.
It excludes these rows from `attributions`. Empty sources mean unknown, not that the project has no sources.
Only accept providers explicitly identified by the project. Do not infer them from its subject or author.
These relations are edited in the repository; the existing Sheets tabs do not sync them.

The predicate `parte_din` names a parent entry in `obiect`. It is not an attribution. The entry page shows it under the heading „Parte din”, in every `stare`. It does not feed the author filter or „Cu aceeași atribuire”, and it adds no organisation card. The page of the parent lists all its parts under „Fac parte din această intrare”.

### arii.csv

The geographic areas for `arii_acoperite`. An area ID does not imply a SIRUTA or NUTS code.

| Column | Meaning | Rule |
| --- | --- | --- |
| `id` | `<type>:<name>` (`tara:RO`, `judet:ilfov`, `localitate:iasi`). | Unique. |
| `eticheta_ro` | The label. | Required. |
| `tip` | The kind of area. | Code list `tip_arie`. |
| `parinte` | The area that contains it. | Area IDs. No cycle. |
| `cod_iso_3166_1` | The ISO country code. | Two capital letters, or empty. |

An entry applies in an area when one of its areas is that area, contains it or lies inside it.

### revizuire.csv (v2)

The review queue: concrete questions for the editor, and the editor's decisions. The package file holds R001–R066, which
describe the draft.1 manual proposal. The overlay has its own file; see [Integration overlay](#integration-overlay-integrare).

| Column | Meaning | Rule |
| --- | --- | --- |
| `id` | The item. `R` is the base queue, `C` an uncertainty or conflict of the classification run, `S` a semantic concern of the evaluation, `V` a vocabulary proposal, `D` a proposed data provider (`camp=surse_date`). D132–D146 share their number with the `propus` rows L132–L146 of `relatii.csv`; D147 and later have no relation row until an editor accepts them. | Unique. |
| `slug` | The entry. | A `slug` of `intrari.csv`. |
| `camp` | What the question is about. | A column of `intrari.csv`, or `clasificare` (the whole classification), or `vocabular`. |
| `valoare_originala` | The current value. | Text. |
| `propunere` | The proposal. In the overlay an open item starts with "Recomandare:". A recommendation is not a decision. | Text. |
| `motiv` | Why. In the overlay `integrare.py` appends the evidence after "Dovadă:". | Text. A `tehnic` item needs it. |
| `prioritate` | How urgent. | Code list `prioritate`. |
| `stare` | Where the item stands. | Code list `revizuire_stare`: `deschis` (open), `acceptat`, `respins`, `amanat` (deferred), `tehnic`. |
| `decizie_editor` | The editor's decision. | `acceptat` and `respins` need it. |

The state `tehnic` ("technically closed") closes an item that needs no editorial decision. Its premise does not apply to
the current value, it duplicates another item, or a fix resolved it. It needs a `motiv` and an empty `decizie_editor`.
The publication gate counts an item only when its state is `deschis` and its priority is `mare`.

### mapari-externe.csv

Proposed mappings of local concepts to EuroVoc. They are separate from the entry classifications.

| Column | Meaning | Rule |
| --- | --- | --- |
| `concept_local` | The local concept. | An ID of `concepte.csv`. |
| `vocabular` | The target vocabulary. | `EuroVoc`. For it, `uri_tinta` and the two labels must equal the official snapshot in `reference/eurovoc-response.json`. |
| `relatie` | The kind of match. | Code list `mapare_relatie`. Use `exactMatch` only for equal meaning; the current rows use `closeMatch`. |
| `uri_tinta`, `eticheta_tinta_ro`, `eticheta_tinta_en` | The target concept. | The pair `concept_local` and `uri_tinta` is unique. |
| `identificator_verificat_la` | The date the identifier was checked at the source. | Date. |
| `stare_mapare` | Has an editor accepted the match? | Code list `mapare_stare`. |
| `nota` | A note. | Text. |

### Settings, contract and history

| File | Holds | Edited by |
| --- | --- | --- |
| `setari.json` | `site`: the same keys as [site.json](#sitejson) (`issues`, `sheet`, `tabs`, `email`). `tabs.intrari` is the `gid` of the Sheet tab `v2-intrari`; it is `null` until that tab exists. `nota`: a note. Sections and link roles are not here. | a person |
| `schema.json` | The contract: `version`, the lifecycle codes, `keys`, `field_rules`, `headers`, and which files are authoritative, generated or historical. | a person, only when the model changes |
| `versiuni.json` | The version history. The last version must equal `schema.json` → `version`. | a person, for a new version |
| `manifest.json` | The draft.1 counts and the SHA-256 of every file in `source/` and `reference/`. | nobody |
| `catalogue.json` | A JSON export of the tables, for programs. Generated; never an editing source. | `validate.py --export` |
| `clasificare-input.csv` | The input of the classification experiment: the original text of the 122 entries, with no v2 classification. | nobody |
| `atribuiri-initiale.csv` | History: the draft.1 assignments, with `slug`, `camp`, `concept`, `baza`, `campuri_sursa`, `dovada`, `stare` and `data`. | nobody |
| `corespondente-v1.csv` | History: the crosswalk from the v1 domain, type and keyword terms to candidate concepts (`camp_original`, `termen_original`, `concepte_candidate`, `regula`, `nota`). It is not a replacement table. | nobody |
| `source/` | Exact copies of the top-level files of `data/` at the start of the migration. | nobody |
| `reference/` | The EuroVoc query and response, and the method sources. | nobody |
| `runs/` | The sealed classification run `2026-10-19-reasoned-evidence`. | nobody |

`validate.py` refuses a change to a file of `source/` or `reference/`, because the hashes in `manifest.json` no longer match.
It also refuses a second source for sections or link roles in `setari.json`.

### colectare-interzisa.csv

`data/taxonomy-v2/colectare-interzisa.csv` lists the sites that forbid automated access. No script requests a listed host.
A person edits the file. It belongs to the package, not to one root: every script reads this file, whatever `--data-dir` says.
`scripts/common.py` holds the constants (`FORBIDDEN_COLS`, `FORBIDDEN_PATH`, `FORBIDDEN_STATE`) and the one check, `forbidden(url)`.
The encoding, separator and quoting are those of the other CSV files.

| Column | Meaning |
| --- | --- |
| `gazda` | A host name in lower case, without scheme, path, port or `www.`. A row covers its subdomains: `harta-firmelor.ro` also covers `api.harta-firmelor.ro`. The match is by whole labels, so `notharta-firmelor.ro` does not match. A leading `www.` on the requested host is ignored. Required and unique. |
| `motiv` | One sentence in Romanian: why the site is on the list. Required. The scripts print it. |
| `dovada` | A URL or a short quote that shows the restriction. |
| `data` | `YYYY-MM-DD`: when the restriction was seen. Required. |
| `nota` | Optional. For example, which related hosts the row covers. |

`validate.py` checks the file: the header, a valid host in `gazda` (not `www.`), a non-empty `motiv`, a valid `data`, and no duplicate host.
An absent file is an error, because an absent list leaves every site open. A row without `dovada` is a warning. A row whose host is the `url` host of no entry
is a warning too: the row may be stale. A script that cannot read the file (a header without `gazda` or `motiv`) stops. An empty or absent file lists nothing.

**What a script does with a listed host.** It makes no request: no page, image, icon, feed, sitemap, screenshot or browser render, and no request for a redirect target.
`--force` does not change this. The skipped result has the state `colectare-interzisa` and carries the `motiv` of the row. It is never an error, never a failed attempt, never `offline` or `necunoscut`.

| Script | Behaviour |
| --- | --- |
| `profile.py` | In every mode (`--force`, `--extra`, `--opr` and the browser pass included) a listed entry is left out. One line per entry goes to the error output. The stored row of `profil.csv` stays as it is. The profile never gets a result because of the list. Link favicons skip a listed host. A redirect to a listed host stops (an httpx request hook for each hop; in the browser, a route handler and a resolver rule, see below); the entry keeps its row. |
| `review.py` | A listed entry gets no download and no model request. Its stored answer, suggestions and labels stay. A redirect to a listed host skips the entry in the same way. |
| `collect_docs.py` | A listed entry gets the record state `colectare-interzisa` with `motiv` and no pages, and an earlier record of it stays as it is (no `ultima_incercare`). A page whose redirect led to a listed host has the page state `colectare-interzisa` and keeps its earlier copy. The request budget does not count a listed address, and the request log gets no row for it. |
| `inventory.py` | A source on a listed host is not requested, `--force`, `--force-url` and `--probe` included. The run prints `colectare-interzisa: not requested: URL (motiv)`; `report['interzise']` lists the addresses. A body that the inventory retained earlier stays the evidence. A copy saved by the owner stays valid and `--check` still verifies it. The request log gets no row; `--probe` writes no cache file for it. |
| `render_pages.py` | A listed URL is dropped before the browser starts. A request to a listed host that a navigation, a script or a link starts is aborted, and a redirect to it fails inside the browser. The render record then has `stare` `colectare-interzisa`, `motiv` and `gazda_interzisa`. |
| `search.py`, `sheets.py`, `form.py` | They request search and Google APIs only, never a project site. The list does not apply. |

**Browsers.** A Playwright route handler does not see the redirect hop of a request that it let through. Measured with Chromium on loopback (2026-10-26): the local server
received the request for the listed name. So `profile.py`, `review.py` and `render_pages.py` start Chromium with `common.browser_args()`, a `--host-resolver-rules` argument
that maps every listed host and its subdomains to `~NOTFOUND`. The browser then cannot resolve them, and Playwright reports the hop as a failed navigation request
(`common.note_failed_request`). The route handler stays as a second layer for the first request and for scripts. A browser behind a proxy resolves nothing itself and would ignore the rule;
the scripts start it without a proxy.

When the owner adds a row, the owner saves the pages by hand and imports them with `--import-saved` (see [Pages saved by the owner](#documentation-evidence-observatiidocumentare)).

### Integration overlay: integrare/

`data/taxonomy-v2/integrare/` is an overlay. It holds the classification of the sealed run `2026-10-19-reasoned-evidence`,
with three corrections from the evaluation. Its `pachet.json` names the files it owns (`local_files`) and takes the rest
(vocabulary, code lists, areas, relations, `observatii/`, `source/`) from its `base`, the package. The status is the
same as the package: every classification is a proposal.

| File | Written by | Holds |
| --- | --- | --- |
| `pachet.json` | `integrare.py --write` | `purpose`, `base`, `local_files`, `headers` (the columns of the overlay's own tables), `source_run` (the run and the hashes of its files), `notes` and `counts`. |
| `intrari.csv` | `integrare.py --write` | The columns of the package `intrari.csv`. The classification comes from the sealed responses and from `modificari.csv`. The text, links, contact, `stare` and `nota` come from `source/`, by `sursa_fisier` and `sursa_rand`. |
| `revizuire.csv` | `integrare.py --write` | The columns of the package `revizuire.csv`. The base queue R, reconciled with `reconciliere.csv`, and the items C, S and V. |
| `rezultate.csv` | `integrare.py --write` | One row for each entry; see below. |
| `propuneri-vocabular.csv` | `integrare.py --write` | The proposed concepts and areas; see below. |
| `modificari.csv` | a person | The change log; see below. |
| `fise-date.csv` | a person | The data-set cards; see `fise-date.csv` below. |
| `intrebari.csv` | a person | The example questions of Baby INA; see `intrebari.csv` below. |
| `reconciliere.csv` | a person | The reconciliation of the review queue; see below. |
| `catalogue.json` | `validate.py --root … --export` | The JSON export of the overlay. |

`integrare.py` rebuilds `intrari.csv`, `revizuire.csv`, `rezultate.csv`, `propuneri-vocabular.csv` and `pachet.json` from the
run and the two hand-edited files. CI runs it without `--write` and fails when `integrare/` differs from a fresh assembly.
A hand edit of `intrari.csv` or `revizuire.csv` therefore fails that check; a correction goes into `modificari.csv`.
The brief `docs/briefs/v2-migration-completion.md` (slice F) plans a step that detaches the overlay from the run before the
owner edits it. That step does not exist yet.

**rezultate.csv**

| Column | Meaning |
| --- | --- |
| `slug` | The entry. |
| `rezultat` | The status of the sealed answer: `classified`, `partial` or `insufficient_evidence`. An entry with `insufficient_evidence` has no classification and the state `de-revizuit`. |
| `raspuns` | The path of the sealed answer under `runs/<run>/`. |
| `sha256` | The hash of that answer. |
| `incertitudini`, `conflicte` | The number of uncertainties and conflicts in the answer. |
| `modificari` | The IDs of `modificari.csv` that changed this entry, `\|`-separated. |

**modificari.csv.** An append-only log of the corrections that a person made. Add rows. Do not rewrite a row.

| Column | Meaning |
| --- | --- |
| `id` | `M001`, … |
| `data` | The date of the change. |
| `slug`, `camp` | The entry and the column. The column must not be a preserved text column, `slug`, `sursa_fisier` or `sursa_rand`. |
| `tip` | `valoare` when the value changes. `dovada` when the value stays and only the evidence changes. `dovada` needs `inainte` equal to `dupa`; `valoare` needs them to differ. |
| `inainte`, `dupa` | The value before and after. `inainte` must equal the value in the assembled `intrari.csv`. |
| `motiv` | Why. |
| `dovada` | A quote and its locator. `integrare.py` checks that the quote is in its source. |

**reconciliere.csv.** It compares each review item with the current `intrari.csv`. `integrare.py` applies it when it assembles
`revizuire.csv`. The base queue stays unchanged, and no classification changes. Every R item has a row. A C, S or V item can have one.

| Column | Meaning |
| --- | --- |
| `id` | The review item: `R…`, `C…`, `S…` or `V…`. |
| `rezultat` | `pastrat` (the text stays), `rescris` (the field, current value, recommendation and reason are written again) or `tehnic` (the state becomes `tehnic`). |
| `camp` | A column of `intrari.csv`, `clasificare` or `vocabular`. |
| `valoare_originala` | The current value in `integrare/intrari.csv`. |
| `propunere` | The recommendation. An open item starts with "Recomandare:" and names a value or an action. |
| `motiv` | Why. `integrare.py` appends the evidence after "Dovadă:". |
| `dovada` | Evidence tokens separated by `\|`. `rescris` and `tehnic` need at least one. `pastrat` has none. |

An evidence token is `file.csv:key:column` (`clasificare-input.csv:efor:oras_original`, `integrare/intrari.csv:crpe:arii_acoperite`)
or `runs/<run>/responses/<slug>.json:key` (also `key[field=value]`). `integrare.py` refuses a token that does not resolve.

**propuneri-vocabular.csv.** Concepts and areas that the run or the evaluation proposes. None is in `concepte.csv` or
`arii.csv`, and none is assigned to an entry. `integrare.py` refuses an `id` that already exists there.

| Column | Meaning |
| --- | --- |
| `id` | The proposed ID (`format:calendar`, `tara:republica-moldova`). |
| `tip` | `concept` or `arie`. |
| `schema` | The concept scheme, or the area type. |
| `eticheta_ro`, `eticheta_en`, `definitie_ro` | The proposed labels and definition. |
| `mai_larg` | The broader existing IDs, `\|`-separated. |
| `slug` | The entries that need the term, `\|`-separated. |
| `motiv`, `dovada` | Why, and the evidence. |
| `stare` | `propus`. |

Each (entry, proposed term) pair has one review item `V…`. The model run does not decide: the owner chooses whether to add a
proposal to the vocabulary.

### Observations: observatii/

The generated files of the profiler, the search and the model review, for a v2 root. They are the v2 copies of the v1 files in
`data/`. A package root and the overlay on top of it share one folder, `data/taxonomy-v2/observatii/`, because the overlay does
not list it in `local_files`. `profile.py`, `search.py` and `review.py` with `--data-dir` read and write only this folder (and
the images in `site/img/`, named by slug). They never write `intrari.csv`. `validate.py` and `build.py` read it.

| File | Columns | Written by |
| --- | --- | --- |
| `profil.csv` | `PROFIL_COLS`; see [profil.csv](#profilcsv) | `profile.py`; `search.py` for `mentions`, `mention_hosts`, `search_social` |
| `mentiuni.csv` | `MENTIUNI_COLS`; see [mentiuni.csv](#mentiunicsv). A person sets `editor`. | `search.py` |
| `mentiuni_etichete.csv` | `ETICHETE_COLS`; see [mentiuni_etichete.csv](#mentiuni_etichetecsv). It does not exist until the first v2 review run. | `review.py` |
| `review/raw.jsonl` | One JSON object for each reviewed entry; see below. | `review.py` |
| `review/sugestii.csv` | `slug`, `camp`, `actual`, `propus`, `motiv`, `sursa`, `incredere` | `review.py` |
| `review/propuneri-vocabular.csv` | `slug`, `schema`, `eticheta_ro`, `definitie_ro`, `motiv`, `dovada` | `review.py` |

`review/` is ignored by the repository. A v2 header must equal the header of the matching snapshot in `source/`.
Rows for a slug that left the catalogue stay in the files, and they do not create an entry.

- `sugestii.csv`. One row for each suggested change. `camp` is a v2 column (`subiecte`, `teme`, `scopuri`, `functionalitati`,
  `formate`, `tehnologii`, `institutii_vizate`, `subiect_principal`, …), `relatii` (an attribution) or `linkuri`. `propus` lists
  the proposed IDs. `sursa` holds the URL and the quote that back a technology or a typed role. The v1 file has no `sursa`.
  A person accepts a suggestion by hand. The script never writes `intrari.csv` and never sets a classification to `acceptat`.
- `propuneri-vocabular.csv` (review). A term that no ID covers. It never becomes an ID by itself.
- `raw.jsonl`. Keys: `slug`, `model`, `cost`, `cache_read`, `mentiuni_map` (the id of each result sent → its URL), `inputs`,
  `review` (the model's answer) and, on v2, `respinse` (claims that the script dropped). A failed request has `slug`, `eroare` and
  `cost` only. `inputs` holds five hashes: `entry` (the text sent), `urls` (the set of result URLs sent), `vocabulary`, `prompt`
  (instructions and answer schema) and `model`. An entry is due again when one hash changes. The file stays local, so a fresh
  checkout treats every entry as due.
- A v2 answer keeps a technology or a typed role only with a source: a URL that was supplied, and a quote of at least 12
  characters that the supplied text contains.

### form-v2.json

The answer map of the planned v2 proposal Form. `form.py --data-dir <v2 root>` plans the v2 questions from the vocabulary,
offline. This file turns the label of an answer into an ID, so that a renamed label never changes what an old response means.

| Key | Meaning |
| --- | --- |
| `version` | An integer. `form.py --write-map` raises it by one when it adds a title or a label. |
| `titles` | The 13 question titles, in Form order. Once the v2 Form is live, they are the column names of `propuneri`. `--import` needs them in the export. |
| `answers` | For each choice question (`Ce propui?`, `Subiecte`, `Formate`, `Acoperire`): label → ID. |
| `kind_section` | For each entity kind, the site section it belongs to (`proiect`, `organizatie` or `resursa`). |

A label is never removed from `answers`. `--write-map` refuses to give a label another ID. `--check` exits 1 when the map
lacks a label of the plan. `--import FILE.csv` reads an export of the tab `propuneri` and writes `intrari.csv` rows: IDs from
this map, `clasificare_stare` `propus`, `incredere` `mica`. An unknown label is reported and left out. A response with no
subject or several subjects gets `de-revizuit` and empty `subiect_principal` and `subiecte`; the ticked IDs go to
`nota_clasificare`. The proposer's e-mail is not copied. A person copies the rows into `intrari.csv`. `--apply` and `--save`
refuse a v2 root.

## data.json of the v2 model

`build.py --data-dir <v2 root> --site-dir <folder> --allow-draft` writes a `data.json` with `schemaVersion` 2 for
`site/app.js`. It keeps the v1 fields whose meaning is unchanged (text, links, profile, status, score, images)
and replaces the v1 classification:

- `kind` is `sectiune_url`; `entityType` is `tip_entitate`; `row` is the entry's record in `intrari.csv`.
- `sheet` is `{tab, row}`. While `tabs.intrari` in `setari.json` is `null`, it holds the v1 tab and the v1 row.
- `primarySubject` (an ID or null), `subjects`, `topics`, `purposes`, `capabilities`, `formats`, `technologies`,
  `institutions`, `organisationTypes`: concept IDs. `maturity` is one ID or null, never an array.
- `coverageLevel` and `areas`: the coverage code and area IDs.
- `dataDetail`, `dataDetailEvidence`: geographic data detail and its evidence URL.
- `dataRelation`: the code of `relatie_date`, or an empty string when the entry is not assessed. `vocabulary.dataRelations` lists the codes
  with their labels, in list order: `[{key, label, labelEn}]`. The detail of the four codes stays here and in `intrari.csv`.
  `vocabulary.dataGroups` lists the two public groups: `[{key, label, codes}]`, from `common.DATA_GROUPS`. `cu-date` ("Lucrează cu date") has the codes
  `date-publice`, `date-proprii` and `calcul`. `fara-date` ("Fără date") has `fara-date` and the empty string. The explorer facet `dat` reads the groups
  from here and keeps no list of codes.
- `dataSources`: `{name, evidence}` for each accepted data provider or publication.
- `datasets`: the accepted data-set cards of the entry, in `id` order; `[]` when the entry has none. Each item: `id`, `set`, `provider` (`{id, name, anchor}`; `name` from `furnizori.csv`, `anchor` `f-<furnizor>` for the link to `date/furnizori/`; the own data of the entry (`autor`) has the name „autorul intrării” and an empty `anchor`), `record`, `grain` (`{code, label}` or null), `period` (an empty string means undeclared), `access` (`[{code, label, url}]`), `identifiers` (`[{code, codeLabel, role, roleLabel}]`; a `local` identifier has `namespace` and an empty role), `keyVariables` (`[{id, label}]` for a group, `[{source, path, label}]` for a field), `methodNote`, `evidence` (a list of URLs), `basis`, `basisLabel`, `checked`. The column `nota` and every `propus` row stay out. Labels come from `valori.csv`, so that every page reads the same words.
- `attributions`: `{name, org, role, accepted}`. `role` is the relation predicate; an unconfirmed role shows neutrally.
- `legacy`: the original `domeniu`, `tips`, `keywords`, `fel`, `acoperire` and `oras`, only for old bookmarks.
- Top level: `draft` (true while any classification is not accepted), `vocabulary` (the used concepts with labels,
  alternative labels, definitions and broader IDs; the used areas; the scheme, section, entity-type, coverage and
  predicate labels; the subject order) and `legacyTaxonomy`.

The v2 `score` replaces the keyword term of documentation with one yes/no signal: a primary subject exists.
Notes, source rows, confidence, review items and model evidence never reach `data.json`.

A build without `--allow-draft` applies the publication gate first (see below), so it refuses today's data.

**The publication gate.** `validate.py --data-dir <v2 root> --publication` adds two rules to the package checks. Every entry
must have `clasificare_stare` `acceptat` or `ascuns`. No review item may be `deschis` with priority `mare`. Items in the states `tehnic`
and `amanat` do not count, and neither do the items of a hidden entry. `build.py` without `--allow-draft` applies the same rule. `validate.py` applies it only with `--publication`. The gate passes
only after the owner accepts the classifications.

**Hidden entries.** An entry with `clasificare_stare` `ascuns` stays in `intrari.csv`, `relatii.csv`, the Sheet and `observatii/`.
`common.public_catalogue()` leaves it out, and `build.py` reads only that list. So the entry is absent from `data.json`, the entry
pages, the archives, `feed.xml`, `llms.txt`, the vocabulary counts and the inventory pages (`--with-inventory`), and the ids of the other
entries stay contiguous. The Sheet links of the other entries do not move: `row` keeps the entry's record in the table. A relation from
another entry to a hidden entry shows its name but no link. A hidden entry is not a draft: `draft` ignores it. The profiler writes
its images to `site/img/`, which the public site would serve, so remove the images of a hidden entry (`profile.py --force --only <slug>` makes them again).

## summary.json (`site/summary.json`)

`build.py` writes it for a v2 root, after `data.json` (function `summary`). It is a small export for another site: gov2.ro reads it for the counters, the subject links and the newest analyses. It holds counts and text as the catalogue gives it. Contract `schema` 1; the dashboard brief is in `docs/briefs/2026-12-06-summary-json.md`.

| Key | Content |
|---|---|
| `schema` | `1`. |
| `generated_at` | The time of the build, ISO 8601 UTC (`2026-12-05T16:08:00Z`). |
| `checked` | The newest `checked` date of the entries (same value as `data.json`). |
| `site` | `https://civtech.gov2.ro/`. |
| `total` | The number of entries in `data.json`. |
| `kinds` | The four sections: `key`, `label`, `n`, `url` (the archive page). |
| `status` | `key`, `label`, `n` for each status, the largest first. The labels repeat `STATUS` of `app.js`. |
| `subjects` | The 13 subjects, the largest first: `key` (the id without `subiect:`), `label`, `n`, `url`. `n` counts the entries of all sections that `app.js` finds for the facet `subj` (the subjects of the entry, plus the roots of its topics). `url` is `?subj=subiect%3A<key>`; the facet takes the full id, so `?subj=<key>` alone finds nothing. `app.js` shows that filter on the tab `proiect`, so the list there can be shorter than `n`. |
| `topics` | The 12 largest topics, same shape, `url` `?topic=subiect%3A<key>`. `n` counts an entry that has the topic or a narrower one. |
| `providers` | The 10 largest data providers: `key`, `label` (short name), `n` entries. A source name that an accepted row of `furnizori.csv` maps counts for that provider; another name counts under its own name. An entry counts once for a provider. |
| `api`, `mcp` | `slug`, `name`, `url` of each entry with a link of the role `api` (`mcp`) or the format `format:api` (the technology `tehnologie:mcp`). |
| `code` | `with_link`: the entries with a source code link. |
| `newest` | The 8 newest live entries (not `offline`, not `arhivat`) of all sections: `slug`, `kind`, `name`, `tagline`, `added`, `url`, `icon` (an address, or `null`). |
| `analyses` | The 8 newest live entries of the section `publicatie`: `slug`, `name`, `tagline`, `added`, `url`. |

`added` is the date of the first commit that showed the entry (`added_dates()`, the same value as the feed). Without the full git history it falls back to `since`, the first trace on the web. The file has no date of the publication itself.

## Keeping this file complete

Every column of `PROIECTE_COLS`, `ORGS_COLS`, `PROFIL_COLS`, `MENTIUNI_COLS` and `ETICHETE_COLS`, and every header of
`schema.json` and `pachet.json`, must appear in this file as a name between backticks. `scripts/test_docs.py` checks it in CI. The same check by hand,
from the repository root, prints the missing names, or `none`:

```sh
python3 - <<'EOF'
import json, sys
sys.path.insert(0, "scripts")
import common
text = open("docs/DATA-SCHEMA.md", encoding="utf-8").read()
lists = {n: getattr(common, n) for n in ("PROIECTE_COLS", "ORGS_COLS", "PROFIL_COLS", "MENTIUNI_COLS", "ETICHETE_COLS")}
for path in ("data/taxonomy-v2/schema.json", "data/taxonomy-v2/integrare/pachet.json"):
    for table, cols in json.load(open(path, encoding="utf-8"))["headers"].items():
        lists[f"{path.split('/')[-1]}: {table}"] = cols
for name, cols in lists.items():
    print(name, [c for c in cols if f"`{c}`" not in text] or "none")
EOF
```


### Documentation evidence (`observatii/documentare/`)

`scripts/collect_docs.py` collects methodology, about and `llms.txt` pages without a paid service.
The collector does not change editorial tables or public fields.
Without `--only`, it collects the entries that are in scope of the variable inventory and skips the others (see "Scope of the variable inventory"); `--only` collects any entry and prints a note for one that is out of scope.

- `index.json`: generated collection records, keyed by entry slug. Each page keeps its requested URL, final URL, HTTP status,
  fetch time, document kind, project/shared-host scope, collection state, text hash and snapshot path.
- `rezumat.csv`: generated summary. Columns: `slug`, `url`, `stare_colectare`, `pagini_colectate`, `metodologie`, `despre`,
  `llms`, `completitudine_inventar`. These are collection results, not accepted project classifications.
- `pagini/*.json`: downloaded text, headings, links, input candidates and table candidates. These files stay local and are gitignored.
  A snapshot is keyed by URL and text hash. Raw text has a 60,000-character limit; `truncated` records that limit.
- `pilot-inventare.json`: five editorial draft inventories. Each field records its role, proposed or explicit type, optional unit,
  source URL, snapshot hash and character interval. Every profile is partial and needs review.
  Checked dataset examples can also carry JSON pointers, metadata dimensions, upstream providers and separate endpoint probe results.
  This file is a pilot, not an authoritative schema or a public-build input.

`documentatie-gasita` means that the collector found a candidate first-party page or section. It does not prove completeness.
`documentatie-neconfirmata` means that this bounded pass found no usable project-specific documentation.
HTTP errors, network errors, HTML at a `llms.txt` address and homepage copies remain separate page states.
A link with letters outside ASCII (`/descarcă-datele`) goes on the wire percent-encoded as UTF-8 and its host through IDNA (`collect_docs.wire_url`, used by the collector and by `inventory.py`).
The page record, the cache key and the request log keep the address as the page wrote it. Before this rule (until 2026-10-27) such a link was an `eroare-retea` ("'ascii' codec can't encode character").
Shared-host documentation is retained with `scope=gazda-comuna`. It does not become project-specific evidence automatically.

**Pages saved by the owner.** A site can answer every automated request with a security checkpoint and forbid automated extraction in its terms.
The owner can still open a page in their own browser and save it. `collect_docs.py --import-saved SLUG URL FILE --saved-at 2026-10-25T20:39:00+02:00 [--note TEXT]`
keeps such a file as a documentation page. It makes no request. The time needs a UTC offset and cannot be in the future. The file must be UTF-8 text of at most 2,000,000 bytes.
The page is read like a collected page (kind from the address, scope from the catalogue address, text, links). It has these keys, and nothing else says who made it:

- `origine`: `copie-salvata-de-proprietar`. A fetched page has no `origine`. The tools never write this value for a fetched page, and never label a saved page as fetched.
- `salvat_la`: the time as the owner gave it. `fetched_at` is the same instant in UTC and is the retrieval time. `http_status` is null.
- `nume_fisier` (the name of the file, without its directory), `sha256_fisier` (the SHA-256 of the file's bytes) and `nota_copie` (the optional note).
- `sha256` is the hash of the extracted text, as for every page. A plain-text file loses its outer spaces in the text, so `sha256_fisier` and `sha256` can differ.

A saved page replaces a page with the same address that failed, or an older saved page. It never replaces a page that was fetched and collected (an error).
A later run of the collector does not request an address that holds a saved page: the page stays as it is and gets no `ultima_incercare`.
The other addresses of the same entry follow the ordinary rules, so a run with `--force` requests them, unless the host is in [colectare-interzisa.csv](#colectare-interzisacsv):
a listed host is never requested. Add a site that forbids automated access to that list before the first run.
`inventory.py --check` verifies a saved page: its keys are consistent, and the retained text has the recorded `sha256`. A text that is absent from the checkout is listed as unavailable and is never counted as verified.
The owner keeps the file; the import command can run again from it, and its hash identifies the copy.

The collector strips scripts and does not run JavaScript. Input and table candidates are not verified variable definitions.
A declared API route is not a checked working endpoint. Keep API checks and their outcomes separate.
After a new checkout, use `--force` to retrieve the local snapshots needed to review the evidence intervals.


### Variable inventory drafts (`observatii/inventare/`)

`scripts/inventory.py` reads the cached first-party documentation. It follows up to three explicit schema/data links per entry.
It accepts OpenAPI, JSON Schema, CSV and JSON. It excludes configuration files and unrelated hosts.
An explicitly linked GitHub blob can resolve to its raw file. Verified metadata links from the editorial pilot remain reusable seeds.
The collector's optional `--follow-data-links` also discovers edition and data pages. Its page limit still applies.

All files below are generated review material. Only the explicit preview build reads them. No editorial table changes automatically.

- `proiecte.json`: one draft per catalogue entry. `scop`, `permite` and `formate_catalogate` reuse the existing catalogue.
  `intrari_utilizator` holds HTML control candidates. `surse_structurate` references source IDs, and `lacune` records gaps.
  Profiles remain `propunere`; completeness is only `partial` or `neconfirmat`.
- `seturi-date.json`: structured source records, keyed by a URL-derived ID. Each records HTTP status, retrieval time, body hash,
  immutable snapshot path, parser format and field records. Shared schema fields keep all their operation bindings.
  `final_url` is the address after redirects. A signed Google export address (`*.googleusercontent.com/export/…`) keeps its host, file ID and query;
  `inventory.public_url` replaces its token and Google account segments with `…`. The local cache keeps the full address.
- `campuri.csv`: `proiecte`, `sursa_id`, `url`, `format`, `rol`, `nume`, `cale`, `tip_declarat`, `tipuri_observate`,
  `tip_semantic`, `unitate`, `descriere`, `operatii`, `pointer_dovada`, `stare_tip`.
- `intrari-utilizator.csv`: `slug`, `nume`, `tip_control_html`, `descriere`, `url_dovada`, `pointer_snapshot`, `stare_tip`.
- `rezumat.csv`: `slug`, `stare`, `completitudine`, `controale_utilizator`, `surse_structurate`, `campuri_din_surse`.
- `descoperiri.json`: the discovery registry. One record per project and source URL (see below).
- `jurnal-cereri.csv`: the request log of named collection batches (see below).
- `adaugari/*.json`: specification files for explicitly identified sources (see below). `randare/*.json`: compact manifests of browser renders of single pages (see below). `capturi/<sha256>.json`: the original captures; ignored by Git, local only (see below).
- `campuri-editor.csv`: a hand-edited file. An editor adds there a field that the readers missed (see "Fields added by an editor").
- `surse/*.json`: local HTTP response bodies and cached failures; gitignored. Immutable versions include the body hash in their name.
  A failed response never replaces a cached good body.

**Discovery registry (`descoperiri.json`).** The registry records which structured source belongs to which project, and why.
It is separate from the per-run file limit. A smaller limit never deletes a discovery. Keys of each record:

- `proiect`, `url`, `sursa_id`: the project slug, the source URL and its ID (`sursa_id` is the first 20 hex digits of the SHA-256 of the URL).
- `stare`: `activ` (the project uses the source; its profile lists the ID), `descoperit` (found in the documentation, not admitted
  because the limit was reached) or `retras` (retired on purpose, with a reason).
- `metoda`: `link-in-documentatie`, `url-in-text`, `dovada-pilot`, `adaugat-explicit`, `repo-la-revizie` or `membru-anterior`.
  `membru-anterior` marks a membership that existed before the registry; its locator may be unknown.
- `parinte`: the page or repository where the source was found, or `null`.
- `dovada`: the locator of the discovery, or `null`. Keys: `url` (the parent page), `sha256` (hash of its text), `snapshot`
  (its local snapshot, relative to `observatii/`), `pointer` (`/links/N` is the Nth link of the page; `/text` with `interval`
  `[start, end]` is a character span of the page text) and `revizie` (for a repository path).
- `locator_stare`: `cunoscut` or `necunoscut`. An unavailable original locator stays `necunoscut`; the script never invents one.
  Later documentation can complete it (history event `locator-completat`).
- `link_original`, `descoperit_la` (retrieval time of the parent page, or `null`), `prioritate` (lower first), `nota` (optional).
- `persoane`: `true`, or absent. The mark of a source whose body holds records about natural persons (see "Sources with persons"). No other value is allowed.
- `max_octeti`: an integer, or absent. The size exception of the source (see "Specification files"). Without it the limit is 2,000,000 bytes.
- `dovezi_suplimentare`: optional list of further locators, each with `rol`. For a dataset-metadata source, `ruta-metadate-set` locates the
  documented route and `utilizare-in-proiect` locates the sentence in a project's own page that names the dataset code.
  A locator made by `--add-sources-file` also holds `fragment`, the exact text at `interval`. `inventory.py --check` verifies the page hash,
  the interval or link index, and the fragment whenever the documentation snapshot is present.
- `retras`: `null`, or `motiv` (required), `la` and `stare_anterioara`. `istoric`: events `admis`, `adaugat`, `retras`, `reactivat`,
  `locator-completat`, `marcat-persoane` and `nota-inlocuita`, each with a time.

Rules. A project's profile lists exactly its `activ` records. Discovery admits new sources only until a project has `--max-files`
members (default 3); it never removes a member. A retired source stays in the registry and in `seturi-date.json`.
Discovery never reactivates it. A temporary HTTP 401, 404 or timeout retires nothing. `--retire SLUG URL --reason TEXT` retires;
`--add-source SLUG URL --method M --parent URL --note TEXT` adds an explicitly identified source.
`--add-sources-file FILE` adds many: a JSON list of `{proiect, url, metoda, parinte, nota, locate: {pagina, text}, dovezi: [{pagina, text, rol, proiect?}], persoane?}`.
`persoane` is `true` or absent; `--persons` gives the same mark to the source of `--add-source` or `--import-saved`.
Each `text` must occur in the collected page; otherwise the run stops before it writes anything. A project named by an addition or
a retirement counts as selected. `--force-url URL` fetches one source again without refreshing the others.

**Incremental runs.** `inventory.py` reads the tracked state before it reconstructs candidates. `--only` selects projects.
A run changes only the selected projects and the sources that they use. Every other profile, source reference and field record
stays as it is; only the derived `campuri_din_surse` follows a shared source. An entry that has no tracked profile counts as selected.
Without `--only`, a run covers the entries that are in scope of the variable inventory and leaves the others as they are (see "Scope of the variable inventory").

| Situation | Result |
| --- | --- |
| Request fails, source had field evidence | The record keeps its fields, hash and snapshot. `ultima_incercare` (`la`, `stare`, `http_status`, `eroare`) records the attempt. |
| The new body does not parse | Same as a failed request. |
| The new body parses and differs | The new fields replace the old. `versiuni_anterioare` lists the earlier `sha256`, `fetched_at` and `snapshot`. |
| A fresh success | `ultima_incercare` disappears. |
| Offline or request limit, cached body absent, source tracked | The tracked record stays. The run lists it (`no local body` or `not inspected`). |
| Offline, cached body absent, source never tracked | State `necolectat`, no fields. |
| A documentation snapshot is absent for a selected project | Its previous HTML control candidates stay, with a warning. |
| Tracked file unreadable, unknown slug, invalid proposed state | The run stops before it writes anything. |

`ultima_incercare` is the only mark of stale evidence. The explorer shows `fetched_at` as "consultat la" (consulted on), never as "verified".
When `ultima_incercare` exists the preview adds `refreshFailed` (`date`, `status`, `state`) to the source and `stale` to the inventory
summary, and the interface says that the information can be old.

The run builds all six generated files in memory, validates the state (unique IDs, references, registry and profile agreement,
no field evidence lost, previous versions retained), parses each proposed file, and then replaces the files. A failure leaves every
tracked file unchanged. A replay from identical caches gives identical bytes (`--offline` twice). `--dry-run` writes nothing.

**Request log (`jurnal-cereri.csv`).** `--lot NAME` turns on the log for a batch. Columns: `lot`, `la`, `metoda`, `url`, `stare`,
`http_status`, `octeti`, `cache` (`da` for reuse of a body already in the process, `nu` for a direct request), `scop`. It holds no headers
or credentials. `--budget N` limits the direct requests of the lot across runs; `--max-requests N` limits one run. A request over the
limit is not made; the source stays uninspected and appears in the run output. The fetcher does not retry. Binary bodies (`PK` zip or
spreadsheet, PDF, gzip, bodies with NUL bytes) get the state `format-binar` and no decoded text.

**Evidence check.** `inventory.py --check` makes no request and writes nothing. It prints four separate numbers: evidence errors
(a changed body, a wrong hash, an invalid pointer, a broken reference), bodies hash-verified, bodies unavailable on this checkout
(not verified, never counted as verified), and sources whose last refresh failed. Only errors fail the check;
`--strict-snapshots` also fails on unavailable bodies. When the registry holds copies that the owner saved, a second line counts them apart (see "Pages saved by the owner").
When the registry marks sources with persons, a line counts them and the bodies that the check searched for values (see "Sources with persons").

**Dataset facts of INS TEMPO metadata (`set_date`, `catalog`).** A source of format `metadate-ins` (a response of the ins.gov2.ro
route `/api/datasets/{matrix_code}`) keeps its dimension fields (role `dimensiune`) and adds one `set_date` record. Each fact holds
`valoare`, `pointer` (into the retained body) and `baza`:

- `declarat-in-metadate`: present in the response. `cod`, `denumire` (`ro`, `en`), `actualizat`, `categorie`, `definitie_indicator`,
  `metodologie`, `observatii` (the source note, verbatim), `randuri`, and the unit options of the unit dimension.
  Markup in a free text is removed (`transformare: marcaj-eliminat`); its links stay in `legaturi`.
- `calculat-de-api`: derived by the API's own profiler, not declared by INS. `perioada` (`an_min`, `an_max`, `granularitate`),
  `niveluri_geografice`, `arhetip`.
- `observat-in-optiuni`: counted from the dimension options in the body. `niveluri_in_optiuni`, `ani_in_optiuni`.

An indicator, a dimension and a dimension value are different things. The dataset has one indicator, described by `definitie_indicator`.
`dimensiuni` lists the dimensions (`nume`, `eticheta`, `tip`, `cod_dimensiune`, declared and returned option counts, `pointer`).
Dimension values appear only as `exemple_coduri` (at most five per dimension): `cod` is the source code (`sdmx_value`), `eticheta` the display
label, `id_sursa` the source identifier, `pointer` the option. `trunchiat` says that more options exist. A value is never a variable.
`unitati` lists the declared unit options. A unit option that the API did not type has `tip_unitate: null`. The dataset has no field `unitate`
unless the response declares one. `licenta` is `null` with `licenta_motiv` when the response has no licence member. The record names no
publisher and no original producer; the note in `observatii` may name the producer, and a reviewer reads it. The API host is the source URL.
`diviziuni` lists the split variants of the dataset. `inventory.py --check` recomputes `set_date` from the retained body and compares.

A source of format `lista-ins` (a dataset listing response with an integer `total` and cards that hold `matrix_code`) keeps its observed
fields and a `catalog` record: `total`, `carduri_in_esantion`, `complet` (always `false` when cards are fewer than `total`) and up to five cards.
A sample of the listing says nothing about datasets that it does not contain, and a one-card sample does not verify pagination.

Other parser rules added with the INS pass:
- A JSON document with an `openapi` or `swagger` member is an API contract only when the member holds a version number.
  A member that holds a URL marks a data index; it is parsed as sampled JSON.

**Shapes of JSON data (the plain `json` reader, `lista-ins` and `json-esantion`; `observed_fields` in `inventory.py`).** The walk reads 25 elements of an array, 25 members of a
keyed collection, seven levels and 2,000 fields. A shape is a fact of the document, never a value, and it becomes a field.

| Shape | Field |
| --- | --- |
| **Keyed collection.** The rule is the function `inventory_literals.keyed_collection`; the reader of page scripts (`js-literale`) uses it too, and no reader has its own copy. An object is a keyed collection when it has 100 members or more; or 2 members or more whose keys are all years (`^(19\|20)[0-9]{2}$`) and whose values are of one kind; or 12 to 99 members whose values are of one kind (objects, arrays, strings or numbers; a null is no kind) and whose keys are not all identifiers (`^[a-z][A-Za-z0-9_]*$`: a lowercase letter, then letters, digits and underscores). A record of 12 members or more with values of two kinds stays a record, and so does a record of 12 to 99 members whose keys are all identifiers (an address with 12 text members, a record of counters). | The path `…{*}` with `rol` `colectie-cu-chei` and `numar_chei`. The first 25 values are read under `{*}`. Its keys (county names, codes, numbers, dates, years) never become field names. `limita_atinsa` is true when the collection has more than 25 members. |
| **Rows without names.** An array whose elements (the first 25) are all lists of one width, from 2 to 12 cells, and hold scalars only (`POSITIONAL_WIDTH`, the limit of `js-literale`). | One field for each position: `p[][0]`, `p[][1]`, … Its `pointer` is the cell in the first row. The position is a fact; what it means is for a person to say, with a declared name. A row of 13 cells, rows of two widths, a row that holds a list and a row of one cell give `p[][]` as before. |
| **Empty container.** An empty list or an empty object. | A field with `tipuri_observate` `array` or `object` and `numar_elemente` 0. A null keeps the type `null` and has no `numar_elemente`. The same key with elements in another record also gives its element paths. |

A range read can cut a list before its first element is whole, and the recovered list is empty. That happens to the last member of the document only. In a cut sample (`json-esantion`)
the last member of the document gets no record when it is empty; every other empty container is read as in a whole file.
A keyed collection of years shows the shape and not the years: the object `{"2014": {...}, "2015": {...}}` gives `$.years{*}` and the fields of one record, not the fields of each year.
The rule has one known cost. A collection keyed by lowercase identifiers (county slugs such as `alba`, `arad`), with fewer than 100 members, is read as a record, and its keys become field names.
Before the identifier test (2026-10-27) the `address` object of the live `lista-firme` API response, the `counts` object of `complet-online` and the `inferences[]` objects of `statul-digital` were read as collections, and their member names were lost.

**Text-format readers (`citire`, format names).** A source that is neither a schema nor a data file can still declare fields. The registry
record of such a source holds `citire`: a reader name, or `{tip, ...options}`. Without `citire`, the URL extension picks `.cs`, `.sql`, `.php` or `.md`.
HTML at a schema or data address stays an error unless `citire` names a reader. The source keeps `citire`, so a replay uses the same reader.
All readers return the common field keys and add the keys below; none infers a meaning, a unit or a type that the text does not state.

| Format (`citire`) | What it reads | Field keys and notes |
| --- | --- | --- |
| `html-tabele` | HTML tables. `{tip: html-tabele, tabele: [2]}` selects tables by position. | A dictionary table (a name column plus a description, unit or type column) gives one field per row: `descriere`, `unitate` (the cell), `perioada_declarata`, `actualizat_declarat`; `stare_tip` `declarat-in-tabel-documentatie`. A data table gives one field per header cell: `unitate` only when the header ends with a unit in parentheses (`Tranșa (mld lei)` gives `mld lei`), `tipuri_observate` from up to five rows of the same width as the header (`forma-numerica`, `forma-de-data`, `text`, `null`: how the cell is written, never a storage type; a CUI column looks numeric and stays an identifier), `stare_tip` `antet-tabel-html`. A headerless two-column table whose second cell lists items (`group \| a, b, c`) gives one field per item with `grup`, `stare_tip` `declarat-in-text-documentatie`. Tables with a `Cookie` column are consent notices and are skipped. Locator `/tabele/T/randuri/R`, `/tabele/T/antet/C` (1-based table). |
| `markdown` | Pipe tables of a markdown document. | Only dictionary tables (name column plus description, unit or type column). Same keys as the HTML dictionary. |
| `csharp` | Public properties and enum members of classes, records and structs. | `tip_declarat` (the C# type), `obligatoriu` (`[Required]`), `grup` (the class). A `[FromQuery]` property has role `parametru-api`, `loc` `query`, and the public name as `nume` (`nume_in_cod` keeps the property). Enum members have role `cod-enumerare` and `valoare`. `stare_tip` `declarat-in-cod-sursa`; `pointer` `char:START-END`, `linie`. |
| `sql` | `CREATE TABLE` columns and single-column `ALTER TABLE ... ADD`. | `tip_declarat` (the SQL type with its length), `obligatoriu` (`NOT NULL`), `grup` (the table), `modificare` `alter-add` for an added column. Key clauses are not columns. |
| `php` | Laravel migrations, API resources and class constants. | A migration column: `tip_declarat` is the builder method (`smallInteger`), `modificatori` the chained calls, `obligatoriu` false when `nullable`, `valori_enum` for `enum`, `descriere` for `comment`, `formula_declarata` for a stored or virtual generated column. `foreignIdFor(Model::class)` gives `<model>_id` with `baza_numelui` `conventie-laravel`. A resource key (`toArray`) has role `camp-raspuns`, `expresie` (the source expression), and `descriere` and `tip_declarat` only from the docblock directly above it. A nested array gives a dotted path. A constant gives role `cod-enumerare`, `valoare`, `grup` (the prefix), `descriere` (a trailing comment). |
| `json-comentat` | Annotated JSON examples in fenced code blocks of a document. | `cale` is `heading::path`; `valori_enum` holds the alternatives of a `"a \| b"` string; `tip_referinta` holds a bare type name (`Speaker`); `descriere` holds the comment of the key's line; `tipuri_observate` records the kind of the example value. `stare_tip` `exemplu-in-documentatie`: the document shows the key, it does not promise a type. |
| `js-acces` | Names that inline page scripts read from a record object. `{tip: js-acces, obiecte: [fields]}`. | `stare_tip` `utilizat-in-cod-pagina`, `accesari`. It shows what the page uses; it is not a schema and it does not read the data behind the page. |
| `html-api-docs` | An API reference page whose endpoints are cards: a method badge, a path template with `:name` segments, access badges, a `Cache:` label, a description and a `Parametri:` line. `{tip: html-api-docs, contract: URL}`; `contract` names the OpenAPI source of the same project (optional). | Module `inventory_apidocs`. See "API reference pages" below. Request inputs and response members become fields; operations are a separate list. `stare_tip` `declarat-in-documentatie-api`; locator `char:START-END`. |
| `html-carduri-csv` | A page whose cards offer CSV files: a title, a description, a download link to a `.csv` file, a list of labelled values (`Rânduri`, `Perioada`, `Măsurat la`, `Surse`) and, under the heading `Coloanele`, a list of columns (name and description). `{tip: html-carduri-csv}`. | Module `inventory_csvcards`. See "Pages of CSV files" below. Each column is a field; each file is a dataset in the source key `seturi`. `stare_tip` `declarat-in-lista-documentatie`; locator `char:START-END`. |
| `js-literale` | The data that a page script holds as literals, and the schema.org `Dataset` of its JSON-LD. `{tip: js-literale, tabele: true, indentate: [NAME, ...], omise: [NAME, ...]}`; `tabele` (`true`, or a list of positions) adds the table readers of the same page, and their fields come first; `indentate` lists names of declarations that the page keeps inside a wrapping function; `omise` lists names that are not data. | Module `inventory_literals`. See "Data literals in page scripts" below. `stare_tip` `observat-in-esantion-json` (a path in a literal) or `declarat-in-metadate` (a `variableMeasured` entry); locator `char:START-END`. |
| `json-esantion` | A JSON or GeoJSON file that a range read cut. `citire` `json-esantion`. | Module `inventory_jsonsample`. See "Cut JSON documents" below. `stare_tip` `observat-in-esantion-json`; source key `esantion`. |
| `rsc-json` | The data that a Next.js page embeds in its navigation payload (`*.txt?_rsc=...`). `citire` `rsc-json`. | Module `inventory_rsc`. Each line `ID:VALUE` that is a React element `["$", tag, key, props]` is parsed as JSON; the largest `props` object is the document, read by the plain observed-fields walk. A payload with no such element is `eroare-parsare`. Allowed for a source with persons (`persoane`): the record keeps names, paths and types only. `stare_tip` `observat-in-esantion-json`. |
| `django-modele` | The model fields of a Django Python file (extension `.py`). `citire` `django-modele`. | Module `inventory_django`. Parsed with `ast`; the file is never imported or run. Each `name = models.XField(...)` in a class body is a field: `cale` `Class.name`, `tip_declarat` the field class, `obligatoriu` false when `null=True`, `relatie` the target of a relation, `descriere` a plain `help_text` or `verbose_name`. A syntax error or a file with no model field is `eroare-parsare`. `stare_tip` `declarat-in-cod-sursa`; locator `char:START-END`. It shows what the code declares at a commit, not what the live service stores. |
| `llms-api` | The `## API` section of an `llms.txt` file. `citire` `llms-api` (no extension selects it). | Module `inventory_llms`. Each list item `- [Name](URL): text` is an endpoint (`rol` `operatie-api`); each query parameter of its URL is a field (`parametru-api`, `loc` `query`, `exemplu_valoare` the example value, `tip_declarat` null); each backticked name in a sentence about a key is a field (`autentificare`). A file with no API section or no endpoint is `eroare-parsare`. `stare_tip` `declarat-in-documentatie-api`; locator `char:START-END`. It shows what the text names, not that a key is easy to get or that an endpoint works. |
| `html-lista-seturi` | A page whose tables list data sets: a heading above each table, and one row for each set with a subcategory, a title, a description, related reports and links to external files. `{tip: html-lista-seturi}`. | Module `inventory_setlist`. See "Pages that list data sets" below. It returns no field: the page declares no column. The data sets are in the source key `seturi`. Locator `char:START-END`. |
| `html-glosar` | A page whose headings read `Label (name)` and whose first paragraph below each heading defines the field. `citire` `html-glosar`. | Module `inventory_glossary`. See "Glossary pages" below. `stare_tip` `declarat-in-text-documentatie`, `rol` `camp-dictionar`, `eticheta` (the label), `descriere`; locator `char:START-END`. |
| `html-tabele-eurostat` | A page that pastes Eurostat data browser extractions as tables under a heading with the data set code. `citire` `html-tabele-eurostat`. | Module `inventory_eurostat`. See "Pasted Eurostat extractions" below. `stare_tip` `antet-tabel-html`; roles `masura` and `dimensiune`; locator `/tabele/T/randuri/R`. |
| `js-pozitii` | A script that decodes rows of a data file into objects (`{ name: a[0], county: a[1] }`). `citire` `js-pozitii`. | Module `inventory_positions`. See "Names of positions in a script" below. `stare_tip` `utilizat-in-cod-pagina`, `rol` `camp-folosit-de-pagina`, `pozitie`, `indice_in`, `expresie`; locator `char:START-END`. |
| `openapi-yaml` | An OpenAPI contract that the API serves as YAML (SICAP.ai). `citire` `openapi-yaml`. | Module `inventory_yaml`. See "YAML contracts" below. The format of the source is `openapi`, as for a JSON contract, and the field records are the same, with `linie`. |
| `typescript` | The `interface` and object `type` declarations of a TypeScript file (the `.ts` extension selects it). | Module `inventory_typescript`. See "TypeScript declarations" below. `stare_tip` `declarat-in-cod-sursa`; `rol` `camp-model`; `grup` (the declaration); locator `char:START-END`. |

New `stare_tip` values (`js-literale` adds none: it reuses `observat-in-esantion-json` and `declarat-in-metadate`): `declarat-in-cod-sursa`, `antet-tabel-html`, `declarat-in-tabel-documentatie`, `declarat-in-text-documentatie`,
`exemplu-in-documentatie`, `utilizat-in-cod-pagina`; `html-api-docs` also uses `declarat-in-documentatie-api`; `html-carduri-csv` uses `declarat-in-lista-documentatie`
(the page lists the column with its description; the list is not a table and not a type declaration). `baza_tipului` of a source in these formats is `cod-sau-documentatie`.
`--check` parses the retained body again and compares every field, so a changed interval, pointer or type is an error.

**API reference pages (`html-api-docs`).** The reader keeps three kinds of fact apart and never calls the API.

- Operations: the source key `operatii`, one record for each card. Keys: `operatie` (`GET /api/company/{cui}`: the method and the template, with `:name` written as `{name}`),
  `metoda`, `cale`, `categorie` (the heading above the card), `descriere`, `acces` (the badges as written, for example `Pro`, `x402`), `cache` (the label as written, which can be an untranslated key such as `cache.6h`),
  `pointer` (`char:START-END`: the method badge and the path template). `descriere` is `null` and `descriere_cheie_nerezolvata` holds the text when the page shows an untranslated key (`ep.x.description`) instead of a description.
  `cache` is `null` when the card has no label. An operation is not a variable, and the field counts do not include it.
- Request inputs: fields with role `parametru-api` (a path or query parameter) or `corp-cerere` (a member of `body: { cuis: string[] }`). Each field has `operatie` and `aparitii` like the OpenAPI fields.
  `descriere` is the text after a dash (`cui — 1-10 cifre`); `indicatie_pagina` is the text in parentheses (`limit (1-50, default 20)`); `valori_enum` holds the alternatives of a hint such as `(authority|supplier|both)`.
  `tip_declarat` is set only when the page writes a type; the page text is never turned into a type. `loc` is `path` when the name is a `:segment` of the template (`baza_loc` `sablon-cale`),
  `query` when the card's example request writes the name in its query string (`exemplu-cerere`), `body` for a body member (`corp-declarat`), and `null` otherwise: the page does not say where such a parameter goes.
  `obligatoriu` is absent. The locator of a parameter is its item in the `Parametri:` line, or the `:segment` of the template when the line does not list it.
  A text with an unknown shape, brackets that do not close, markup in the `Parametri:` line, a duplicated operation or a page with no card is an error (state `eroare-parsare`); the reader never guesses.
- Response members: fields with role `camp-raspuns` and group `plic-raspuns`. They are the names in the line `Format: { success, data, meta }` (`stare_tip` `declarat-in-documentatie-api`) and the keys of the JSON error example
  under the heading with `(429)` (`stare_tip` `exemplu-in-documentatie`, `status_raspuns` `429`, `tipuri_observate` from the example value). They have no `operatie`: the page states them for the whole API. They are generic envelope members, not business variables.

**Pages of CSV files (`html-carduri-csv`).** The reader keeps what the page states about each file it offers, and never downloads a file. It makes no request.

- Datasets: the source key `seturi`, one record for each card with a download link, in page order. Each fact has `valoare`, `pointer` (`char:START-END`, an interval of the retained body)
  and `baza` `declarat-in-pagina`. Keys: `fisier` (the file name), `adresa` (the link resolved against the page address; `legatura` keeps the link as written, `transformare` `legatura-rezolvata`), `titlu`,
  `descriere`, `randuri` (an integer when the page writes one), `perioada` (the text as written, for example `1990 → 2026` or `situația la 11.09.2026`; it is not turned into a range), `masurat_la`
  (an ISO date; `text` keeps the page's `zz.ll.aaaa` and `transformare` says so; a date that does not parse stays text), `surse` (the sources named by the page, one fact each, in page order),
  `licenta`, `coloane` (the column names in page order) and `pointer` (the whole card). A missing fact is `null` (`surse` is `[]`). Nothing is inferred from a file name or a title.
- `licenta` is the licence that the page states once for its files: `valoare` (`CC BY 4.0`), `acopera` `fisierele-paginii`, `url` (the link marked `rel="license"`) and `atribuire` (the attribution line), each a fact with a locator.
  It is `null` when the page has no licence card.
- A source name (`surse`) is the label that the page writes (`MFP — bilanțurile`). It is not a provider: the review items name the provider and the roles of producer, distributor and project author.
- Fields: one for each listed column. `nume` is the column name, `cale` is `<file>::<column>` and `grup` is the file name (the same column name in two files is two fields), `rol` `camp-date`, `descriere` is the text of the page with entities decoded,
  `tip_declarat` is null (the page declares no type), and `perioada_declarata` is the period of the file. `unitate` and `baza_unitatii` (`declarat-in-descriere`) appear only when the description writes a unit after `în`
  (`în lei nominali`); a column name such as `median_turnover_lei` is not evidence of a unit. The locator is the interval from the `<dt>` of the column to the end of its `<dd>`.
- A page with no file card, a file offered twice, a column listed twice in one file or a column without a description is an error (state `eroare-parsare`); the reader never guesses.
- `--check` parses the retained body again and compares the fields and the datasets.

**Pages that list data sets (`html-lista-seturi`).** The reader keeps what the page states about each data set. It never opens a link and makes no request, not even to `www.google.com`.

- The page has one `<h3>` heading for each category. Below each heading is a table with the header cells `Categoria secundară`, `Baza de date`, `Descrierea setului`, `Rapoarte relevante` and `Link` (accents and case do not matter). One body row is one data set.
- Datasets: the source key `seturi`, one record for each row, in page order. Each fact has `valoare`, `pointer` (`char:START-END`, an interval of the retained body) and `baza` `declarat-in-pagina`.
  `valoare` is the text of the interval with the tags removed, the entities decoded and the spaces collapsed. A no-break space counts as a space.
  Keys: `categorie` (the heading), `subcategorie`, `titlu`, `descriere`, `rapoarte` (one `{text, adresa}` for each link of the fourth cell; `[]` when the cell has no link), `legaturi` and `pointer` (the whole row).
- `legaturi`: one record for each link of the fifth cell, in page order. Keys: `eticheta` (the link text), `text_dupa` (the text after the link up to the next tag, or null; a lone `/` is a separator and gives null),
  `adresa` (the target), `tip`, `id_document` and `gid`. `tip` is `foaie-google` (`docs.google.com/spreadsheets/d/ID`), `fisier-drive` (`drive.google.com/file/d/ID`), `dosar-drive`
  (`drive.google.com/drive/.../folders/ID`) or `alta-legatura`. `id_document` is the identifier in the address. `gid` is the number of `#gid=N` as text (`"0"` is a sheet number), or null.
  `tip` classifies the address only. A Drive file can be any kind of file, so `fisier-drive` does not say that the file is a spreadsheet.
- A link that the page wraps as `https://www.google.com/url?q=TARGET&...` keeps the page's own address in `adresa.legatura` and gets the TARGET (the `q` parameter, percent-decoded) in `adresa.valoare`,
  with `transformare` `legatura-google-desfacuta`. The pointer addresses the `href` as the page writes it.
- A data set is not a file. Several rows can link to one folder (three rows of the Expert Forum page share one Drive folder), and a row can link to several sheets. The reader keeps one record for each row.
- A page with no table of this shape, a row that is not five cells wide, a data set with no title, a `google.com/url` link without `q`, and the same title with the same links twice are errors (state `eroare-parsare`).
- `--check` parses the retained body again and compares the data sets.

**Datasette database listings (`baza-datasette`).** The reader keeps what the listing of a Datasette database states (`/<database>.json`: `database`, `tables`, `hidden_count`, `views`, and the
metadata members `source`, `source_url`, `license`, `license_url`). It is not a text format: the registry needs no `citire`, because the format comes from the shape of the JSON
(a `database` name, a `tables` list and a `views` member). It requests no table, no view and no query, so it reads no row. Module `inventory_datasette`.

- Fields: one for each column of each visible table (`hidden` false), in table order. `nume` is the column name as written (a trailing space stays), `cale` is `<table>.<column>`, `grup` is the table,
  `rol` is `coloana-sql`, `tip_declarat` is null (the listing declares no type), `stare_tip` is `declarat-in-lista-baza`, and `pointer` is the JSON pointer of the column (`/tables/N/columns/M`).
  `randuri_tabel` is the row count of the table as the server counted it when it answered; the key is absent when the listing gives no integer count. A column name that two tables share gives two fields.
  The field browser shows the table as the group of the field, with its row count.
- Database facts: the source key `baza`. `nume`, `marime_octeti` (the size in bytes), `sursa` and `adresa_sursa` (the declared source), `licenta`, `tabele` (one record for each visible table: `nume`, `randuri`, `coloane`, `pointer`),
  `tabele_ascunse` (the declared count of hidden tables), `ascunse_in_lista` (the hidden tables that the list holds) and `vederi` (the views: `nume` and `pointer`, nothing else). Each fact has `valoare`, `pointer` and `baza`:
  `declarat-in-metadate` (the metadata of the server: source and licence), `declarat-in-lista` (names and the hidden count) or `calculat-de-server` (the size and the row counts: the server computed them when it answered).
  A fact that the listing lacks is `null`.
- `licenta` is the licence that the metadata declares: `valoare` (as written, for example `CC Attribution 4.0 License`), `acopera` `tabelele-bazei`, `url` (the member `license_url`, as written) and `atribuire` (the member `source`, word for word).
  It is `null` when the listing has no `license` member: a licence address alone is not a licence. The field browser credits it like the licence of a page of CSV files (`Sursa: <source>`).
- A column that names a personal identifier (`PERSONAL_IDS`, today only `CNP`, compared without case and outer spaces) is discarded: it gets no field, and its name leaves `coloane`.
  The table record keeps the number of discarded columns in `coloane_omise`. The other fields keep their pointers into the listing. Decided by the owner on 2026-10-26.
- A hidden table (the full-text index tables `*_fts*`) gets no field. A view has no column in the listing, so it is named and nothing more. Primary keys, foreign keys, saved queries and the other members of the listing are not read.
  The `source` of the listing names who published the database. It is the project author or the distributor, not a provider of the data; the review items name the provider.
- A table or a view with no name, a table named twice, a table with no column list or no boolean `hidden`, a column with no name, a column twice in one table and a `source` that is not text are errors (state `eroare-parsare`); the reader never guesses.
  A hidden table is not checked for columns.
- `baza_tipului` of such a source is `lista-fara-tipuri`: names without types. `--check` parses the retained body again and compares the fields and `baza`.

**CSV header options (`citire` `{"tip": "csv", ...}`).** The plain CSV reader takes the first row as the header. It refuses a header with an empty or repeated cell.
A tab that people keep by hand may have a title above its header, or empty header cells. The registry names an exception for one source (module `inventory_sheet`):

- `rand_antet` (a whole number from 1): the header is this row. The rows above it are kept in the source key `antet.randuri_deasupra` as `{rand, celule: [{celula, valoare}]}`:
  the non-empty cells with their spreadsheet address (`A1`), cut at 300 characters. The editor who sets `rand_antet` has seen that these rows are a title.
- `coloane_fara_nume`: only the value `omise`. Empty header cells are left out of the fields and listed in `antet.celule_antet_goale` (`["A1", "F1"]`). A repeated name stays an error.
- `delimitator`: only the value `tab`. The file is tab-separated (a TSV). Without the option the separator is the comma. The plain reader (no options) sniffs the separator of a `.tsv` file, but a file with a header option needs
  the option too, because the options reader does not sniff. A table with a row of column labels under its row of machine names is read with `rand_antet` 2: the labels are the names,
  and the machine names stay in `antet.randuri_deasupra`.
- An unknown option, or a wrong value, is an error (state `eroare-parsare`). `{"tip": "csv"}` alone, or no `citire`, keeps the plain rules.
- The field keeps `nume` and `cale` exactly as the cell is written (line breaks and trailing spaces included), `coloana_csv` (the 0-based position in the sheet, also when an empty cell before it was left out)
  and `pointer` `celula:B2` (the header cell, row counted from 1). `tip_declarat` is null and `stare_tip` is `neprecizat-in-antet-csv`, as for the plain reader.
- The source key `antet` exists only when options are set: `rand_antet`, `randuri_deasupra`, `celule_antet_goale`. `--check` parses the retained body again and compares the fields and `antet`.

**Cut JSON documents (`json-esantion`).** A range read (`inventory.py --probe --sample-bytes N`) of a large JSON or GeoJSON file ends inside a record, and the plain reader refuses a cut document.
The registry names the reader with `citire` `json-esantion` (module `inventory_jsonsample`). A document that parses whole is read whole.

- The reader keeps the complete members of every object and the complete elements of every array. The element or member that the cut ended is dropped, also when most of it was read, because a field list
  built from half a record would show a missing field as absent. A string or a number at the very end of the body is dropped too: the cut may have shortened it. The reader never repairs a bracket.
  One exception, added on 2026-10-27 for `financials.json` of companii-publice-ro: an object that the cut ended keeps its complete members when it is a keyed collection (`inventory_literals.keyed_collection`: companies keyed by CUI, years,
  100 members or more). Each member is a whole record and the keys are values, not field names, so no field can look absent; the member that the cut ended is dropped. A record with identifier keys that the cut ended is dropped as before.
  Measured on the 14 tracked cut sources before and after: only the three of lot E change (`financials.json` 7 to 11 fields, `guvernanta-series.json` 9 to 18, `guvernanta-achizitii.json` 22 to 31).
- Fields come from the walk of the plain JSON reader on the recovered document (bounds: 25 elements, seven levels, 2,000 fields; see "Shapes of JSON data"). `stare_tip` is `observat-in-esantion-json`, `tipuri_observate` is the set of observed types,
  and the field keeps no value. The last member of a cut document gets no record when it is an empty list, because the cut may have emptied it. The `pointer` addresses the recovered document, not the retained body, so `--check` parses the body again and compares the fields. `limita_atinsa` is true when the document was cut.
- The source key `esantion` is `{complet, elemente_citite}`. `complet` is true for a body that parses whole. `elemente_citite` maps the path of each list (`$.features`, `$.metadata.sources`) to its number of complete
  elements; lists nested in elements are not listed. The size of the file and the number of records that it holds are unknown, because the read stopped. `baza_tipului` is `esantion-date`.
- A body with no complete object or array, with no complete field, with text that is not JSON, or nested deeper than 60 levels is an error (state `eroare-parsare`).
- A repository file that was read as a range cannot be the whole blob. `--check` still verifies the tree entry and the listing hash; it compares the git blob SHA-1 only for a source that is not partial (`partial` absent).

**Names of positions in a script (`js-pozitii`).** A data file can hold its records as rows of cells with no field names (`rows` of `places.json` in cat-de-tare: 19 cells, so the plain JSON reader gives one field `rows[][]`).
The script that loads the file often decodes each row into an object. The names in that object are the page's own name for each position. The reader lists them, makes no request and runs no script.

- A decoder is an object literal with at least three members of the form `name: variable[number]`, all on the same variable. A member may continue with an expression (`a[11] / 10`, `a[13].map(...)`).
  The reader keeps the text of the expression as written (`expresie`) and does not run it. Other members (`i: i`, `key: fold(a[0])`, `pair: [a[2], a[3]]`) are not positions. An object with two positions is not a decoder.
- Each position is a field: `nume` (the name in the script), `cale` (`a[3]`; a second decoder on the same variable gets `a#2[3]`), `pozitie`, `indice_in` (the variable), `expresie` (or null),
  `tip_declarat` null, `stare_tip` `utilizat-in-cod-pagina`, `rol` `camp-folosit-de-pagina`, `pointer` (`char:START-END` of the member) and `linie`.
- It is what the page reads, not a schema. The reader does not say which array the variable stands for. A person who links the script to a data file cites the script (`d.rows.map(function (a ...`) and the file, and keeps the link
  in the evidence of a group selector, never in this reader. A script with no decoder is an error.
- The scan skips strings, template strings, comments and regular expression literals when it looks for braces. A `/` starts a regular expression after an operator or an opening bracket and after `return`; elsewhere it is a division.
  A script that the rule misreads gives no decoder or a wrong one, and `inventory.py --check` shows any change of the result.

**Glossary pages (`html-glosar`).** Some pages document their fields in prose: a heading with the label and the name of the field, and a paragraph with its definition (the structure page of verificapsiholog.ro).
The reader makes no request and runs no script.

- A heading (`<h2>` to `<h6>`) is a field when its text reads `Label (name)`, and `name` is an identifier that starts with a lowercase letter and has letters, digits and underscores only (`personalCode`).
  A heading with a capital letter or with several words in the brackets (`Ontologie`, `RUP Partea I`, `practice regime`) is a plain heading.
- The definition is the first paragraph (`<p>`) between the heading and the next heading of any level. Tags are removed, entities are decoded, spaces are collapsed. A heading with no paragraph gives an empty `descriere`.
  An example under the heading (`<small>`, a later paragraph) is never copied: such examples can name a real person.
- Keys: `nume` and `cale` (the name), `eticheta` (the label as the page writes it), `descriere`, `tip_declarat` (always null: prose such as "Format: număr întreg" stays unread), `stare_tip` `declarat-in-text-documentatie`,
  `rol` `camp-dictionar`, `pointer` (`char:START-END`, from the start of the heading to the end of its paragraph) and `linie`.
- The same name under two headings is an error; so is a page with no such heading. The reader does not choose between two definitions.
- Names that the page lists in a sentence (`Adaugă câmpurile: hasDGPC = 1, dgpcDate`) are not fields of this reader: no heading defines them.

**Pasted Eurostat extractions (`html-tabele-eurostat`).** A page can paste the table that the Eurostat data browser exports (monitorsocial.ro). The editors paste by hand, so the shapes vary. The reader makes no request and opens no link.

- An extraction is a part of a table with a row `Last updated:`. It starts at its title row (a row of one cell, directly above the `Last updated:` row, with `Dataset:` and extraction lines between them allowed) or at the first row of the table,
  and it runs to the next extraction. A table can hold several extractions. A table with no `Last updated:` row is an extraction when its first row holds an extraction line
  `Data extracted on DD/MM/YYYY HH:MM:SS from [SOURCE]` (`Date extrase la ...` in Romanian; also when that row is made of `<th>` cells).
- The title row reads `Title [code]` and may continue with the extraction line. The code is as the page writes it (`hbs_str_t211__custom_8391811`). Without a title row, the heading directly above the table (empty paragraphs between them
  are allowed) gives the title and the code. Without both, the title is `Tabel N` and the path is `tabelN`.
- The metadata and dimension rows end at the `(Labels)` rows: the first row whose first cell ends with `(Labels)`, and the rows of that kind that follow it directly. When an extraction has no such row, the row `TIME` (a row with more than one value)
  ends the block. An extraction with neither is left out, and the source gets `limita_atinsa` true. A page with no extraction, or with none that can be read, is an error.
- The measure is one field: `nume` (the title), `cale` (the code), `rol` `masura`, `unitate` (the first value on the `Unit of measure` or `Unitate de măsură` row; null when the row or the value is missing), `tipuri_observate` (the written form of
  the cells of the first five data rows, as for `html-tabele`: `forma-numerica`, `text`, `null`), `sursa_declarata` (`ESTAT`), `extras_la` (the extraction time as written), `actualizat_declarat` (the `Last updated:` value), `cod_set` and
  `extractii_in_pagina`. A page can paste the same code twice (one extraction for each sex): the data set is listed once, with `extractii_in_pagina` 2 and the fields of its first extraction.
  The page declares no type, so `tip_declarat` is null. The mark `:` for a missing value is text for the reader; it is not a convention that the reader assumes.
- Every other row of the block, except the metadata rows (`Last updated:`, `Dataset:`, the unit row, an extraction line) and a row `Tabel N` (the label of a pasted table), is a dimension: `rol` `dimensiune`, `cale` `code.NAME`, `grup` (the title),
  `valori_in_tabel` (the number of non-empty cells after the first: 0 for the dimension of the rows, 1 for a dimension that the extraction fixes, more for the dimension of the columns). A value is never copied. `(Labels)` is cut from the name
  (`GEO (Labels)` gives `GEO`).
- When the first cell of a data row is a label under no heading (a country in the first column), the reader names no dimension for it: the page does not say which one it is.
- Locator: `/tabele/T/randuri/R` (1-based table, 0-based row of the table, the header row of `<th>` cells excluded), or `/tabele/T/antet/0` for a first row of `<th>` cells. `stare_tip` `antet-tabel-html`.

**Data literals in page scripts (`js-literale`).** A single-page tool often keeps its data inside the page. No schema describes that data. The page still shows what it holds.
The reader makes no request and runs no script.

- A candidate declaration is a `const`, `let` or `var` at the start of a line, or an assignment `window.NAME = ...` at the start of a line, with an object or an array as its value. The reader keeps it when the value is a literal.
  The literal may be the one argument of `Object.freeze(...)`; the call only seals the object, and the locator covers the literal only. A literal in any other call stays unread (`expresie-dupa-literal` or `valoare-nelitera`).
  `window.NAME = OTHER;` (an identifier) is not a declaration. The variable name is the name after `window.`.
- A script file. A body that has no `<script>` element and does not look like an HTML page (no `<!doctype html>`, `<html>`, `<head>` or `<body>` in its first 2,000 characters) is read as one script, with offsets in the file.
  This is the file that a page loads with `<script src>`. A page is still read by its `<script>` elements, and a script with `src` in a page is not read.
  A literal holds only strings, numbers, `true`, `false`, `null`, arrays and objects. Bare keys, single quotes, comments and trailing commas are allowed.
- A data island is a script of type `application/json`. The reader names it by its `id`. A script with `src` is not read. A repeated name gets a suffix (`DATA#2`).
- Each path in a literal is a field. Keys: `nume` (the last part of the path), `cale` (the variable and the path, for example `DATA.c{*}.m[]`), `tipuri_observate`, `variabila`, `rol` `camp-date`,
  `stare_tip` `observat-in-esantion-json`, `pointer` and `linie`. The `pointer` is `char:START-END`: the first node at that path in the retained body.
  The field has no declared type, no unit and no description, because the page declares none.
- The bounds are 25 elements of an array, 25 members of a collection, seven levels and 2,000 fields. `limita_atinsa` says that a bound was reached.
- An object is a keyed collection when it has 100 members or more, when it has 2 members or more, all its keys are years and all its values are of one kind, or when it has 12 to 99 members,
  all its values are of one kind (objects, arrays, strings or numbers) and its keys are not all identifiers (the rule of "Shapes of JSON data": `inventory_literals.keyed_collection`).
  A collection has `rol` `colectie-cu-chei`, `numar_chei` and `chei_exemplu` (at most three keys of 40 characters). Its keys are values, such as county names or years. They never become field names.
  A record with 12 members or more and values of several kinds, or with identifier keys only, is still a record.
- An array of rows of one width (2 to 12 cells, all scalars) gives one field for each position, for example `ROWS[][0]` and `ROWS[][1]`.
  The position is a fact. What a position means is an interpretation: a group selector records it with its own evidence.
- `declaratii` (a source key) lists every candidate declaration in page order. Keys: `variabila`, `forma-sursa` (`literal-script` or `json-izolat`), `linie`, `citit`, `pointer`.
  A literal that was read also has `forma` (`obiect` or `tablou`) and `elemente` (the number of members or elements).
  A declaration that was not read has `motiv`: `valoare-nelitera` (code, an identifier, a function, a template string or a spread), `expresie-dupa-literal` (`[...].map(...)` or a comma),
  `cheie-nelitera`, `cheie-fara-valoare`, `sintaxa`, `sir-neinchis`, `comentariu-neinchis`, `literal-neterminat`, `literal-prea-adanc` or `omisa-prin-optiune`.
- The comment directly above a declaration is kept as `comentariu`: `valoare`, `pointer` and `trunchiat` (when the text is cut at 600 characters). It is the page's own wording about the variable.
- A declaration in the middle of a line, or inside a function, is not listed. A line inside a literal that was read is data, never a declaration.
  The option `indentate` is the one exception. A page may keep its data inside a function that wraps the whole script (`(function(){ var DATA = [...]; })()`); the declarations are then indented.
  `{tip: js-literale, indentate: ["PROJECTS", "TIMELINE"]}` reads a declaration of exactly those names with leading spaces. Another indented declaration (a local variable such as `var seen = []`) stays unread,
  and so does a name that only starts with a listed one (`DATA2` for `DATA`). The same holds for `window.NAME = ...` with leading spaces. The option is part of the `citire` of the source, so a replay and `--check` read the same declarations.
  The option `omise` lists names that the reader must not read as data, for example the data island `i18n` that holds the interface texts of a page in two languages. Such a declaration gives no field. `declaratii` lists it with
  `citit` false and the reason `omisa-prin-optiune`, so the page's own declaration stays visible.
- `seturi_ld` (a source key) lists each schema.org `Dataset` in the JSON-LD of the page (`application/ld+json`, also inside `@graph`). The reader does not read the rest of the JSON-LD as data.
  Each fact has `valoare`, `pointer` and `baza` `declarat-in-pagina`.
  Keys: `nume`, `descriere`, `adresa` (`url`), `perioada` (`temporalCoverage`, as written), `acoperire` (the name of `spatialCoverage`), `licenta`, `limba`, `gratuit` (`isAccessibleForFree`),
  the lists `bazat_pe` (`isBasedOn`: addresses or free text), `creator`, `editor` (`publisher`), `cuvinte_cheie` and `variabile_masurate`, and `pointer` (the whole node).
  An object without `name` keeps its `@id` as the value. A missing fact is `null`; a missing list is `[]`.
  `isBasedOn` is a statement of the page. It is not a provider: the review items name the provider and its role.
- Each `variableMeasured` entry is also a field: `rol` `masura`, `stare_tip` `declarat-in-metadate`, `grup` (the name of the data set) and `cale` `Dataset1.variableMeasured.NAME`.
  `descriere` and `unitate` are set only when the page writes `description` and `unitText`.
- `baza_tipului` of such a source is `esantion-date`. `--check` parses the retained body again and compares the fields, `declaratii` and `seturi_ld`.
- A response over 2,000,000 bytes has no retained body (`raspuns-prea-mare`), unless the specification sets `max_octeti` (up to 10,000,000). A bounded range read (`--sample-bytes`) stops at the last complete line. It can end before the script of the page.
- Persons: `js-literale` may read a marked source (see "Sources with persons", the mode of persons).

**TypeScript declarations (`typescript`).** A project can keep the shape of its data in TypeScript: the documents of a search index, the filters of a query, a response. `inventory_typescript.read` lists the members of those declarations with the type as the code writes it. It makes no request and runs no code. The file is read from each declaration line (`interface Name`, `type Name = {`); the code around the declarations is never read.

- A field: `nume` (the member), `cale` (`Name.member`; `Name.member.child` for a member of an inline object; `Name.member[].child` for an array of inline objects), `grup` (the declaration), `tip_declarat` (the type text with collapsed spaces; an inline object is `object`, an array of them `object[]`, so `object | null` and `Item[]` are what the code says), `obligatoriu` (false only for `name?:`; `T | null` is still required), `extinde` (the bases of an interface; their members stay with their own declaration), `descriere` (the comment directly above the member, or at the end of its line; a comment above a declaration describes no member), `pointer` (`char:START-END`, the name to the end of the type) and `linie`.
- Not fields: methods and call signatures, type aliases that are not objects (`type Id = string | number`, `typeof X`), enums, constants and functions. An inline object inside `Array<…>`, `Record<…>` or another generic stays as written in the type text; its members are not listed.
- A type of the code is not the type of the stored value. The `unknown` of a generated file means that the generator saw no value.
- Errors, never a guess: an index signature, a mapped type, an accessor, braces that do not close, text before the braces of an interface that is not `extends`, the same path twice, nesting deeper than 12 levels, and a file with no interface and no object type. The limit is 2,000 fields (the source is then partial).

**YAML contracts (`openapi-yaml`).** The standard library has no YAML parser, so `inventory_yaml.load` reads the subset that an OpenAPI file uses and gives the values that `json.loads` gives for the same document. `inventory.py` then reads the contract with the OpenAPI reader. The source keeps `citire` `openapi-yaml`, so a replay and `--check` use the same reader. The reader makes no request.

- Read: block mappings and sequences (a sequence may sit at the indent of its key), plain scalars over several lines, double-quoted and single-quoted scalars, block scalars `|` and `>` with `-` and `+`, flow lists and mappings, comments, and a `---` at the top. Types follow the core schema of YAML 1.2.
  A date, `yes`, `no`, `on`, `off`, an integer with a leading zero and a hexadecimal or octal integer stay text, because a reading needs a choice between YAML 1.1 and 1.2. Keys are always text.
- Not read, so the source gets the state `eroare-parsare` and the line number: anchors, aliases, tags, merge keys, complex keys, directives, a tab in the indent, a duplicate key, a second document, an indentation digit on a block scalar, a plain scalar that holds `: `, and a document that has no `openapi` or `swagger` member with a version number.
- A field record of such a source also has `linie`, the 1-based line of its declaration in the retained body. Its `pointer` is the JSON pointer into the parsed document (`/paths/~1v1~1health/get/...`), as for a JSON contract.
- A parameter takes its definition from its own `description`, or from the `description` of its schema when it has none (JSON contracts too; no earlier source changes).
- `--check` parses the retained body again and compares every field, which it does not do for a JSON contract.
- The parse of the contract of SICAP.ai (4,627 lines) equals the parse of PyYAML with the YAML 1.2 resolvers; 450 other YAML files on the work computer gave 450 equal results and two refusals (empty documents). That comparison is a measurement and is not part of the test suite.

**Comparison with the contract.** When `citire.contract` names a source of the same project that is parsed and whose body this checkout holds, `inventory.py` compares the page with it after every run.
Each operation and each request input gets `in_contract`: `{sursa_id, pointer}` of the declaration in the contract, or `null` when the contract does not declare it. A field with no `operatie` has no `in_contract` key
(it was not compared); a source with no `comparatie_contract` was not compared. An input matches on role, operation and name, not on `loc`. The source also gets `comparatie_contract`:
`sursa_id`, `url`, `sha256` (the contract version used), `operatii_comune`, `operatii_doar_in_pagina`, `operatii_doar_in_contract` (names), `intrari_comune`, `intrari_doar_in_pagina` and `intrari_doar_in_contract` (`operation :: name`).
Count a record with `in_contract` set as already known from the contract; count the records with `in_contract` null as documented only by the page. A page record and a contract record that match describe one operation, not two.
`--check` recomputes `operatii`, the fields and the comparison. A contract body that is absent from the checkout makes the comparison "unavailable" (not verified, not an error); the fields and operations are still checked.

**Repository files at a recorded revision.** A file read from a repository carries `metoda` `repo-la-revizie` and a locator
`{url (the tree listing), revizie (the commit), cale, blob_sha, pointer /tree/N, sha256 (of the listing), snapshot}`. The listing is the
recursive tree of that commit (`api.github.com/repos/O/R/git/trees/COMMIT?recursive=1`, from `commits/HEAD`). The raw address contains the commit,
so a later change of the branch cannot change the evidence. `--check` verifies the entry, the listing hash and that the git blob SHA-1 of the retained body is `blob_sha`.
A repository on the same account is not project evidence. The link from the project (a page link, or the repository link that the profiler found on the project
site, locator `{tip: profil, slug, coloana, valoare}`) is a second locator, role `legatura-proiect-repo`. A repository file shows what the code declares at that commit.
It does not prove that the deployed project uses it today.

**Other locator kinds in the registry.** `{pointer: /body, interval, fragment, sha256, snapshot}` locates text in a body kept in the source cache
(a page that the inventory read but did not parse as a source). `{tip: randare, snapshot, pointer /cereri_date/N, valoare}` locates a data request that the browser
helper saw, in the render manifest `snapshot`. The manifest is tracked; the original capture is local (see "Browser captures"). A `link` locator (`/links/N` of a collected page, with `fragment` the link) is verified like an automatic discovery.

**Pages saved by the owner (`--import-saved`).** `inventory.py --import-saved SLUG URL FILE --saved-at 2026-10-25T20:39:00+02:00 [--note TEXT] [--reading NAME|JSON] [--parent URL]`
keeps a file that the owner saved from their browser as the retained body of `URL`, and adds `URL` to project `SLUG` like `--add-source`. It implies `--offline --only SLUG`
and refuses `--check`, `--probe`, `--dry-run`, `--force` and `--force-url`, so it cannot make a request. `--add-sources-file` can accompany it; a specification for the same address
comes first and keeps its locators and its reader (`citire`). The copy is in the cache before the specifications are resolved, so a specification can locate a fragment in it
(`locate` with `cache: true`, and `dovezi` the same way). The body goes to the ordinary cache (`surse/<id>.json`, gitignored) and, once parsed, to the immutable snapshot. Both are
the same kind of file as a fetched body, so the reader, `--check` and the review interface treat them alike. The source record differs from a fetched one in these keys:

- `origine` `copie-salvata-de-proprietar`, `salvat_la`, `nume_fisier`, `sha256_fisier`, `nota_copie`: as for a saved documentation page (see above).
  `fetched_at` is the saved-at time in UTC, `http_status` is null, `state` is `ok`.
- `sha256` is the hash of the retained body. When the page had no credential masked (`redactari` absent), `sha256` equals `sha256_fisier`, and `--check` reports a difference as an error.
  A masked credential changes the body on purpose, and then the two hashes differ.
- The explorer preview adds `savedByOwner` to the source and writes "copie salvată de proprietar la <date>" instead of "consultat la <date>".

A saved copy is never refreshed: a run with `--force` or `--force-url` makes no request for it, and a tracked saved source without its cache file keeps its record
(`no local body; tracked record kept`). A newer copy replaces the older one through the same command; the earlier version stays in `versiuni_anterioare` with its `origine`.
A fetched body that is already in the cache is never replaced by a saved copy (an error; a cached failure is replaced). When the run fails after the import, the previous cache file is put back.
`--check` verifies the retained body of a saved source like any other body (hash, and for `html-carduri-csv` the fields and datasets), and checks that `http_status` is null, `fetched_at` is the saved-at time and
`sha256_fisier` is a SHA-256. It prints a line "N copies saved by the owner (not fetched): V hash-verified, U unavailable and not verified". A body that is absent is unavailable, never verified.
The coverage export marks an entry with such a source with the lot `S`. The file stays with the owner (it is not in git); the cache and the snapshot are gitignored, so a new checkout imports the file again.

**Sources with persons (`persoane`).** A source specification (`adaugari/*.json`) and a render specification (`adaugari/*-randare.json`) accept the key `persoane: true`. It means that the body holds records about natural persons.
The only allowed value is `true`; any other value (`false`, a text, a number) is an error of the run, of the state check, of `inventory.py --check` and of `render_pages.py`. Module `inventory_persons`.
The registry record keeps the mark (`persoane`, history event `marcat-persoane`) and so does the source record in `seturi-date.json`. A mark is never taken back by a specification that lacks it.

- **The readers keep key names, paths, observed types and counts only.** A marked source is read as `csv`, `json`, `json-esantion`, `rsc-json` or `js-literale`; any other reader copies text (a description, an enumeration, an example, a header title)
  and gives the state `eroare-parsare`. A field record keeps `nume`, `cale`, `tip_declarat`, `tipuri_observate`, `stare_tip`, `rol`, `pointer`, `coloana_csv`, `numar_chei` and `numar_elemente`; no `valori_enum`, no example, no `descriere`.
  In the header facts (`antet`) of a CSV, a cell above the header stays only when it is a key name (an identifier such as `perf_2015`); any other text keeps its cell address and loses its text.
  The field record of `js-literale` may also keep `chei_exemplu`, with placeholders only (see below).
  `--check` reads each marked body again and compares the fields and the header facts with the same rule.
- **The mode of persons of `js-literale`** (since 2026-11-23). The reader of page scripts keeps paths, types and counts, as above, and also:
  - A keyed collection (`colectie-cu-chei`) keeps `numar_chei` and writes `chei_exemplu` as placeholders: `‹nume 1›`, `‹nume 2›`, `‹nume 3›`, as many as the real example keys (at most three).
    The real keys are values (names of persons). A placeholder is never a real name.
  - An object that has a key that is not a field name (not `^[a-z][A-Za-z0-9_]*$`: `Ana Exemplu`, `Ion`, `12`) is read as a keyed collection, whatever its number of members. Such a key is a value, and a path must not carry it.
  - The comment above a declaration is not kept (`declaratii` has no `comentariu`). `seturi_ld` is not written, and the fields of `variableMeasured` are not written: all of them are text that the page wrote.
  - The check (`--check`) reads the body again: each string of each literal (also of a declaration that `omise` lists) is a value; so is each key of a collection and each key that is not a field name.
    A placeholder is not in the body, so it never triggers the check. The option `omise` is then only for text that is not data; a table of persons does not need it.
- **A specification never quotes the body of a marked source** (`locate` or `dovezi` with `cache: true` and the address of a marked source is an error), because the registry stores the quoted fragment.
  When a source becomes marked, a fragment of its own body that the registry holds (a locator with the pointer `/body` and the address of the source) leaves the record (history event `locator-completat`).
- **The note of a marked specification replaces the note of its registry record** (history event `nota-inlocuita`), so that a value that an earlier note quoted can leave the tracked file.
- **`inventory.py --check` searches for the values of each marked body that it holds.** The files are those that the inventory and its editors write: `observatii/inventare/*.json` and `*.csv`, `adaugari/*.json`,
  `randare/*.json`, `data/taxonomy-v2/*.json`, `integrare/*.csv`, and `docs/*.md`, `docs/reports/*.md`, `docs/briefs/*.md`. Search results (`mentiuni.csv`), the frozen packages (`source/`, `reference/`, `runs/`)
  and the collected pages are not in the scope: no reader of the inventory writes them. A body that is absent is counted as unavailable and is not searched. A leak is an error. The answer names the file and a
  fingerprint (the first 8 hex digits of the SHA-256 of the value) and never the value.
  - A value is a string of a JSON body, or a data cell of a CSV body, of 4 characters or more. A key name, a header cell and a text that the address of the source holds are not values.
  - The check looks for the values that identify: a text with a space (a name, an address, a title, a free text), an e-mail address, a date with a time, a date alone (`1975-03-02`, `02.03.1975`, `02/03/1975`; since 2026-10-27, at the owner's request), and a string of 10 digits or more (a CNP has 13, a phone number 10).
    A single word, a short number and a coordinate are not looked for: a single word cannot be told from a label (a role, a type, a country, a street kind, the identifier of a map object), and labels are in many files that no reader
    wrote. The form of the records (the allowed keys) keeps single words out; the search does not look for them. A name that is alone in a cell is a known gap of the search, not of the readers.
  - A value that a retained body of an unmarked source holds too (a county, a town, an institution) is common data and not a leak.
  - The match is a whole-word match, so a number does not hit the inside of a hash, and a value must occur whole: a part of a value is not found.
- Why not every string of the body: the first version of the rule (every string of 4 characters or more) found words of the GeoJSON format, a coordinate system, road kinds, years and map identifiers in many tracked files, and some of them are in pinned evidence of reviewed members and
  accepted review items, which a tool must not edit.

**Fields added by an editor (`campuri-editor.csv`).** A reader sometimes misses a field. It can be a name in a page that no reader parses, or a column that a document describes in prose.
An editor adds such a field by hand in `observatii/inventare/campuri-editor.csv`. The file is UTF-8 and comma-separated, so it goes through Google Sheets. It starts with its header row only.
The guide in Romanian is `data/taxonomy-v2/README.md`. The code is module `inventory_editor`. One row is one field of one source:

| Column | Rule |
| --- | --- |
| `slug` | The entry. Required. |
| `url_sursa` | The address of one active structured source of that entry (`proiecte.json` lists it in `surse_structurate`). A row for another address is an error. Required. |
| `nume`, `cale` | The name and the locator of the field, as in `campuri.csv`. Required. The same `url_sursa`, `rol`, `cale` and `nume` twice is an error. A field that a reader already gives is an error too. |
| `rol` | A field role: `camp-date`, `dimensiune`, `parametru-api`, `corp-cerere`, `camp-raspuns`, `model-de-date`, `camp-dictionar`, `coloana-sql`, `camp-model`, `cod-enumerare`, `camp-exemplu`, `masura`, `camp-folosit-de-pagina` or `colectie-cu-chei`. Required. |
| `tip_declarat` | Empty, or one or more of `string`, `integer`, `number`, `boolean`, `null`, `object`, `array`, separated by `\|`. The editor writes the type that the source declares, never one that the editor infers. A type that is not in the list goes into `descriere`. |
| `unitate`, `descriere`, `nota` | Free text. `nota` is a note of the editor. It never reaches the site. |
| `fragment` | The evidence. A text that occurs in the retained body (or snapshot) of `url_sursa`. Required. A line end `\r\n` is read as `\n`. |

`inventory.py` reads the file in every run. It adds each row to the field records of its source. The record goes after the records of the readers.
The merge runs before the profiles count the fields and before a group selector is matched. The record has `stare_tip` `adaugat-de-editor`, `pointer` `campuri-editor.csv:LINE` and `dovada_editor` `{sha256, text}`.
`sha256` is the hash of the retained text in which the fragment occurs. `text` is the kind of copy (`sursa`, `documentatie` or `cache`, as for the evidence of the groups).
The generated files never hold the fragment.

A run drops the editor records of the earlier run first. So a replay gives the same bytes. An empty file gives the bytes of a run without the file.
The record belongs to the source. Every entry that shares the source shows the field. To retire a source, remove its rows first.

- **The fragment must occur.** A fragment that is not in the retained text is an error. A row for an unknown source is an error too. The run then stops before it writes anything.
  A fresh clone has no `surse/`. For such a source the field is kept with `dovada_editor` `{sha256: null, text: null}` and a warning. It is not verified.
- **`inventory.py --check`** reads the file and checks the columns, the empty cells, the code lists, duplicates and the owner of the source. It compares the file with the editor records of `seturi-date.json`.
  It finds each fragment again in the retained text of the recorded kind and compares the hash. It prints a line: "N fields added by an editor: V fragments found with the recorded hash, U in local bodies that are unavailable and not verified".
  A text that is absent is unavailable. It is never verified. A changed hash, a hash that was never recorded while the text is at hand, and records that do not follow the file are errors. Each tells the editor to run `inventory.py --offline`.
- **`validate.py`** checks the form without a retained body, because CI has none. It checks the columns, the required cells, the code lists, the slug, the address, duplicates, and the owner of the source by `proiecte.json`.
- **A source with persons.** A row may name a source that has the mark `persoane`. The record then keeps the keys of the editor (`descriere`, `unitate`, `nota_editor`, `dovada_editor`) besides the allowed keys.
  The merge looks for every identifying value of the retained body in the cells of the row (`inventory_persons.identifies`). It makes no exception for a value that an unmarked body holds too.
  It refuses the row and prints a fingerprint, never a value. The file is in the scope of the leak check of `--check`.
- **The site.** The field browser and the page `/date/<slug>/` label such a field „adăugat de editor” (`basis` `editor` in `inventar/<slug>.json`). A group selector matches it like any other field.
  No form of the review interface writes the file yet (see the backlog).

**Credentials.** A public page can embed a credential in its script. The fetcher masks values of the shape of an Airtable personal token,
or of a quoted `api_key`, `token`, `secret`, `password` or `bearer` value of 16 characters or more, in HTML and script bodies, before the body is stored or hashed.
`redactari` counts the masked values. The inventory never uses a credential that a page contains.

**Bounded reads.** `--probe URL ...` (needs `--lot`) fetches into the source cache and changes no record. `--sample-bytes N` asks for a byte range and keeps at most N bytes;
the body ends at its last complete line and the source carries `partial: true`, and its hash is the hash of the sample. A response over 2,000,000 bytes is `raspuns-prea-mare` and has no body,
unless the specification of the source sets `max_octeti`.
A CSV file over 2,000,000 bytes is read with a range read of about 200,000 bytes: the header and the first rows. The `csv` reader needs the header only, so a body that ends inside a row
(a saved copy, or a cut quoted cell) gives the same fields as the whole file; the fetcher already drops the last partial line. The source keeps `partial: true` and `completitudine` `partial`; `limita_atinsa` stays false, because the field list is the whole header.
`scripts/render_pages.py` (optional, PEP 723, needs Playwright's Chromium) opens a page once, records the same-site fetch and XHR requests (`cereri_date`, `corpuri_pastrate`, `corpuri_omise`),
and stores up to six JSON or CSV response bodies of 200,000 bytes or less as sources with `via: browser`. It never clicks, types or submits.
The server may refuse a plain request for an address that the browser reached; the helper does not work around that refusal. Browser rows in the request log have `cache` `browser`.
A page that lists natural persons must leave no name in a tracked record. `render_pages.py --fara-text` keeps `text_randat` as `null` in the capture and adds `text_lungime` and `text_sha256` (the length and the SHA-256 of the text
that it would have kept). The controls (`controale_vizibile`) and the data requests (`cereri_date`) stay in the capture. A render specification (`adaugari/*-randare.json`, or a file named with `--spec`) that has
`persoane: true` and `locate.pagina` equal to the requested page makes the render use the option. A wrong value for the mark, or a file that is not a list, stops the render before the browser starts.
Without the mark and without the option the capture keeps the page text.

**Browser captures (`randare/` and `capturi/`).** A render produces two files.

- The *capture* is the full render record (`versiune` 1: page text, title, controls, requests, omitted bodies). It is the original evidence. It lives in `inventare/capturi/<sha256>.json`,
  an ignored folder. The name is the full SHA-256 (hex) of the bytes of the file: UTF-8 JSON, indent 2, non-ASCII characters kept, one final newline. A capture is never rewritten.
  A repeat render of the page makes a new file with another hash; the old file stays, and the manifest lists its hash in `capturi_anterioare`.
- The *manifest* is the tracked file `inventare/randare/<slug>-<hash>.json` (`versiune` 2). Allowlisted keys only: `proiect`, `url_cerut`, `url_final`, `stare`, `http_status`, `randat_la`,
  `motiv`, `gazda_interzisa`, `text_lungime`, `text_sha256`, `controale_numar`, `cereri_date` (each with exactly `metoda`, `url`, `tip_resursa`, `http_status`, `content_type`, `octeti`),
  `corpuri_pastrate` (URLs), `corpuri_omise` (URLs), `captura` (`algoritm` `sha256`, `sha256`, `octeti`, `fisier`, `reprezentare`) and `capturi_anterioare`.
  It holds no page text, no title, no control and no response value. The order of `cereri_date` is the order in the capture, so `/cereri_date/N` locators keep their meaning.
- A legacy record (`versiune` 1) in `randare/` holds its data inline. `inventory.py` still reads it, and counts it as `legacy`.

States, in `inventory.py --check`: a manifest is *valid* (its form is right), *verified* (a local capture has the recorded hash and agrees with the manifest in every derived key),
or *unavailable* (no capture in this checkout; reported, not counted as an error). A capture with other bytes than the recorded hash, or one that disagrees with its manifest, is an error.
`--strict-snapshots` fails when any original is unavailable. The check prints the manifests, the verified originals and the unavailable originals as separate counts.

Retention: the owner keeps `inventare/capturi/` on the machine that rendered the pages (back it up like any local data). Git history before the migration of 2026-10-31 still holds the old records.
A hash verifies bytes that exist; it does not rebuild bytes that are gone, and a later visit to the page cannot repeat the observation. Another checkout cannot verify an original until the owner
gives it those exact bytes. Restore: `python3 scripts/inventory.py --restore-capture FILE ...` copies each file into `capturi/` when its SHA-256 is recorded in a manifest (no network, no credentials).
Migration: `python3 scripts/inventory.py --migrate-captures [FILE ...]` keeps the exact bytes of each legacy record in `capturi/`, reads them back, and then replaces the record by its manifest
(without FILE: every legacy record that Git tracks; untracked records stay as they are). Repeating it changes nothing. `scripts/inventory_captures.py` holds the format.

**Specification files (`adaugari/`).** `inventory.py --add-sources-file` reads `adaugari/*.json`: the investigation inputs. A specification names the project, URL, method, parent, a
`locate` or `repo` request for the discovery locator, `dovezi` for further locators, `citire`, `nota`, the mark `persoane` and the size exception `max_octeti`. Replaying the files from complete caches gives the same registry.
A replay also updates a registered source: the `citire` and the `dovezi` of the file replace the registry values when they differ (history event `locator-completat` for a locator).

`max_octeti` (an integer; since 2026-11-23) lets one source exceed the limit of the response. Without it the limit stays `collect_docs.MAX_BYTES` (2,000,000 bytes).
With it the limit of that source is its value, and no other request changes. The value must be above 2,000,000 and at most 10,000,000 (`collect_docs.HARD_MAX_BYTES`). Any other value,
and any value that is not an integer, is an error of the run, of `--check` and of the state check: the run stops before it requests or writes anything.
The registry record keeps the value (`max_octeti`), so a refresh (`--force-url`) uses it. Choose a value a little above the measured size of the page, not the cap.

The documentation collector keeps the pages that an earlier run collected and a later run cannot collect again. The page stays and
gains `ultima_incercare` (`fetched_at`, `state`, `http_status`, `error`). A page collected again replaces its earlier copy.

Type evidence remains distinct:

- `declarat-in-schema`: a property or parameter in a published schema. A missing declared type stays empty.
- `declarat-in-metadate`: a dataset dimension declared in live metadata. Semantic types do not assert its storage type.
- `observat-in-esantion-json`: a type observed in sampled values, including nulls. It is not a type contract.
- `neprecizat-in-antet-csv`: a CSV header; its storage/logical type remains unknown. Identifier values are not coerced to numbers.
- `control-html-candidat`: a visible HTML control, which may be a generic search or newsletter field.
- `adaugat-de-editor`: a field that an editor added by hand with its evidence (see "Fields added by an editor").

Field records are paths scoped to a source. They are not a count of independent business variables.
Two representations of the same dataset can expose overlapping fields; this pass does not assert their equivalence.
Extraction bounds are 2,000 fields per source, seven nested levels and 25 sample elements per JSON array.
`limita_atinsa` marks a field or sample limit. All results remain partial even when no limit was reached.
Endpoint contracts describe permitted requests and responses; reading a contract does not execute or verify every operation.

`--check` makes no requests and rewrites nothing. It checks source hashes, source IDs, JSON pointers, CSV headers,
explicit schema types, source references, control-list hashes and control attributes. Local snapshots are required.
A new checkout needs `collect_docs.py --force` and `inventory.py --force` before the regenerated inventories can be checked.


### Coverage export and report

`scripts/inventory_report.py` writes `observatii/inventare/acoperire.csv` (one row for each catalogue entry, hidden entries included) and the readable report `docs/reports/inventory-expansion.md`.
`--check` compares both with a fresh computation. The hand-edited input is `data/taxonomy-v2/inventar-note.json`: limits, blockers and next steps of each entry, the narrative of the report and the verification results.
The keys `lot_c2` and `retea_c2` hold the narrative and the network summary of batch C2; the notes of its entries also carry `blocaj_en` (the blocker, in English, for the report).
The key `selectori_candidati` (present only while a candidate exists) lists the candidate members of reviewed groups; see "Local review interface".
The export keeps fields, business groups, declarations, observations and unknowns apart. A raw field total is never the progress measure.

| Column | Meaning and denominator |
| --- | --- |
| `slug`, `tip_entitate` | The entry and its type in the catalogue (`proiect`, `resursa`, `publicatie`, `organizatie`). |
| `investigat_in_lot` | The collection lots that touched the entry: `C` (the primary batch), `B` (INS metadata attached), `B2` (a source added for a named gap), `C2` (the three active projects of public-sector data), `D` (twelve entries of „De analizat” with the strongest signals), `S` (a page that the owner saved by hand), `baza` (fields from the first pass only). Empty: not investigated. |
| `stare_investigare` | `cu-surse-structurate` (at least one parsed source), `blocat` (sources only failed, or the notes file records a blocker for an entry that has no source record: a host that refused every request), `in-afara-ariei` (organisations: the finder lists projects and resources). Another entry has no source record. If it is in scope and a collection lot touched it (a lot code in `investigat_in_lot`) without finding a usable source or a recorded blocker, its state is `investigat-fara-surse` (the lot looked and found no public structured source; a person's export or schema could help). If it is in scope and no lot touched it, its state is `neinvestigat-in-lot`. If it is out of the scope of the variable inventory (see "Scope of the variable inventory"), its state is the reason: `inactiv` (status `offline` or `arhivat`), `fara-date` (`relatie_date` `fara-date`) or `neevaluat` (an empty `relatie_date`). `neevaluat` is an internal state for editors: the public pages count an empty value as `fara-date` (see "Scope of the variable inventory"). An entry with a parsed or a failed source keeps `cu-surse-structurate` or `blocat`, whatever its scope: the evidence stays. |
| `surse_structurate` | Parsed structured sources in the profile. A source that several entries share counts for each. |
| `campuri_din_surse` | Source-scoped field records of those sources. They are paths, not independent variables. |
| `concepte_propuse` | Distinct proposed groups that contain at least one field of the entry. Empty when there is no source. |
| `campuri_cu_definitie` | Fields whose own record has a description that the source declares (schema text, a docblock, a dictionary table cell, a comment). Catalogue text and group definitions are not counted. |
| `campuri_cu_tip_declarat` | Fields with a declared type (schema, code). |
| `campuri_cu_tip_observat` | Fields with types observed in sample values or in the written form of table cells. |
| `masuri_cu_unitate`, `masuri_fara_unitate` | Semantic measures only: a field with the role `masura`, a dictionary-table row, or a member of a group in the category `masura` or `iesire-derivata`. A measure has a unit when the field declares one or the matching selector has a unit fact with evidence. Generic fields are not measures. Empty (unknown) when the entry has no source. |
| `surse_cu_provenienta_verificata` | Active registry records with a known discovery locator that holds a page hash, a git blob hash or a recorded profile value. `inventory.py --check` verifies the locators when the snapshots exist. |
| `limite`, `blocaj`, `urmatorul_pas` | Romanian notes. Limits come from the notes file and the source flags (`partial`, `limita_atinsa`, a failed refresh). A blocker is also filled from a failed source. `urmatorul_pas` is empty for `fara-date`, `inactiv`, `in-afara-ariei` and for a hidden entry. For `neevaluat` it asks the editor to set `relatie_date`, because the entry stays out of `/date/` until there is a value. The notes file may set it for one entry. |

An empty cell means unknown. A zero means that the count was made and found nothing.

### Proposals for the relation to data

`observatii/inventare/relatie-date-propuneri.csv` holds a proposal of `relatie_date` for each project and resource (hidden entries included). A person writes it once from the repository's own evidence: `formate`, `functionalitati`, `descriere`, the cached page text, `profil.csv` and the inventory. No request is made. No script reads it. The owner decides, and only then does a value reach `intrari.csv`.

| Column | Meaning |
| --- | --- |
| `slug` | The entry. |
| `nume`, `url` | Copies of the entry's name and address from `intrari.csv`, to help the owner open the site. |
| `pagina` | The entry's page on the public site; empty for a hidden entry. |
| `propunere` | A code of the list `relatie_date`, or empty when the evidence does not settle it. An empty value means: not assessed. |
| `baza` | One sentence that names the evidence. |
| `incredere` | `mare` (direct evidence: an accepted source, extracted fields or page text that says it), `medie` (the description or the page implies it) or `mica` (thin evidence; always `mica` when `propunere` is empty). |

### Explorer inventory preview

`build.py --with-inventory` reads inventory metadata and writes `/date/`, `/date/lista/` and `inventar/*.json`.
The flag requires taxonomy v2. It does not change editorial acceptance. The Pages workflow uses it since 2026-10-26, so the public site
shows the inventories; a build without the flag removes `date/` and `inventar/` from its site directory.
A source whose data sets all declare the same licence carries `licence` (`name`, `url`, `attribution`), and the field browser credits it. So does a Datasette listing that declares a licence (`baza.licenta`; the attribution is `Sursa: ` and the declared source).

- Each relevant item gets `inventory`: field/parameter count, source count, field examples, search keywords,
  documentation links, the original declaration count (`positions`), and `partial=true`.
- Structured fields are written to `inventar/<slug>.json`, loaded only when the visitor opens the field browser.
  Those payloads hold source URLs, field descriptions, declared or observed types, units, roles, references and operations.
- Repeated API parameters with the same source, type, description and location share a display row.
  The row keeps its individual references and operations. Other field records remain distinct.
- Declared extras enter the payload when present: `enum` (declared alternatives), `formula`, `group`, `period`, `rows` (the row count of the table of a field in a Datasette listing), `value`, `line`, `expression`, `required`.
  A source adds `dataset` (code, name, update date, period, geographic levels, declared units, dimensions; the interface says that INS metadata comes from a mirror),
  `partial` (read as a bounded sample), `viaBrowser`, `savedByOwner` (a copy that the owner saved by hand) and `refreshFailed`.
- The URL of a Google Sheet tab ends in `export`, so the title of such a source comes from the page of the same project that lists it (format `html-lista-seturi`):
  `Foaie Google · <title of the data set>`, and, when the data set links several tabs, `· <label of the link>` (the text after the link, or its text). A tab with no such page keeps the title of its format.
- **Data set facts.** A source that declares facts about its data sets carries `facts` (`basis`, `sets`, `schema`), and the metadata of INS keeps `dataset` (as above, with `basis`). `basis` is the public word for the basis `declaratie-directa`: „declarat”.
  The one list of public words is `inventory_concepts.PUBLIC_BASIS_LABELS`. The finder reads it from `inventar/index.json` (`factBasis`), and the payload and the page carry the word that the build writes. No script keeps a copy.
  The review interface (a local tool) keeps its own, more exact labels in `inventory_concepts.BASIS_LABELS` („declarație directă”). A fact is shown only when the source declares it (a basis `declarat-in-pagina`, `declarat-in-metadate` or
  `declarat-in-lista`); a value that an API computed or that the inventory counted is not one, and a source with persons has none.
  `sets` come from a page of described files (format `html-lista-seturi`, key `seturi`): `title`, `category` (the category and the subcategory), `description` and `reports` (`text`, `url`; only an http or https address).
  `schema` come from a page with schema.org `Dataset` (format `js-literale`, key `seturi_ld`): `name`, `period`, `licence` (`name`, `url`) and `basedOn` (`isBasedOn` addresses). The creator, the editor, the keywords and the measured variables stay out.
  A description is cut at 300 characters in the payload (a word boundary and „…”); the page `/date/<slug>/` keeps the whole text. A page of sets has no field of its own, so it is listed as a source only because it declares facts.
  The field browser shows them in a block „seturi de date declarate de surse”, under the source.
- A field that an editor added (`stare_tip` `adaugat-de-editor`) has `basis` `editor`; the field browser labels it „adăugat de editor”.
- `inventory.page` (`date/<slug>/`) is set for each entry that has a variables page; the panel „Date & metodă” shows the link „Toate variabilele” when it is set.
- HTML control candidates, raw snapshots, hashes, browser request dumps and network diagnostics do not enter the preview payload.
- Documentation-only entries link their collected first-party pages. Entries with no inventory evidence get no marker.

`inventory_site.py` supplies this projection. `check_inventory_preview.py` checks lazy loading, field/main search,
source/role selection, partial labels, CSV unknown types, retry recovery, inert descriptions and narrow layouts.

A card (`datasets` in `data.json`) goes first in the panel „Date & metodă”; the count, the examples and the field explorer stay below the link „Vedere tehnică”. In this section a „document citit” is a file that the inventory read; the card names the data set (see `fise-date.csv`).

### Local review interface

`scripts/review_ui.py` is a local tool (stdlib only, never published; `build.py` copies none of it). It reviews three queues in a browser and writes the repository files.
Git is the audit trail: the tool never commits, and its page shows `git status`, `git diff --stat` and the commands to run next.

```sh
python3 scripts/review_ui.py [--port 8790] [--data-dir data/taxonomy-v2/integrare]   # then open http://127.0.0.1:8790/
```

| Queue | Items | Files written |
| --- | --- | --- |
| Providers | `revizuire.csv` items with `camp=surse_date` (D132 and later) | `integrare/revizuire.csv`, `integrare/relatii.csv` |
| Variable groups | The groups of `inventar-concepte.json` and their members (selectors) | `data/taxonomy-v2/inventar-concepte.json` |
| Candidate members | The candidates of the list `selectori_candidati` in `data/taxonomy-v2/inventar-note.json` | `inventar-concepte.json` and `inventar-note.json`, together |

Provider decisions follow the rules of [relatii.csv](#relatiicsv) and [revizuire.csv (v2)](#revizuirecsv-v2). The note field is required; the tool writes one line.

| Action | Item | Relation row (`relatii.csv`) |
| --- | --- | --- |
| Accept | `acceptat`; `decizie_editor` = `Acceptat <date>: <note>` | The row named in `propunere` (`L132: …`) becomes `acceptat` with `camp_sursa=surse_date`, `valoare_sursa=<evidence URL>` and the confirmed provider name. Without such a row, a `date_din` row with the next free `L` id is appended, and `decizie_editor` says `Acceptat <date> (rând L147): <note>`. |
| Reject | `respins`; `Respins <date>: <note>` | A linked row becomes `respins`. A row that this item appended and no commit holds is removed; a committed one becomes `respins`. |
| Defer | `amanat`; `Amânat <date>: <note>` | A linked row stays (or goes back to) `propus`. |
| Duplicate | `tehnic`, empty `decizie_editor`, `motiv` = `Duplicat: D153. <note> Motiv inițial: <old motiv>` | The other item must exist, differ from this one, belong to the same project and not be a duplicate itself. An acceptance of this item is withdrawn. |
| Reset | The item is put back to its value at `HEAD` | The linked row is put back to `HEAD`; a row that this item appended and `HEAD` lacks is removed. |

The tool refuses a second accepted source with the same name for one project. It never edits `propunere`, and it edits `motiv` only for a duplicate.
Group decisions: `Revizuit`, `Resping` and `Amân` need a note. `Revizuit` also needs every member `confirmat` or `exclus`, one `confirmat` member, and an explicit tick
for each statement whose basis is `deductie-din-dovezi`. A member changes only while its group is `propus` or `amanat`; `Resetează` puts the group and its members back to `HEAD`.

Candidate members. A batch proposes a selector for a reviewed group as a candidate: an item `{grup, selector}` in the list `selectori_candidati` of `inventar-note.json`.
A reviewed group cannot hold a member that the owner has not confirmed, so the selector waits in the list. The tool adds two keys to a candidate, after `grup` and `selector`:
`stare` (`propus` | `exclus`; a missing key means `propus`, that is open) and `nota_editor` (text; `exclus` needs it). The tool never writes `confirmat` there: a confirmed candidate leaves the list.

| Action | `inventar-note.json` | `inventar-concepte.json` |
| --- | --- | --- |
| Confirm (the note is optional) | The candidate leaves the list. The key `selectori_candidati` leaves the file when the list is empty. | The selector is appended to the `selectors` of its group with `stare` = `confirmat` and, when the note is not empty, `nota_editor`. The group keeps its `stare`, `decizie_editor` and `data_revizie`. |
| Exclude (the note is required) | The candidate stays in the list with `stare` = `exclus` and `nota_editor`, so that a later batch sees the refusal. It leaves the open queue. | No change. |
| Reset | The candidate goes back to its value at `HEAD`, in its place. A key that left the file returns where `HEAD` had it. | A member that the confirmation added leaves its group. |

The page lists the candidates in one queue, with the label of the group on each. Its detail shows the group (label, definition), the selector (projects, names, path, source, role, context),
how far the selector reaches in the retained inventory, the pinned facts with their evidence, and the confirmed members of the group, for comparison.
A candidate is identified by its place in the list and the first 12 hexadecimal digits of the SHA-256 of its group and its selector (`#candidat/3-ab12cd34ef56`).
A request with an old place or hash gets HTTP 409, so that a stale page never decides another candidate. A decision writes both files together, atomically, with the byte-stable writer.
An open candidate is a validation error (`validate_candidates`) when its group does not exist, is not `revizuit`, or already holds the selector. The page shows the error, and Confirm refuses it (HTTP 422).
An excluded candidate is history: nobody checks it against its group. Like every write, a decision that would make a new error is refused; this includes a reset that would bring back an error of `HEAD`.
A candidate that the owner confirmed and no commit holds stays in the queue as `confirmat`, in its place at `HEAD`, so that Reset can undo the confirmation. The tool finds it from the difference between `HEAD` and the working tree.
After a commit it leaves the queue for good. Reset works only while no commit holds the decision.
The check panel counts the open candidates. A candidate does not change the public build until it is confirmed, so the panel's list of accepted providers stays as it is.

Every write reads the file, applies one decision, validates the result (`taxonomy_v2.check` with the publication gate; `validate_concept` for each group; `validate_candidates` for the candidate list) and replaces the
file atomically. New errors refuse the write. The request carries the SHA-256 of each file that the page loaded; a different hash on disk (an editor, a Sheet pull, `git checkout`)
refuses the write. A file that does not load and save back byte for byte (BOM, line ending, quoting, indentation, final newline) is refused, never rewritten.
Every request needs `Host` = `localhost` or `127.0.0.1` with the server port; a POST also needs the per-process token that the page carries (else HTTP 403). The server makes no network request.
The evidence panel reads the retained copies that `inventory.py --check` reads (`surse/`, `documentare/pagini/`; both stay out of git). `verificat` needs a recorded hash that matches the retained text
and the fragment in it; `schimbat` means the hash differs; `indisponibil local` means no copy; `fără amprentă` means the item records no hash (shown, never called verified).
The check panel runs `validate.py --publication`, `inventory.py --check` and `inventory_report.py --check` in subprocesses, and shows the accepted providers at `HEAD` against the working tree.
`inventory_report.py` counts provider items, groups, members and candidates by state. Section 5 of the report lists only the open candidates, counts the excluded ones in one line,
and names a candidate that a batch proposes again after the owner excluded an equal one (the same group, projects, names, path, role and source; the text of `context` does not count).

### Scope of the variable inventory

An entry is in scope of the variable inventory when all three conditions are true:

1. Its `kind` is `proiect` or `resursa`.
2. Its built status is not inactive (`offline` or `arhivat`). This is the group `inactiv` of `STATUS` in `site/app.js` (`isInactive`).
   The built status is the status that `build.py` writes: the editor's `stare`, else what the profiler saw (`common.status_of`).
3. Its `relatie_date` is `date-publice`, `date-proprii` or `calcul`. An empty value and `fara-date` both leave the entry out (owner's decision of 2026-10-26).

One rule serves all places: `common.inventory_exclusion(kind, status, relation)` returns the reason, or an empty string when the entry is in scope.
The reasons, in the order in which the first one that applies wins: `in-afara-ariei` (an organisation), `inactiv`, `fara-date`, `neevaluat` (an empty or unknown value).
So an inactive entry is counted as inactive, whatever its `relatie_date`. `inventory_site.scope_reason(item)` applies the rule to a built item.

The public pages show two groups of the relation to data, not the five states (owner's decision of 2026-10-26, brief section 9). `common.DATA_GROUPS` defines them once:

| Group (URL value) | Label | Codes |
| --- | --- | --- |
| `cu-date` | Lucrează cu date | `date-publice`, `date-proprii`, `calcul` (`common.IN_SCOPE_RELATIONS`) |
| `fara-date` | Fără date | `fara-date` and an empty value |

`common.data_group(relation)` gives the group of a value. A code that `valori.csv` does not list is `fara-date`.
`common.public_reason(reason)` turns the reason `neevaluat` into `fara-date`; so the public pages name two reasons, without data and inactive.
The coverage export keeps `neevaluat` as a state for editors. `build.py` writes the groups to `vocabulary.dataGroups`, and `site/app.js` reads them there.
Python and the browser therefore share one definition. The tests keep it in step with the rule:
`test_taxonomy_v2.py` checks that each code, and the empty value, belongs to one group, and that the group `cu-date` is exactly what `inventory_exclusion` keeps in scope.
`test_inventory_site.py` checks that `site/app.js` holds no code literal. `check_data_finder.py` checks that `?dat=cu-date` lists the same entries as the finder on each tab.
`common.inventory_scope(entries, root)` applies it to catalogue entries with the status of `profil.csv`; a v1 root has no `relatie_date`, so every entry counts as in scope there.

| Place | What the rule does |
| --- | --- |
| `build.py --with-inventory` | `publish_finder` and `publish_overview` list only entries in scope: `inventar/index.json`, `/date/` and `/date/lista/`. The explorer is not limited by the scope: `publish_preview` writes `inventar/<slug>.json` and the key `inventory` of an item in `data.json` (the markers and the "Date & metodă" panel) for every entry that has fields or documentation links, organisations and entries without data included (owner, 2026-10-27). |
| `inventar/index.json` | `leftOut`: `{fara-date, inactiv}`, each `{proiect, resursa}`, the number of projects and resources that the finder leaves out. `fara-date` is the group without data (the code and an empty value together) and counts active entries. `inactiv` counts every inactive project or resource. An organisation is never counted. |
| `/date/` | A line in the footer says how many entries the finder leaves out, by the two reasons, with links to the explorer. |
| `/date/lista/` | The section "Lăsate pe dinafară (N)" gives a count for each of the two reasons and a link to the explorer for each kind: `?dat=fara-date` and `?st=inactiv` (and `?k=resursa&…` for resources). The note "Lipsa câmpurilor nu înseamnă lipsa datelor" stays with the entries that are in scope and have no fields. |
| `inventory_report.py` | The states `inactiv`, `fara-date` and `neevaluat` of `stare_investigare` (see the coverage export). |
| `collect_docs.py`, `inventory.py` | Without `--only`, a run skips the entries that are out of scope and prints how many it skipped, by reason. Their records and evidence stay as they are. `--only SLUG` runs the entry and prints `NOTE: SLUG is out of the variable inventory (reason)`. An explicit `--add-source` or `--retire` always runs its entry. An entry with no tracked record still gets one. |

The retained evidence of an entry out of scope stays in `observatii/`: only the public output leaves the entry out.
When an editor sets `relatie_date`, the entry returns at the next build, and the next default run of the collectors includes it.

The explorer has two facets under "Mai multe filtre", in the pattern of `ent` (comma-separated values, OR within a facet):

- `dat` ("Date"): the two groups of the table above. `?dat=cu-date` shows "Lucrează cu date" and `?dat=fara-date` shows "Fără date". An organisation has no code, so the facet has one option on the organisation tab and is not offered there.
  `dat=cu-date` lists the same entries as `/date/` on each tab. The four codes are not facet values. A bookmark with one of them, or with `neevaluat`, lists nothing (no such URL was ever published).
- `st` ("Stare"): the status groups `activ`, `inactiv` and `neconfirmat`. Inactive entries stay hidden by default (`ina`). When `st` selects `inactiv`, they show without `ina=1`,
  and the option "Ascunde proiecte inactive" is off and disabled. The counts of the `st` options ignore the hiding of inactive entries, so `inactiv` shows its number.

Old URLs keep their meaning: `ina=1` still adds inactive entries, and the older parameter `s` (a status group, kept for URLs) still filters as before.

### fise-date.csv

`data/taxonomy-v2/integrare/fise-date.csv` holds the data-set cards (spec: `docs/specs/data-set-card.md`). A person edits it; it is not a tab of the Google Sheet. One row for each pair of entry and data set.
A data set is one body of data from one provider that the entry uses. A document read by the inventory is not a data set. `pachet.json` declares the file (`local_files`, `headers`).
The file has a header and no row until the pilot cards are made. `scripts/common.py` holds the constants (`CARD_COLS`, `CARD_IDENTIFIERS`, `CARD_BASES`, `CARD_STATES`) and the loader `load_cards`; `scripts/data_cards.py` holds the checks and the build payload.
A list cell uses `|` between items.

| Column | Meaning |
| --- | --- |
| `id` | The card: `S001`, `S002`, … Unique. Never reused. |
| `slug` | The entry. A `slug` of `intrari.csv`. |
| `set` | The name of the data set in Romanian, as a visitor says it. Required; about 80 characters at most. |
| `furnizor` | A `furnizor` id of `furnizori.csv` with `stare` `acceptat`, or `autor` for the data that the entry makes itself. |
| `inregistrare` | What one record describes: „o achiziție directă”. Required for `acceptat`. |
| `granularitate` | The record grain as a code of the list `granularitate_set`. Optional. |
| `perioada` | `2007–2025`, `2019–` (still updated), one year, or empty. Empty means „nedeclarată”. Never a guess from the fields. |
| `acces` | Codes of the list `acces_set`, with `\|` between them. |
| `url_acces` | One address for each access code, in the same order, with `\|` between them. An empty item is allowed (a `web` access at the address of the entry). An empty cell means no address for any code. |
| `identificatori` | Items `cod:rol`. `cod` is `cui`, `siruta`, `euid`, `cpv`, `caen` or `local`; `rol` is a code of `rol_identificator`. A local identifier is `local:<namespace>` and takes the namespace id of the structure recipe of the entry (it has no role). |
| `variabile_cheie` | At most six items. Each is a group id of `inventar-concepte.json` that reaches a field of the entry (the rule of `inventory_site.group_hits`), or `<sursa_id>#<cale>` of a row of `observatii/inventare/campuri.csv` for the entry. |
| `nota_metoda` | How a derived value is calculated, or another warning. Optional. |
| `dovada` | One or more URLs where a person can check the card. Required for `acceptat`. |
| `baza` | `declarat` (the project or the provider says it), `observat` (seen in a document read or in a recipe) or `editorial` (a person's reading of several pieces of evidence). |
| `verificat_la` | The ISO date of the last editorial check. Required for `acceptat`. |
| `stare` | `propus` or `acceptat`. Only the owner sets `acceptat`. The build shows only `acceptat` rows. |
| `nota` | Free text for editors. Not published. |

`validate.py` reports as errors: a missing or unknown column; an `id` that is invalid or twice; an unknown `slug`; an entry out of the scope of the inventory (an organisation, an inactive entry, or one without a `relatie_date` of `date-publice`, `date-proprii` or `calcul`);
a missing `set` or `furnizor`; a `furnizor` that is not accepted and not `autor`; a code outside its list (`granularitate`, `acces`, `cod` and `rol` of `identificatori`, `baza`, `stare`); `url_acces` and `acces` of different lengths;
an address that is not an http or https URL; a `local` identifier whose namespace is not in the recipe of the entry (or an entry with no recipe); more than six key variables, or a key variable that does not exist for the entry;
an `acceptat` row without `inregistrare`, `dovada` or `verificat_la`; a `verificat_la` that is not an ISO date.
Warnings: no `date_din` relation of the entry to the provider, or only a `propus` one; a derived variable (`categorie` `iesire-derivata`) in `variabile_cheie` without `nota_metoda`; `verificat_la` older than 365 days; a `set` over 80 characters; a `perioada` that is not a year, a range or empty.
`validate.py --publication` fails on every error.

On the pages: the entry page shows the cards in „Date & metodă” and, under them, the link „Vedere tehnică: N câmpuri din M documente →”. `/date/<slug>/` shows „Seturi de date” first and puts „Pe familii” and „Pe surse” under „Vedere tehnică”.
The finder `/date/` shows one line for each card (set, provider, access, identifiers). An entry without an accepted card has the pages that it had before. `entry_page.dataset_card` and `datasetCard` in `site/app.js` write the same card.

### furnizori.csv

`data/taxonomy-v2/furnizori.csv` maps each provider name of `integrare/relatii.csv` (rows with the predicate `date_din`) to a normalised provider. A person edits the file.
It belongs to the package, like `inventar-concepte.json`: the build reads it from the folder above the data root. `scripts/common.py` holds the constants (`PROVIDER_COLS`,
`PROVIDER_TYPES`, `PROVIDER_STATES`, `PROVIDERS_FILE`) and the checks (`provider_problems`, `provider_table`). The encoding, separator and quoting are those of the other CSV files.

| Column | Meaning |
| --- | --- |
| `nume_sursa` | The name exactly as `relatii.csv` spells it (`obiect_literal`, or `obiect`). One row for each name. |
| `furnizor` | The id of the normalised provider (kebab-case). Rows with the same id are one provider. |
| `nume` | The display name of the provider. One `nume` for each `furnizor`. |
| `nume_scurt` | The short name for the headers of the matrix on `/date/furnizori/`, optional. One `nume_scurt` for each `furnizor`: write it on every row of the provider or on none. An empty value gives the derived name (`provider_short_name`): (a) the acronym in a bracket at the end of `nume` (2 or more capitals or digits, as in `(INS)`); (b) otherwise `nume` with a leading „Ministerul ” written „M. ”; (c) otherwise `nume`. A bracket that is not an acronym stays. Set it when the derived name is longer than about 24 characters. The page shows the full `nume` in the `title` of the header, in hidden text for a screen reader, and in the list below the matrix. |
| `eticheta` | A short label, optional. The facet „Furnizor” of `/date/` uses it instead of the name (`INS`, `MDLPA`, `Parlament`). The label applies in every state of the row. |
| `tip` | `institutie-publica`, `ue-international`, `ong`, `companie`, `comunitate` or `autor` (the author's own data or collection). One `tip` for each `furnizor`. An empty value is allowed on a proposed row only. |
| `stare` | `propus` or `acceptat`. Only the owner sets `acceptat`. |
| `nota` | Free text, optional. |

The build applies a row only when `stare` is `acceptat` (`provider_table`). A name without an accepted row stays a provider of its own on `/date/furnizori/`, with an unknown type (group „Neclasificat”).
`validate.py` reports as errors: a missing or unknown column, a name twice, a `furnizor` id that is not kebab-case, a code outside the lists, an empty `nume`, one `furnizor` with two `nume`, two `nume_scurt` or two `tip` values, and an accepted row without `tip`.
A name of `relatii.csv` without a row, and a row whose name is not in `relatii.csv`, are warnings. The file is not a tab of the Google Sheet and the review interface has no form for it: the owner accepts rows in bulk, in the file.

### intrebari.csv

`data/taxonomy-v2/integrare/intrebari.csv` holds the example questions of Baby INA (spec: `docs/specs/baby-ina.md`, section 5.2). A person edits it; it is not a tab of the Google Sheet.
An example question is a question that an entry can answer. The index gives it to the entry as reviewed text. `pachet.json` declares the file (`local_files`, `headers`), as it declares `fise-date.csv`.
The file has a header and no row until the drafts of the build are made. `scripts/common.py` holds the constants (`QUESTION_COLS`, `INA_STATES`, `INA_LANGS`, `QUESTION_SOURCES`) and the loader `load_questions`; `scripts/ina_index.py` holds the checks (`question_problems`).

| Column | Meaning |
| --- | --- |
| `id` | `Q001`, `Q002`, … Unique. Never reused. |
| `slug` | The entry. A `slug` of `intrari.csv`. |
| `intrebare` | One question, at most 200 characters, with no personal data. |
| `limba` | `ro` or `en`. |
| `stare` | `propus`, `acceptat` or `respins`. Only the owner sets `acceptat`. The index takes only `acceptat` rows. |
| `sursa` | `editor`, `model` (drafted by a model) or `jurnal` (taken from the call log by a person). |
| `nota` | Free text for editors. Not published. |

`validate.py` reports as errors: a missing or unknown column; an unknown `slug`; an `id` that is badly formed or twice; an empty `intrebare` or one over 200 characters; a `limba` or `stare` outside the list; the same question twice for one `slug` (the check folds case, accents and punctuation).
Warnings: an `acceptat` question of an `ascuns` entry (the index drops it); an `acceptat` question that folds to the same text as a question of `ina/eval/questions.json` (the evaluation must stay independent).

### ina-alias.csv

`data/taxonomy-v2/ina-alias.csv` holds the aliases of Baby INA: other phrases for a topic, a variable group or a provider. A person edits it. It belongs to the package, like `furnizori.csv`: the build reads it from the folder above the data root.
`alternative_ro` of `concepte.csv` stays as it is; the index reads it as accepted aliases of the concept. The file has a header and no row until the drafts of the build are made.
`scripts/common.py` holds the constants (`ALIAS_COLS`, `ALIAS_MAX_WORDS`) and the loader `load_aliases`; `scripts/ina_index.py` holds the checks (`alias_problems`).

| Column | Meaning |
| --- | --- |
| `tinta` | The target: a concept id of `concepte.csv`, `variabila:<id>` for a group of `inventar-concepte.json`, or `furnizor:<id>` for a `furnizor` of `furnizori.csv`. |
| `alias` | A phrase of 1 to 6 words. |
| `limba` | `ro` or `en`. |
| `stare` | `propus`, `acceptat` or `respins`. Only the owner sets `acceptat`. The index takes only `acceptat` rows. |
| `nota` | Free text for editors. Not published. |

`validate.py` reports as errors: a missing or unknown column; a `tinta` that does not exist; an empty `alias` or one over six words; a `limba` or `stare` outside the list; the same folded alias `acceptat` for two targets of the same kind (concept, `variabila` or `furnizor`).
Warning: an `acceptat` alias that is equal to a label that already exists (a label or alternative of a concept, the label of a group, the name or short name of a provider).

### judete.csv

`data/taxonomy-v2/judete.csv` is the list of the 42 counties (the 41 counties and the municipality of București). It is an exact copy, not edited here, of `data/geo/judete.csv` of the sibling project `core-assets`, which leads for places.
Copied from `core-assets` commit `961c4ff` (`961c4ff48278046536b799b846dfd771aaa16fd0`, 2026-11-06, „Add official SIRUTA and RPL data and a GOV2 project map”), file `data/geo/judete.csv`, on 2026-12-04.
Columns: `cod`, `nume`, `nume_ascii`, `siruta`, `resedinta`, `regiune`, `nuts3`. Baby INA reads only `cod` and `nume` (`common.COUNTY_COLUMNS`; `load_counties`). To refresh the copy, copy the new file whole and change this record.
`validate.py` reports as errors: a row count other than 42, a duplicate `cod` or `nume`, and a missing column `cod` or `nume`. It also reports a missing file when the root has `intrebari.csv` or `ina-alias.csv`; a root without those two files stays silent.

### Baby INA index (`site/ina/index.json`)

`python3 scripts/build.py --with-inventory --with-ina` writes `site/ina/index.json` (contract `baby-ina-index/1`; spec `docs/specs/baby-ina.md`, sections 5.1, 5.3 and 6.3). Git ignores the file. The option needs a v2 root and `--with-inventory`
(the index reads the inventory projections for the field names of the variable groups). `scripts/ina_index.py` writes it. It adds no second reader for a file: it uses `public_catalogue`, `load_cards` (through the built items), `provider_table`,
`load_questions`, `load_aliases`, `load_counties` and `inventory_site.group_hits`, and takes `status`, `score`, `since` and `updated` from the built items (`common.status_of`, `score` and `since` of `build.py`).

`--reference-date YYYY-MM-DD` fixes the date that every age-dependent value uses (status, score, `stale`, the age of an entry) for the site and for the index in the same build. The default is the UTC day of the build, the same day as `generated` and as the `generated` of `data.json` (one clock reading for the build);
it is the one field that the clock sets. Two builds from the same files and the same reference date give the same bytes except `generated`.

The index holds accepted facts only: entries with `clasificare_stare` `acceptat` (the index build checks it, so a `propus` entry of a draft root never reaches it, and a hidden entry does not either), accepted cards, accepted `date_din` relations that map to an accepted provider of `furnizori.csv`, confirmed selectors of reviewed groups, and accepted aliases and example questions.
The labels, codes and declared alternatives of the vocabulary come from `concepte.csv`, whatever its `statut` (all concepts are `propus` at present), as the site lists them: every id that an entry carries resolves, a retired concept too. A concept, area, group or provider appears in `vocabulary` when an entry uses it (a broader concept or parent area, also when none uses it).

| Key | Content |
| --- | --- |
| `contract`, `generation`, `generated`, `checked`, `catalogue`, `licence` | The contract name; the first 12 hex digits of the SHA-256 of the index without `generated` and `generation` (keys sorted, compact separators, literal Unicode, UTF-8); the day of the build; the newest `checked` of the entries; the catalogue address; `{id, text, url}` of the licence (spec section 12). |
| `entries[]` | One object for each public entry, sorted by `slug`: `slug`, `kind`, `name`, `tagline`, `description`, `url`, `page`, `status`, `since`, `updated`, `score`, `checked`, `descSrc`, the lists `subjects`, `topics`, `purposes`, `capabilities`, `formats`, `technologies`, `institutions` (concept ids), `coverageLevel`, `areas`, `dataDetail`, `dataRelation`, `providers` (`{id, name}`), `datasets` (the accepted cards, as in `data.json`), `variables` (`{id, fields}`), `access`, `questions` (`{text, lang}`) and `keywords` (the inventory keywords, or an empty string). |
| `vocabulary.topics[]` | `id`, `scheme`, `labelRo`, `labelEn`, `aliases` (`{text, lang}`), `broader`, `entries` (the count of entries that carry the concept in a list above). |
| `vocabulary.variables[]` | `id`, `label`, `definition`, `category`, `family`, `ambiguities`, `aliases`, `entries`. Reviewed groups that reach at least one entry. |
| `vocabulary.providers[]` | `id`, `name`, `short`, `type`, `aliases`, `entries`. Accepted providers that at least one entry has. |
| `vocabulary.accessKinds[]` | `code`, `labelRo`, `labelEn`, `entries`: the codes of the list `acces_set` of `valori.csv`, in file order, and then `mcp`. |
| `vocabulary.areas[]` | `id`, `label`, `type`, `parent`: the areas that an entry uses, and their parents. The label is in Romanian, the only language that `arii.csv` has. |
| `vocabulary.counties[]` | `code`, `name`, from `judete.csv`. |

An item of `access` is the access recipe (spec section 6.3): `kind` (`web`, `fisier`, `api`, `api-cheie`, `la-cerere` or `mcp`), `url`, `dataset` (the card id, or an empty string), `label`, `basis` (`declarat`, `observat`, `editorial` or `legatura`), `automatedAccess`
(`permis`, `interzis` or `necunoscut`), `reason`, `restriction` and `checked`. The sources, in this order: each accepted card (one item for each access code; the `baza` and `verificat_la` of the card; an empty card `baza` reads `editorial`; an empty address stays empty);
each typed link of the roles `api`, `mcp` and `date` (basis `legatura`; `date` is the kind `fisier`; `checked` is empty because nobody tested the link); the `url` of the entry as `web` (basis `legatura`, `checked` of the entry). A link or web item (it has no card) is dropped when an earlier item has the same kind and the same nonempty address. A card item stays: the key of a card item is the kind, the address and the card id, so that two accepted cards with one address keep both items.
`interzis` comes first: the host of the item, else the host of the entry, matches the list of the data root (`colectare-interzisa.csv` in the package folder; a root without the file uses the list of the repository); `reason` is the `motiv` of the list and `restriction` is `{host, date}` of the row (the entry host for an external file of a listed entry). `permis` needs a nonempty address and an accepted card that states `api` or `fisier`.
Every other item is `necunoscut`; its `reason` is empty and its `restriction` is `null`. An address that looks like documentation (`docs`, `openapi`, `swagger`, `redoc` in its path or host) gets the label suffix „, documentație”. No address is built from it.

The tests are in `scripts/test_ina.py` (offline; a temporary package from `scripts/ina_fixture.py`, which gives `build_index` to the tests of the tool layer).

### Cross-project data finder preview

The same flag generates `/date/` and `inventar/index.json`. It adds a navigation link in the explorer preview.
It also generates `/date/lista/`, a static table with one row per project or resource that has extracted fields and one column per family:
a cell names the groups (normalised names) of that family that the entry has. The last column, "Altele", counts the distinct names of fields in no group.
Entries without fields are named once below the table. Only entries in scope are listed (see "Scope of the variable inventory"). Each row links to the variables page of its entry.

**The variables page of an entry (`/date/<slug>/`).** `build.py --with-inventory` writes one static page (no script; the stylesheet, the header and the footer of `/date/lista/`; `<base href="../../">`) for each entry
that is in scope and has field records. An entry out of scope, an organisation and an entry without fields get none, and a slug `lista` is refused (it is the list). A rebuild removes the pages that no entry has any more.
`inventory_site.publish_variable_pages` writes them; the pages carry no value of a data body, no example and no evidence fragment. They show only what the field browser shows: names, paths, types, units, descriptions and groups.

1. The header: the name, the link to the entry (`/<kind>/<slug>/`), the relation to data (the label of `relatie_date`), the number of documents citite („documente citite”) and of fields, and „Inventar parțial”.
2. „Pe familii”: a block for each family that the entry reaches, in the order of `/date/lista/`; in it, each group (its label links to `/date/?variables=<id>`, with its review state) and the fields that match it, as source title and
   path. A field that two groups match is under both. A family without a field has no block. „Altele” lists the fields that match no group. The matching rule is `inventory_site.group_hits`, the one that the finder and the list use.
3. „Pe surse”: a block for each source of `inventar/<slug>.json`, with the title of the field browser, its address, its format, its licence (`source_licence`), when it was read (and a failed refresh), its data set facts and a table of its fields
   (name with the role and the basis, path, type, unit, description, groups). The rows keep the ranking and the folding of the field browser (`rank_field`, `fold_restatements`, `group_api_parameters`). A field of a source with a table
   or class (`grup`) shows it under the path. A field that an editor added shows „adăugat de editor”.

The links inside a page are relative to the base (`date/<slug>/#pe-surse`, not `#pe-surse`, which a `<base>` would send to the explorer). `check_data_finder.py` checks every page against its own payload.
The header of a page also links each provider of the entry to its anchor on `/date/furnizori/` (`#f-<furnizor>`) and each format of its sources to its anchor on `/date/formate/` (`#fmt-<format>`).

**The views by source.** `build.py --with-inventory` writes four more static pages beside `/date/lista/`, with the same stylesheets, the same scope (`scope_reason`), the same note of the entries that the inventory leaves out
(`left_out_section`) and one switcher („Pe familii de variabile · Pe furnizori · Pe formate · Pe licențe · Pe gazde”, `inventory_site.view_switcher`, the current page marked with `aria-current="page"`).
`common.RESERVED_DATA_SLUGS` holds the five names. `validate.py` reports an entry with one of these slugs, and `publish_variable_pages` refuses it. `inventory_views.py` writes the four pages. They show names, formats, hosts, licences and counts, and no value of a data body.
The finder header (`/date/`) links the four pages. The site has no sitemap that lists inventory pages, so there is nothing to add there.

| Page | Groups by | Source of the data |
| --- | --- | --- |
| `/date/furnizori/` | the type of the provider (`PROVIDER_TYPES`, then „Neclasificat”), then the provider by the count of its entries. A matrix of every provider (sorted by the count of entries, then the name) and the entries that use one, in two orientations that are both in the HTML: entries in rows, or providers in rows. The script `site/inventory-tables.js` shows one of them and makes the columns of the matrix, of `/date/lista/` and of `/date/formate/` sortable (class `ov-sortable`, `data-sort`, `data-sort-type="num"`). The matrix frame uses the full width of the window. A part for the entries without an accepted `date_din` relation. The relation to data of each entry is a small label. | `date_din` relations, `furnizori.csv` (accepted rows only) |
| `/date/formate/` | five kinds of format (`FORMAT_KINDS`, `FORMAT_KIND_OF` in `inventory_site.py`; a test fails when a format of `FORMATS` has no kind). A table with one row for each entry and one column for each kind, with the field count of each format; then each format with its entries. | the `format` of each source of `inventar/<slug>.json` |
| `/date/licente/` | the licence name that a source declares (`source_licence`, the schema.org licences of `declared_facts`, the licence of an INS metadata source), then „Licență nedeclarată” last. A name is shown as the source writes it: no normalisation. | the sources of the entries |
| `/date/gazde/` | the host of a source, without `www.`, grouped by registered domain (`inventory_views.host_group`: a short list of two-level suffixes; `github.io`, `vercel.app` and `githubusercontent.com` are platforms and stay as full hosts). Only groups that serve two or more entries; one line counts the entries whose sources are all on a domain of their own. | the `url` of each source |

Not done, with the reason: by discovery method (`metoda`; how the inventory found a source, not a property of the data), provider × variable family (`date_din` belongs to an entry, not to a field), and by period or geographic level
(only seven entries declare them; the explorer has `nivel_acoperire` and `arii_acoperite`).

Counting rule: a field with a non-null `in_contract` restates a record of another source. It stays in `seturi-date.json` and `campuri.csv` as evidence,
but counts, group memberships and the preview use the restated record only (`inventory_state.counted_fields`; in the preview it becomes `also` on that record).
The index includes the projects and resources that are in scope of the variable inventory. Organisations and the entries that the inventory leaves out remain in the ordinary explorer.
Each entry carries its catalogue description, subjects, institutions, accepted providers, inventory summary and proposed variable matches.
The page fetches one discovery index. Results appear in batches of 24. Full per-project fields remain separate.
An ordinary rebuild removes stale draft pages and payloads from a reused isolated output folder.

`data/taxonomy-v2/inventar-concepte.json` is hand-edited. It is separate from generated inventory records. Every group is a proposal for discovery:
membership says that a field plausibly carries the variable, never that two datasets can be joined. A group has these keys:

- `id`, `label` (Romanian), `definition` (Romanian), `categorie`: `identificator`, `dimensiune`, `masura`, `intrare-utilizator` or `iesire-derivata`
  (a value that the source computes). Use a category only when the evidence supports it.
- `baza_definitiei`: how the definition was made. All current definitions are `parafraza-editoriala` (editorial wording). The bases are
  `declaratie-directa` (the source says it), `observatie-esantion` (seen in sample values), `deductie-din-dovezi` (two or more pieces of evidence agree) and `parafraza-editoriala`.
- `dovezi`: evidence for the definition: `{sursa (a source, documentation or cached page URL), text (which retained copy: sursa, documentatie or cache), fragment (an exact text of that copy), sha256 (of that copy when asserted), baza}`.
  `inventory.py --check` finds the retained copy of that kind. A missing fragment is an error. A changed hash is reported as stale: the interpretation must be read again.
  The same address can have a different text in each kind of copy (a page body and its collected text), so a hash is compared only with a copy of the same kind;
  a checkout without that copy reports the evidence as unavailable, never as verified or stale.
- `ambiguitati`: open questions and candidates that are kept out of the group on purpose.
- `selectors`: alternatives; a field joins the group when any selector of its project matches.
- `familie`: the family of the group, an `id` of the top-level `familii` list. Optional; a group without one is listed last as "Altele".

The top-level `familii` list sorts the groups for browsing by what they describe. Each family has `id`, `label` (Romanian) and `descriere`.
The order of the list is the display order. The current families are `identificatori`, `geografie` and `timp` (keys that cut across subjects),
then `firme`, `achizitii`, `populatie-teritoriu`, `mediu`, `alegeri` and `parlament`. A family is a reading aid: it says nothing about compatibility,
and it is separate from `categorie` (the role of the variable: identifier, dimension, measure). `inventory.py --check` and the review interface reject
a duplicate family id, a family without a label and a group that names an unknown family.

A selector has `projects` (required) and at least one of `names` or `path`. It may also have `source` (a source URL or a list), `role` (field roles), `context`
(what the field describes in that project, for example the CUI of the authority or of the supplier), `fapte` and `nota`. Every constraint that the selector supplies
must match; this is what lets an ambiguous name such as `REF_AREA` join the county group for POP107D and not for TRN139A. `path` is the exact field path.
A fact in `fapte` has `cheie`, `valoare`, `baza` and, unless it is an editorial paraphrase, a `dovada` with the same shape as `dovezi`.
Generic names such as `id`, `value`, `name` and `year` join a group only through a selector that also names a source, a path or a role.
Each match keeps up to three examples from different sources, the original field role and representation, the type evidence, the path, the source URL and the reference.
The finder index adds the category, the ambiguity notes and the evidence links of each group, and the context and unit facts of each example.

Review state of a group and of its members (written by [the review interface](#local-review-interface); a missing key means `propus`, so a file without them stays valid):

| Level | Key | Values | Rule |
| --- | --- | --- | --- |
| Group | `stare` | `propus`, `revizuit`, `respins`, `amanat` | An unknown value fails validation. `revizuit` means "the editor checked the members and the wording"; it never makes a group a join key. |
| Group | `decizie_editor` | Text | Needed for `revizuit` and `respins`. |
| Group | `data_revizie` | ISO date | Set by each decision. |
| Selector (member) | `stare` | `propus`, `confirmat`, `exclus` | An unknown value fails validation. A `revizuit` group cannot hold a `propus` member. |
| Selector (member) | `nota_editor` | Text | Needed for `exclus`. |

An `exclus` selector stays in the file for history and never matches a field (`inventory_concepts.selector_matches`; every caller honours this, and `inventory.py --check`
does not ask it to match). A `respins` group produces no matches in the finder and no entry in `inventar/index.json`; a `revizuit`, `propus` or `amanat` group appears,
and the finder shows its state as a badge (`variables[].state` in the index). The review tool writes the new keys after the existing ones, in the order of the table.
The top-level `"stare": "propunere"` of the file keeps its meaning: groups remain discovery aids, never join keys.

Current groups (45 on 2026-10-27; `inventar-concepte.json` is the list, and a group without `stare` `revizuit` is a proposal, marked * here): identifiers `cui`, `cpv`, `siruta`, `cod-caen`*; geography `judet`, `localitate`, `uat`*, `coordonate-geografice`; time `perioada-de-referinta`; population and territory `populatie`, `locuinte`, `lungime-drumuri`, `casatorii`, `divorturi`, `studenti`, `sex`*, `grupa-de-varsta`*; firms `cifra-afaceri`, `profit-net`, `numar-salariati`, `datorii`*, `capitaluri-proprii`*; procurement `valoare-achizitie-directa`, `beneficiar-fonduri-publice`*, `deficit-bugetar`; seven environmental measures (`co2`, `pm25`, `pm10`, `temperatura-aer`, `umiditate-relativa`, `presiune-atmosferica`, `viteza-vantului`); elections `alegatori-inscrisi`, `alegatori-lista-permanenta`, `alegatori-prezenti`, `voturi-valide`, `voturi-nule`, the derived output `rata-prezenta`, `partid-politic`*, `subventie-partid`*, `donatie-partid`*; parliament `voturi-pentru`, `voturi-impotriva`, `voturi-abtinere`, `grup-politic`. Unit facts exist only where a source declares or implies one with evidence
(for example `co2` in ppm from the project page). The seven baseline groups keep every membership that v0.13.0 supported.

An INS dataset has a measure field `OBS_VALUE` (role `masura`, `stare_tip` `declarat-in-documentatie-api`). The API documentation (llms.txt) names `OBS_VALUE` as the observation column of
every dataset; the metadata supplies the indicator definition (`descriere`) and the declared unit (`unitate`, or `unitati_declarate` when a dataset declares more than one).
The documentation sentence is kept as `dovada_externa` and `--check` looks for it in the collected llms.txt page.

Provider groups use accepted `date_din` relations. Parliament has one display label; both chambers keep their separate evidence.
Target institutions use the existing `institutions` facet. They never become data providers through this projection.
All selected variables must occur in a matching entry. Other facets use OR within the facet and AND between facets.
Counts measure distinct entries. Values with at most three matches stay under `Mai multe`; selected values remain visible.
The URL stores search, resource inclusion and repeated facet parameters. Browser navigation restores those selections.
Entries with missing inventories remain searchable through their catalogue fields. Missing evidence does not assert missing data.

`inventar/index.json` gives an entry with an accepted card the key `datasets`: `[{id, set, provider, access, identifiers}]`; an entry without a card has no such key. The finder card shows one line for each item above the field examples. `/date/<slug>/` of an entry with a card has the parts „Seturi de date” and „Vedere tehnică” (the words „Pe familii” and „Pe surse” stay as its two sub-parts).

## Structure curation inputs (`taxonomy-v2/structura/`)

These inputs belong to the separate structure workflow. Public structure builds replay the tracked recipes offline.
`recipes/<slug>.json` has schema version 1; `curate_structure.py` applies it to an isolated version-2 store.
The [recipe guide](STRUCTURE-CURATION.md) defines the fields and executable examples.

Evidence aliases retain source, observation time, artifact SHA-256 and a precise locator.
Samples extract values inside the selected fragment. They do not insert literal guessed identifiers.
Namespaces retain issuer, scope, sharing status and original values.
Self, buyer, supplier, parent and territory roles remain distinct.
Record grain participates in match compatibility. Equal site-local values never establish a cross-project identity.

The human-edited `structura/decisions.json` is the durable owner review list.
Each decision identifies a proposed assertion and uses `accepted`, `rejected` or `deferred`.
The importer never changes that file or an output store's `decisions.json`.
The report reads an explicit durable file through `--decisions` and shows decisions outside the selected scope separately.
Accepted identity review is separate from publication.

The [curation review packet](reports/site-structure-curation/review.json) is a measured snapshot, generated from recipes and retained evidence.
It includes source receipts that resolve to tracked artifacts and recipe aliases without ignored caches.
The igov company extract whitelists corporate ID, CUI and company name from complete rows of a retained partial JSON sample.
It does not copy values from the people or appointments collections.

### Structure site projection

`build.py --with-structure` adds `structurePreview: true` and per-item `structure` to a public or isolated v2 build.
The flag also enables `inventoryPreview: true`, the data inventory and its entity lookup link.
`structure` contains `collections`, `patterns` and `operations`, with source URLs, observation times and hashes.
The lookup payload at `entitati/data.json` has `schemaVersion: 1`, projects, observed records, scoped namespaces and accepted direct links.
Each lookup scope includes namespace and issuer; a local scope also includes the project.
Record identifiers retain their original string values.
Only selected catalogue entries with matching project URLs are included.
Conflicts and missing endpoints exclude confirmed links.
The payload excludes raw evidence, file paths, editorial notes and request journals.
The [build guide](STRUCTURE-PREVIEW.md) defines the flags, URL state and observation limits.
Production workflows enable both projections. A custom `--structure-store` requires an isolated output directory.
The historical feature keys do not represent editorial acceptance states.
