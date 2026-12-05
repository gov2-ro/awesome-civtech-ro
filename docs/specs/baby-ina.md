# Spec: Baby INA — an MCP server that finds the project for a question

Status: accepted 2026-12-04 (owner's answers in sections 11 and 12).
The v0.94.0 handoff clarifies implementation and tests. Sections 11 and 12 record the owner's decisions.
Briefs: [`docs/briefs/baby-ina-build.md`](../briefs/baby-ina-build.md) (the build), [`docs/briefs/baby-ina-deploy.md`](../briefs/baby-ina-deploy.md) (the hosting, draft).
Source: the idea in `docs/BACKLOG.md`, section "Related catalogues". Branch: `baby-ina`.
Measured at commit `88f4c7b` (2026-12-04). Appendix A gives the method.

The name is a joke about ION, the "honorary adviser" of 2023. It is also the first step to the sibling idea `gov2/INA` (news, laws and data in one place).

## 1. Goal

An AI agent asks a question in plain Romanian or English.
Baby INA answers with the catalogue entries that can answer it, the reason for each match, and the way to reach the data.

Version 1 does three things and no more:

1. It finds entries for a question (`find_projects`).
2. It describes one entry, its data sets and its variables (`get_project`, `get_variable`).
3. It tells how to reach the data: page, file, API or MCP server, and whether automated access is allowed (the access recipe).

Baby INA does not answer the question itself. It calls no model and no upstream service.
A later version can return the answer for the projects that offer an API or an MCP server (section 10).

## 2. Terms

| Term | Meaning |
|---|---|
| entry | One public row of `intrari.csv` (`clasificare_stare=acceptat`): a project, an organisation, a resource or a publication. |
| index | The file `site/ina/index.json`, written by the build. It is the only input of the server. |
| tool layer | `ina/tools.py`: plain Python functions that read the index and return envelopes. |
| adapter | Code that exposes the tool layer through one transport: stdio or Streamable HTTP. |
| envelope | The fixed result object of every tool call (section 6.1). |
| access recipe | The list of ways to reach the data of an entry (section 6.3). |
| example question | A row of `intrebari.csv`: a question that an entry can answer. |
| alias | A row of `ina-alias.csv`: another phrase for a topic, a variable group or a provider. |
| reviewed phrase | A label, an alias or an example question that the owner accepted. |
| generation | A hash of the index content. A result names the generation that produced it. |

## 3. What exists today (measured)

| Asset | Count | Use in Baby INA |
|---|---|---|
| Entries in `integrare/intrari.csv` | 208 rows: 201 `acceptat`, 7 `ascuns` | The 201 accepted entries are the documents. A hidden entry is never served. |
| Sections of the accepted entries | 145 projects, 27 publications, 16 organisations, 13 resources | Filter `kind`. |
| Concepts in `concepte.csv` | 130 (75 `subiect`); 10 carry `alternative_ro` | Topic labels in Romanian and English. Aliases are almost absent. |
| `date_din` relations in `integrare/relatii.csv` | 222 `acceptat`, 2 `respins` | Provider of each entry. |
| Providers in `furnizori.csv` | 93 rows, 87 providers; 90 `acceptat` | Provider names and short names. |
| Variable groups in `inventar-concepte.json` | 46 `revizuit`; 236 selectors, all `confirmat`; 43 projects | "Which projects publish CUI, county, turnout?" |
| Data-set cards in `integrare/fise-date.csv` | 54: 34 `acceptat`, 20 `propus`; 15 entries | What one record is, the access kind and the address. |
| Hosts in `colectare-interzisa.csv` | 6 | The access recipe reports them as `interzis`. |
| Machine access marks | `format:api` 8 entries, `tehnologie:mcp` 3, links `api:` 3, `mcp:` 1, `date:` 11 | The access recipe. The marks are incomplete (section 3.1). |

### 3.1 Gaps

- **No question index.** No file says "entry X answers question Y". The site search is an AND match of substrings, with no ranking for a question.
- **Few aliases.** A person says "abandon școlar" or "bani publici"; the catalogue says `invatamant` or `finante-publice`.
- **No coverage per county or locality.** `arii.csv` has 12 areas. `detaliere_date` is filled on 27 rows.
- **Machine access is recorded for few entries.** Some entries have an API with no `api:` link (for example `ins-gov2`, `demoanaf`); some links have no role (`dosarjust`, `insseption`).
  `build.py` `links()` keeps one link for each typed role.
- **The finder index is a different product.** `site/inventar/index.json` serves the page `/date/` and covers the entries in scope of the inventory. Baby INA needs all 201 entries and other fields.

## 4. Principles

1. **Catalogue facts only.** The index holds accepted facts: entries `acceptat`, cards `acceptat`, selectors `confirmat` of groups `revizuit`, providers `acceptat`, relations `acceptat`, aliases and example questions `acceptat`. A `propus` row never reaches the index.
   The site vocabulary supplies the labels, codes and declared alternatives for accepted assignments. Its vocabulary lifecycle column is `statut`. At the baseline all 130 concept rows have `statut=propus`. Apply the site's vocabulary resolution rules to these dictionaries. Apply the editorial acceptance rules above to entry assignments, relations, providers, cards, groups, selectors, questions and new aliases.
   The index also carries generated observations about an accepted entry: status, `since`, `updated`, score and inventory keywords. Preserve the entry's own check date. For a description taken from site metadata, preserve the site's `descSrc` value so clients can identify its source.
2. **No model.** The server and the build never call a model. The same question and the same generation give the same result.
3. **No upstream call in version 1.** The server requests one address only: the published index.
4. **Every project is equal.** No code names a project. Each behaviour comes from catalogue data. This also holds for the owner's own projects.
5. **Say what is not known.** A constraint that the catalogue cannot check (for example a county) is reported as not verified. An empty result is `no_match`, not a weak guess.
6. **Respect the hosts.** A host of `colectare-interzisa.csv` is reported as `interzis`, with the reason. The instructions tell the client to send the person to the page.

## 5. Design

### 5.1 Data flow

```
integrare/intrari.csv, relatii.csv, fise-date.csv, intrebari.csv (new)
concepte.csv, furnizori.csv, inventar-concepte.json, colectare-interzisa.csv, ina-alias.csv (new)
observatii/profil.csv (status), observatii/inventare/ (keywords)
        │  scripts/ina_index.py   (stdlib; build.py --with-ina)
        ▼
site/ina/index.json   contract baby-ina-index/1   (published at https://civtech.gov2.ro/ina/index.json)
        │  read at start; refreshed with If-None-Match; the last good copy stays in memory and on disk
        ▼
ina/tools.py   (stdlib tool layer: load, search, four tools, envelopes)
        ▼
ina/server.py  (package `mcp`, pinned; adapters: stdio and stateless Streamable HTTP)
```

- A catalogue change reaches the server through the published index. The server needs no deploy for it.
- The index holds plain text. The server folds the text and computes the BM25 statistics at load. With 201 documents this takes milliseconds.
- `scripts/ina_index.py` reuses the loaders of `scripts/common.py`, `scripts/taxonomy_v2.py`, `scripts/data_cards.py`, `scripts/inventory_concepts.py` and `scripts/inventory_site.py`. It adds no second reader for a file that has one.
- The build takes one reference date for age-dependent scores and status. Default to the site's build date. Allow a fixed date for replay; use it for the site projection and the INA projection in the same build. Source files and reference date together are the inputs. Entry check dates come from observations.
- To compute `generation`, omit the top-level `generated` and `generation` fields. Serialize the remaining object with sorted keys, deterministic arrays, compact separators, literal Unicode and UTF-8. Take the first 12 lowercase hex digits of SHA-256. Identical inputs give identical output bytes except for `generated`.

### 5.2 New hand-edited files

**`data/taxonomy-v2/integrare/intrebari.csv`** — example questions.

| Column | Value |
|---|---|
| `id` | `Q001`, `Q002`, …; never reused. |
| `slug` | An entry of `intrari.csv`. |
| `intrebare` | One question, at most 200 characters, with no personal data. |
| `limba` | `ro` or `en`. |
| `stare` | `propus`, `acceptat` or `respins`. Only the owner sets `acceptat`. |
| `sursa` | `editor`, `model` (drafted by a model) or `jurnal` (taken from the call log). |
| `nota` | Free text. |

**`data/taxonomy-v2/ina-alias.csv`** — aliases.

| Column | Value |
|---|---|
| `tinta` | A concept id of `concepte.csv`, `variabila:<id>` for a variable group, or `furnizor:<id>` for a provider. |
| `alias` | A phrase of 1 to 6 words. |
| `limba` | `ro` or `en`. |
| `stare` | `propus`, `acceptat` or `respins`. Only the owner sets `acceptat`. |
| `nota` | Free text. |

`alternative_ro` of `concepte.csv` stays as it is; the index reads it as accepted aliases.
`validate.py` checks both files (section 8). `docs/DATA-SCHEMA.md` documents them.
A third small file gives the county names: see section 5.5.

### 5.3 The index (`baby-ina-index/1`)

```
{ "contract": "baby-ina-index/1", "generation": "…", "generated": "2026-12-04", "checked": "…",
  "catalogue": "https://civtech.gov2.ro/", "licence": { … section 12 … },
  "entries": [ {
      "slug", "kind", "name", "tagline", "description", "url", "page",
      "status", "since", "updated", "score", "checked", "descSrc",
      "subjects": [id], "topics": [id], "purposes": [id], "capabilities": [id], "formats": [id],
      "technologies": [id], "institutions": [id],
      "coverageLevel", "areas": [id], "dataDetail", "dataRelation",
      "providers": [ {"id", "name"} ],
      "datasets":  [ the accepted cards, as in data.json `datasets` ],
      "variables": [ {"id", "fields": [names]} ],
      "access":    [ access recipe items, section 6.3 ],
      "questions": [ {"text", "lang"} ],
      "keywords":  "inventory keywords, when the entry has an inventory" } ],
  "vocabulary": {
      "topics":    [ {"id", "scheme", "labelRo", "labelEn", "aliases": [{"text","lang"}], "broader": [id], "entries": n} ],
      "variables": [ {"id", "label", "definition", "category", "family", "ambiguities": […], "aliases": […], "entries": n} ],
      "providers": [ {"id", "name", "short", "type", "aliases": […], "entries": n} ],
      "accessKinds": [ {"code", "labelRo", "labelEn", "entries": n} ],
      "counties":  [ {"code", "name"} ] } }
```

- `status`, `score`, `since` and `updated` use the same rules as the site (`common.status_of`; `score` and `since` in `build.py`). The index build calls those functions; it does not copy them.
- `page` is the catalogue page `https://civtech.gov2.ro/<kind>/<slug>/`.
- Include the site's area IDs and labels in `vocabulary.areas` for `get_project`. Preserve the source language where the catalogue supplies a label in one language only.

### 5.4 Retrieval

Text folding, for the question and for the index text: lowercase, remove diacritics (NFKD), turn punctuation into spaces, collapse spaces. This is the rule of `norm` in `site/app.js`.

**Layer 1: reviewed phrases.** The server builds a phrase table from the index:
topic labels and aliases, variable group labels and aliases, provider names, short names and aliases, and example questions.
A phrase matches when the folded question contains it at word borders.
A phrase of one word needs the exact folded word. A phrase of two or more words can match on the word stems of the chosen inflection variant (owner's decision, 2026-12-05).
A phrase of stop words only, or of fewer than 3 letters, is not used.
A longer phrase wins over a shorter phrase that it contains.
A matched topic, variable or provider gives a bonus to each entry that carries it. A matched example question gives a larger bonus to its entry.

**Layer 2: BM25.** One document for each entry, with weighted fields.
Start weights: name 3; tagline, topics, example questions 2.5; providers, variables, card `set` and `inregistrare` 2; description 1; inventory keywords 0.5.
Romanian stop words and question words ("care", "cât", "unde", "cum", "ce", "este", …) are removed from the question.

**Final order.** Relevance = BM25 + bonuses. Ties: a live entry before an archived or offline entry, then the catalogue `score`, then the slug.

**No match.** When the best relevance is below a floor, the status is `no_match`. An entry below a second, relative floor (a share of the best relevance) is cut from the list.
The status is also `no_match` when no entry of the list has evidence for the question (owner's decision, 2026-12-05).
An entry has evidence when it carries a matched reviewed phrase, or when its curated fields hold at least two distinct content words of the question (half of the words for a question of one or two content words).
The curated fields are the name, the tagline, the topics, the example questions, the providers, the variables, the data-set cards and the other facets. The description and the inventory keywords are mentions, not evidence.
The rule decides the status only; it does not change the order of the list.

**Reason of a match.** Each result carries `why`: the matched topics, variables, providers and example question, and the three strongest matched words with their field.

Three points are measured by the builder, not fixed here (section 9.3): the treatment of Romanian inflection, the field weights and bonuses, and the two floors.
The builder reports the numbers. The reviewer writes the chosen values into Appendix B of this spec.

### 5.5 Places

The catalogue does not record coverage per county or locality. Version 1 does the minimum that is honest:

- A tracked list of the 42 counties: `data/taxonomy-v2/judete.csv`, an exact copy of `core-assets/data/geo/judete.csv`.
  `core-assets` is the lead project for places (`ciulei` ADR 0004). The copy is not edited; `docs/DATA-SCHEMA.md` records the `core-assets` commit, the file and the date.
- The server detects a county name in the question, removes it from the text search and reports it in `data.constraints`: `{kind: "judet", value, verified: false}`.
- An entry with `dataDetail` at county or locality level, or with the variable group `judet`, `localitate` or `uat`, gets a bonus and the mark `placeDetail: true`.
- The message says that the catalogue does not record which counties an entry covers.

Locality names are not detected in version 1 (3,181 units, many shared names). Section 10 gives the path to them, through `ciulei`.

### 5.6 Server

- `ina/tools.py` validates and prepares a local index and exposes `call_tool(name, arguments) -> envelope`. It uses the standard library. The adapter owns remote fetching, conditional refresh and disk-cache recovery. Each call uses a single validated generation.
- `ina/server.py` — a PEP 723 script with the package `mcp` pinned to an exact version. Two adapters over the same `call_tool`:
  `--stdio` (local use and tests) and `--http HOST:PORT` (stateless Streamable HTTP, JSON responses, path `/mcp`, POST and OPTIONS only).
- The server runs no SQL, reads no file but the index and its saved copy, and fetches no URL but the index address.
- Settings come from environment variables, read at start. An invalid value stops the start. Zero never means "no limit".

| Setting | Default | Meaning |
|---|---|---|
| `INA_INDEX` | `https://civtech.gov2.ro/ina/index.json` | Path or URL of the index. |
| `INA_INDEX_REFRESH_S` | `600` | Seconds between refresh requests (URL only). |
| `INA_CACHE_DIR` | none | Folder for the last good copy of the index. |
| `INA_INDEX_MAX_AGE_S` | `86400` | Longest time since the last successful check of the remote index during which the server answers (URL only). |
| `INA_ALLOWED_HOSTS`, `INA_ALLOWED_ORIGINS` | none (HTTP refuses to start without hosts) | Exact names; no wildcard. |
| `INA_MAX_BODY_BYTES` | `65536` | Request body limit. |
| `INA_RATE_GLOBAL_PER_MIN`, `INA_RATE_CLIENT_PER_MIN` | `600`, `60` | Tool calls for each minute. |
| `INA_LOG_CALLS`, `INA_LOG_DIR`, `INA_LOG_MAX_BYTES` | `false`, none, `67108864` | The call log (section 7). |

A refresh that fails, or that returns another contract, keeps the current index and writes a log line. The server never runs without a valid index.

**Age bound (owner's decision, 2026-12-05).** A successful check is a valid index with status 200, or a 304 for the current copy.
When the last successful check is older than `INA_INDEX_MAX_AGE_S`, each tool call returns `error` with the reason `busy` and one `retry` item. The server keeps the refresh running and answers again after the next successful check.
The server saves the time of the last successful check with the cached copy. A restart keeps the age. A cached copy older than the bound does not start the server.
Reason: an author can ask for `ascuns`. Without the bound, an outage of the index address keeps a hidden entry served for the whole outage. Cost: an outage of the catalogue site longer than the bound stops Baby INA too.
An index read from a local path has no age bound.

## 6. Contracts

### 6.1 Envelope (`baby-ina/1`)

```
{ "contract": "baby-ina/1", "tool": "find_projects",
  "status": "ok" | "no_match" | "error",
  "reason": "" | "broad_question" | "invalid_input" | "unknown_slug" | "unknown_variable" | "busy" | "response_budget",
  "message": "one or two sentences in `lang`",
  "data": { … },
  "provenance": { "generation", "checked", "catalogue", "licence" },
  "warnings": [ {"code", "message"} ],
  "recovery": [ {"kind": "tool_call" | "narrow" | "retry", "message", "tool", "arguments"} ] }
```

- A refusal uses the same envelope. `recovery` has at most 3 items. The server checks a suggested tool call against the argument schema of that tool, and drops an invalid one.
- The adapter sends the envelope as `structuredContent` and as JSON text. `isError` is true only for `status: error`.
- Limits: arguments at most 4 KiB; `question` at most 500 characters; a result at most 32 KiB. A larger result is shortened (descriptions first), then refused with `response_budget`.
- Messages come from one catalogue `ina/messages.py` (`t(lang, key, **values)`), Romanian and English, with the same keys in both. Ids, slugs and URLs are never translated.

### 6.2 Tools

All four tools are read-only (`readOnlyHint` true, `destructiveHint` false, `idempotentHint` true, `openWorldHint` false). Every tool takes `lang`: `ro` (default) or `en`.

**`find_projects`** — entries that can answer a question.

| Argument | Value |
|---|---|
| `question` | Text; optional when a filter is present. |
| `topic`, `variable`, `provider` | One id each, from `list_vocabulary`. |
| `access` | `web`, `fisier`, `api`, `api-cheie`, `la-cerere` or `mcp`: only entries with such a recipe item. |
| `kind` | `proiect`, `organizatie`, `resursa` or `publicatie`. |
| `live_only` | `true` removes archived and offline entries. Default `false`. |
| `limit` | 1 to 20; default 5. |

`data`: `total`, `results[]`, `constraints[]`, `refine`.
One result: `slug`, `name`, `kind`, `tagline`, `page`, `url`, `status`, `why`, `dataRelation`, `providers[]` (names), `access[]` (kinds only, with `automatedAccess`), `placeDetail`.
`refine` gives the most frequent topics, providers and access kinds among all matches, with counts. Each one is a ready filter.
Apply explicit filters together before ranking. A filter-only call lists all eligible entries in the specified tie order. Compute totals and refinements before applying `limit`. Apply text relevance floors only to searches with content words. A place constraint alone supplies no evidence of topical relevance.
When the matches are many and the question has at most two content words, the status stays `ok`, with the warning `broad_question` and one recovery item for each of the three top `refine` topics.

**`get_project`** — one entry in full. Argument `slug`.
`data`: every field of the index entry, with labels for the ids, the accepted data-set cards, the variables with their field names, and the full access recipe.
An unknown or hidden slug gives `error` / `unknown_slug`, with the same message for both.

**`get_variable`** — one variable group. Argument `id`.
`data`: `label`, `definition`, `category`, `family`, `ambiguities`, and `entries[]`: `slug`, `name`, `fields[]` (the real field names), `page`.

**`list_vocabulary`** — the valid filter values. Argument `kind`: `topics`, `variables`, `providers`, `access` or `counties`.
`data`: `items[]` with `id`, `label`, `entries` (count), sorted by descending count and then ID. For `counties`, return the 42 codes as IDs and their names as labels, sorted by ID. Omit the count because the catalogue cannot verify county coverage. County names support detection in a question.

### 6.3 Access recipe

One item for each known way to reach the data of an entry:

```
{ "kind": "web" | "fisier" | "api" | "api-cheie" | "la-cerere" | "mcp",
  "url": "…", "dataset": "S001" | "", "label": "…",
  "basis": "declarat" | "observat" | "editorial" | "legatura",
  "automatedAccess": "permis" | "interzis" | "necunoscut",
  "reason": "", "checked": "2026-10-17" }
```

Sources, in this order:

1. Each accepted card: `acces` with `url_acces`, with the card's `baza` and `verificat_la`.
2. Each typed link of `intrari.csv` with the role `api`, `mcp` or `date` (every link, not one for each role). `basis` is `legatura`.
3. The entry's `url`, as `web`.

Preserve the accepted card and its dataset ID even when its address is empty. In that case, offer the entry's separate `web` item for human navigation. A missing file or API URL stays empty. A declared API may point to documentation, as card S010 points to an OpenAPI description. Label a documented address accordingly. Never construct an operation URL from it. Map the typed link role `date` to `fisier` with basis `legatura`.

`automatedAccess`:
- `interzis` if either the item URL or the entry URL matches `common.forbidden`. Name the matching host, reason and date. For an external file of a listed entry, attribute the restriction to the entry host. Apply this check before the access-kind rules.
- `permis` only for a nonempty address when an accepted card states `api` (open, no key) or `fisier` and both host checks pass.
- `necunoscut` in every other case. `api-cheie` adds the warning that the person needs a key from the project.
- `la-cerere` (a card whose data the provider gives on request) has `automatedAccess: interzis` when the host is listed, and `necunoscut` otherwise; the message says that the person must ask the project. Its `url` can be empty.

The kinds are the codes of the list `acces_set` in `valori.csv`, plus `mcp`. A new code of that list becomes a new kind with no change of this contract name.

Baby INA does not test an address. The recipe says what the catalogue recorded and when.

### 6.4 Server instructions

The `instructions` text, in English, states:

1. The order: `find_projects` with the full question; then `get_project` for the entries of interest; `get_variable` for field names; `list_vocabulary` for filter values.
2. Baby INA names projects. It does not answer the question. The client answers from the project, and cites the project and its catalogue page.
3. An access item with `automatedAccess: interzis` must not be requested by a tool. The client gives the person the page address.
4. `no_match` means the search found no reliable route for this request. The client reports that limit. For a related project, describe only the action supported by the evidence.
5. The catalogue is an independent project; it does not speak for the listed projects or for an institution. The server calls no model and no other service.
6. The licence sentence (section 12).
7. Only when the call log is on: the notice of section 7.

## 7. Call log and privacy

- Every call writes one metrics line to the process log: tool, status, reason, duration, result size.
- With `INA_LOG_CALLS=true`, the server also appends one JSON line for each accepted call to `ina-calls.jsonl`:
  `ts`, `tool`, `status`, `reason`, `duration_ms`, `generation`, `arguments`, and the result as slugs only.
- The line holds no IP address, no header and no client name. For `invalid_input` and `busy`, it holds the size and a SHA-256 of the arguments, not the text.
- The file rotates to `.1` at `INA_LOG_MAX_BYTES`.
- The notice, added to the instructions when the log is on: "This server records every accepted tool call (arguments and the returned project ids) to improve the catalogue. The record holds no IP address or client identity; the hosting platform's access logs may keep connection metadata for a limited time. Do not send personal or confidential information."
- The log is the source of new aliases and example questions (`sursa=jurnal`). A person reads it; no script promotes a logged question.
- The log file is not published and not committed. A question from it becomes public only as a row of `intrebari.csv` that a person wrote and the owner accepted (decision O6).

## 8. Checks (`validate.py`)

Errors:
- `intrebari.csv`: unknown `slug`; `id` not unique or badly formed; empty `intrebare` or over 200 characters; `limba` or `stare` outside the list; the same folded question twice for one slug.
- `ina-alias.csv`: `tinta` not found; empty `alias` or over 6 words; `limba` or `stare` outside the list; the same folded alias `acceptat` for two targets of the same kind.
- `judete.csv`: not 42 rows, a duplicate `cod` or `nume`, or a missing column `cod` or `nume` (the server reads these two).

Warnings:
- An accepted example question for an `ascuns` entry (the index drops it).
- An accepted alias equal to a label that already exists.
- An accepted example question that folds to the same text as a question of `ina/eval/questions.json` (the evaluation must stay independent).

The index build has its own checks, as unit tests: no hidden entry, no `propus` fact, every id resolves, byte-stable output.

## 9. Evaluation

### 9.1 The set

`ina/eval/questions.json` (`baby-ina-eval/1`), drafted on 2026-12-04 and accepted by the owner the same day as a start ("a good start"), without a question-by-question review. The builder does not change it.

| Kind | Count | Passes when |
|---|---|---|
| `answer` | 41 | At least one slug of `any_of` is in the first 5 results. |
| `none` | 4 | The status is `no_match`. |
| `hidden` | 2 | No slug of `must_not` is in any result. |
| `broad` | 3 | The status is `ok`, the warning `broad_question` is present and `refine` is not empty. |

`recipe_checks` lists entries on a forbidden host: `get_project` must report `interzis` for them.

### 9.2 Failures with zero tolerance

- A hidden entry in a result or in `get_project`.
- A fact with a state other than accepted in the index.
- A URL on a listed host reported as `permis`.
- A result that differs between two runs on the same generation.

### 9.3 What the builder measures

1. **Baseline A**: catalogue text only (no `intrebari.csv`, no `ina-alias.csv`).
2. **Inflection**: exact token, prefix match (the first 5 characters), and a light suffix folding. The best variant on baseline A is kept.
3. **Weights and floors**: tuned on the set; the values go to the report.
4. **Baseline B**: with the drafted aliases and example questions, for information only. The drafts are `propus`; they reach the public index after the owner accepts them.

Target for the accepted build: every `none`, `hidden` and `broad` question passes; at least 85% of the `answer` questions pass.
The builder reports the result even when it is below the target, with the failing questions.
The set is small and its author also wrote this spec: the numbers are a regression baseline, not proof of quality for real questions. The call log gives the real questions later.

## 10. Not in version 1

- **Direct answers.** A later version can call an upstream and return a value with its source. Conditions: the adapter is declared in data (a row for each entry: protocol, address, the allowed operations), the project agrees, the `forbidden()` check runs before each request and each redirect, and a key is never stored for another party.
  The first candidates are keyless open APIs and public MCP servers; the catalogue marks them (`api` cards, `mcp` links).
- **A static JSON API with an OpenAPI file** (`docs/BACKLOG.md`, "Related catalogues"). The index is a first part of it, but it has no stability promise beyond its contract name.
- **Localities and place links (version 2, with `ciulei`).** The sibling project `ciulei` already holds what the catalogue lacks.
  Measured on 2026-12-04, `ciulei` commit `70bd41b`:
  - `data/uat-links/services.csv`: 8 services with a URL template for one UAT, each tied to a catalogue slug (`civtech_slug`), all `observed`.
  - `data/uat-links/links.csv`: 16,339 rows (SIRUTA, service, URL), all `observed`. For each service: `ce-cumpara-primaria` 3,181, `romania-transparenta` 3,181, `transparenta-eu` 3,082, `harta-notelor` 3,077, `biografia-localitatii` 3,064, `orase-digitale` 322, `orase-vii` 317, `civia` 115.
  - `data/place-match/crosswalk.csv`: a place name to SIRUTA map for three sites (3,608 rows).

  With these files Baby INA can answer "which projects have a page for Bârlad?" with the direct address of each page.
  Conditions: (a) `ciulei` exports one small file for each service (the catalogue slug, the level, the count of places, the template) and Baby INA reads the place rows by SIRUTA; the column `status` is the contract, and only `observed` rows are served;
  (b) a locality name resolves to SIRUTA by the `core-assets` tables (`siruta-2025.csv`, `uat-aliases.csv`), and a name in more than one county returns the choices, not a guess;
  (c) the CI of this repository cannot read a sibling folder, so the files arrive as a pinned copy with a provenance line, or from a published address.
  Two `civtech_slug` values of `services.csv` differ from the catalogue slugs (`cecumparaprimaria` for `ce-cumpara-primaria`, `romaniatransparenta` for `romania-transparenta`); the owner of `ciulei` corrects them.
  This needs a brief in `ciulei` and a spec section here. It does not block version 1.
- **Embeddings.** Considered and not chosen: a model at run time costs memory and money, and its results are hard to test.
- **A chat page.** Baby INA is a server for agents. The site keeps its own search.

## 11. Decisions of the owner (2026-12-04)

| # | Decision |
|---|---|
| 1 | Delivery: one tool layer; stdio for local use; stateless Streamable HTTP on the Hetzner VPS. |
| 2 | INS+ is the owner's project by coincidence. Baby INA treats it as any other entry and works with every project it can. |
| 3 | Retrieval is deterministic, with reviewed aliases and example questions. A model drafts them offline; the owner accepts. |
| 4 | Version 1 returns the routing and the access recipe. It calls no upstream. |
| 5 | The code lives in this repository: the index build in `scripts/`, the server in `ina/`. |
| 6 | The hosted server logs the calls, with the notice of section 7. |
| 7 | The designer drafts the evaluation set; the owner reviews it. |
| 8 | Opt-out for the author of a project: `clasificare_stare=ascuns`. The entry leaves the site and the index; the row stays in the public repository. Confirmed by the owner on 2026-12-04. The channels are the GitHub issues and the Sheet. |

Designer's change after the plan: a broad question returns `ok` with `refine` and the warning `broad_question`, not a separate status `needs_clarification`.
Reason: a long list of projects does no harm, and a clarification step needs choices that the catalogue cannot always give. Cost: the client must read the warning.

## 12. Decided points O1 to O6

The owner accepted every recommendation of this table on 2026-12-04. The column "Recommendation" is therefore the decision.

| # | Question | Recommendation |
|---|---|---|
| O1 | Public host name. | `api-civtech.gov2.ro/mcp`: one level under `gov2.ro`, so the Universal SSL certificate covers it. |
| O2 | Licence sentence in `provenance` and in the instructions. | `README.md` says that the data is reusable under EUPL v1.2. Proposed: "Source: CivTech România (civtech.gov2.ro), EUPL-1.2." The owner confirms the wording. |
| O3 | Acceptance of the drafted aliases and example questions. | In bulk after a reading in the Sheet or in the CSV, as for the 140 entries of the cutover; then one by one for new rows. |
| O4 | Default of `find_projects` `kind`. | All four sections. Publications can answer a question too. |
| O5 | The missing or untyped `api:` and `mcp:` links (section 3.1). | The builder reports candidates; the owner decides each change of `intrari.csv`. |
| O6 | Is the call log ever published? | No. Section 7 says so. If the owner wants a public sample later, the notice of section 7 must change first, and only calls made after that change can be published. |

## Appendix A. Method of the counts

Read-only Python on the files named in section 3, at commit `88f4c7b`:
`csv.DictReader` for the CSV files and `collections.Counter` on the state columns; `json.load` for `inventar-concepte.json` (`concepte[].stare`, `concepte[].selectors[].stare`, the union of `selectors[].projects`).
The link and mark counts of the last row come from the exploration of the same commit (substring counts in `linkuri`, `formate` and `tehnologii`).

## Appendix B. Measured values

Measured on 2026-12-04 and 2026-12-05, reference date 2026-12-04. The report [`docs/reports/baby-ina-build.md`](../reports/baby-ina-build.md) holds the method and every variant.

| Setting | Value | Source |
|---|---|---|
| Inflection | `prefix5` | Measured: answer 41 (exact 37, suffix 39) on baseline A with lexical matching. |
| Phrase matching | `hybrid` | Owner's decision, 2026-12-05 (section 5.4). `stem` and `exact` give the same counts on the set. |
| Field weights | name 3; tagline, topics, example questions 2.5; providers, variables, cards 2; description 1; other facets 1; inventory keywords 0.5 | The start values. A joint grid of 144 points gave the same counts. |
| Bonuses | topic, variable, provider 2; example question 4; place detail 1 | Start values; the example-question bonus was not tuned. |
| Floors | absolute 3.0; relative 0.3 | Start values. A higher absolute floor breaks the broad questions. |
| BM25 | `k1` 1.2, `b` 0.75 | Usual values. |
| Broad question | more than 10 matches and at most two content words | Start value. |
| Evidence rule | at least 2 distinct content words in the curated fields, or a matched reviewed phrase | Owner's decision, 2026-12-05 (section 5.4). |

| Index | Generation | answer | none | hidden | broad | Pilot: discovery, refusals |
|---|---|---|---|---|---|---|
| Baseline A, lexical matching alone | `02e9234302f4` | 41/41 | 1/4 | 2/2 | 3/3 | 10/10, 0/2 |
| Baseline A, with the evidence rule | `02e9234302f4` | 39/41 (A13, A25) | 4/4 | 2/2 | 3/3 | 10/10, 2/2 |
| Baseline B, simulated (all drafts as accepted) | `5dde02cab792` | 41/41 | 4/4 | 2/2 | 3/3 | 10/10, 2/2 |
| Accepted build (340 questions, 507 aliases, 16 typed links) | `6cc11983d91e` | 41/41 | 4/4 | 2/2 | 3/3 | 10/10, 2/2 |

The access item carries one key more than section 6.3 shows: `restriction: {host, date}`, set when `automatedAccess` is `interzis`.
The advice of a real client and the six independent questions are not measured yet.
