# Brief — Baby INA: index, tool layer, MCP adapter and evaluation

Date: 2026-12-04. Start revision: `v0.94.0` on `baby-ina`. Catalogue baseline for the routing pilot: `b776add`. Owner: pax.
Status: ready (the owner accepted the evaluation set and the decisions O1 to O6 on 2026-12-04).
Spec: [`docs/specs/baby-ina.md`](../specs/baby-ina.md). The spec wins over this brief; report any conflict.

## 1. Goal

Build version 1 of Baby INA up to a server that runs on the builder's machine: the index, the checks, the tool layer, the two adapters and the evaluation run.
The public site gets one new file (`site/ina/index.json`). The hosting is a separate brief ([`baby-ina-deploy.md`](baby-ina-deploy.md)).

## 2. Read first

- `CLAUDE.md`, the section "Related catalogues" of `docs/BACKLOG.md` and the top entry of `docs/ACTIVITY.md`.
- The spec, all of it. Sections 5 (design), 6 (contracts), 8 (checks) and 9 (evaluation) are the contract.
- `scripts/common.py`: `PUBLIC_ROOT`, `public_catalogue`, `forbidden`, the provider loaders and the `date_din` loader.
- `scripts/build.py`: `main()`, `links()`, `score`, `since`, the item dict, and how `--with-inventory` adds its output; `common.status_of`.
- `scripts/taxonomy_v2.py`, `scripts/data_cards.py`, `scripts/inventory_concepts.py` (`selector_matches`), `scripts/inventory_site.py` (`group_hits`, the keywords).
- `scripts/validate.py`: the provider check and the data-set card check; copy their shape.
- Tests to copy the shape of: `scripts/test_data_cards.py` and `scripts/data_cards_fixture.py` (a temporary data root; the real files stay byte-unchanged).
- The pattern for the server, read only, in the sibling `../tempo-ins-dump`: `app/services/public_mcp.py` (settings, gate, endpoint, instructions), `app/services/tools/registry.py` and `contract.py` (tool specs, envelope), `app/services/concept_search.py` (`fold`, phrase match).
  Do not import from it and do not change it. Baby INA has no special code for that project (spec, principle 4).
- The current documentation of the package `mcp` (Python SDK): the low-level `Server`, the stdio transport and the stateless Streamable HTTP session manager. Check it before you write the adapter; do not write the API from memory.

Copy this prompt into the implementation session:

> Implement the local Baby INA build from `v0.94.0` using this brief and `docs/specs/baby-ina.md`. Start in a clean worktree at the handoff tag. Use a local implementation branch there if the owner's checkout already uses `baby-ina`.
> Complete A–D and record the baseline and routing pilot before drafting rows in E. Preserve the accepted fixture, pilot prompts and existing catalogue edits. Keep all new editorial rows proposed. Make no requests to catalogued projects.
> Run the acceptance checks and commit the deliverables locally. Report the commit, scores, failing question IDs and outstanding owner decisions. Hosting has its own brief.

## 3. Order of work

### A. Data files, checks and the index

1. Add `data/taxonomy-v2/integrare/intrebari.csv` and `data/taxonomy-v2/ina-alias.csv` as header-only files (spec 5.2). Register `intrebari.csv` where the files of `integrare/` are declared (`pachet.json` `local_files`), as `fise-date.csv` is.
2. Add `data/taxonomy-v2/judete.csv` as an exact copy of `../core-assets/data/geo/judete.csv`. Do not edit the copy. Record the `core-assets` commit, the file and the date in `docs/DATA-SCHEMA.md`.
3. Add the column lists to `scripts/common.py` and the checks of spec section 8 to `validate.py`, with one unit test for each error and each warning.
4. Write `scripts/ina_index.py` (stdlib) and the option `build.py --with-ina`. Output: `site/ina/index.json`, contract `baby-ina-index/1` (spec 5.3 and 6.3).
   Reuse the existing loaders and the functions `common.status_of`, `score` and `since`; add no second reader for a file that has one.
5. Add `--with-ina` to the public builds in both workflows. Include `ina/**` in the validation workflow's push and pull-request paths. Run the SDK smoke check over both transports in CI with a local index. Register `ina` in the build's generated-output directory list and ignore `site/ina/` in Git.
6. Document the two files and the index in `docs/DATA-SCHEMA.md`; add the commands to `CLAUDE.md`.

### B. Tool layer

1. `ina/tools.py`, `ina/messages.py` (stdlib): load and validate an index, the retrieval of spec 5.4 and 5.5, the four tools of spec 6.2, the envelope of 6.1.
2. `scripts/test_ina.py` (stdlib `unittest`, offline, found by the CI discovery): an index from a temporary data root with fixture rows, then each tool, each refusal and each limit.

### C. MCP adapter

1. `ina/server.py`: a PEP 723 script with `mcp` pinned to one exact, current, stable version. Adapters `--stdio` and `--http HOST:PORT`; the settings and the refresh of spec 5.6; the instructions of 6.4; the call log of section 7.
2. `ina/check_server.py` (run with `uv run`): starts the server in process, lists the tools, calls each tool once through an MCP client, and checks the envelope in `structuredContent` and in the text.
3. `ina/README.md`: how to run the server locally and how to add it to a desktop client by stdio.

### D. Evaluation

1. `ina/eval/run.py` (stdlib): runs `ina/eval/questions.json` against an index, prints one line for each question and the totals for each kind, and exits 1 on a zero-tolerance failure (spec 9.2).
2. Measure in the order of spec 9.3: baseline A, the three inflection variants, the weights and the floors. Keep the best variant. Write the numbers in the report.
3. Use the [routing pilot and scoring key](../../ina/eval/routing-pilot/README.md) to record discovery out of 10, usable next steps out of 10 and correct abstentions out of 2. Record the evidence returned by the tools. Report actual client advice separately when a client is available. Label an unrun client check as pending.
4. Compare lexical matching alone with matching that uses evidence for the requested action or data. Check both P11/P12 and supported questions such as P02. Report correct routes lost as well as false matches removed. Use catalogue fields and general rules. Keep project slugs and fixture wording out of the retrieval code.
5. The six independently written questions belong to a later evaluation. Start the build immediately. Freeze the retrieval settings before scoring that sample when it arrives.

### E. Drafts and the access report

1. Draft example questions for the 145 projects (2 to 3 each, in Romanian, from the entry's own description, topics, cards and variables) and aliases for the topics, the variable groups and the 20 providers with the most entries.
   Set `stare=propus` in both files. Set `sursa=model` in `intrebari.csv` only. Derive rows from catalogue evidence. Keep wording from the evaluation sets out of both files.
2. Measure baseline B on a temporary copy of the data root in which the drafts count as accepted. The real files keep `propus`.
3. Report the access gaps (spec 3.1): each entry whose description, links or collected `llms.txt` name an API, an MCP server or a download, and whose `linkuri` lacks the typed link. Use only files already in the repository. Do not change `intrari.csv`.

## 4. Limits

- No request to a catalogued project and no request to a host of `colectare-interzisa.csv`. Part E reads local files only.
- No model call in a script. The builder drafts the rows of part E in the session.
- No new dependency except `mcp` (and what it installs) in `ina/server.py` and `ina/check_server.py`. `scripts/` and `ina/tools.py` stay stdlib.
- The index build and the tool layer are deterministic: sorted output, no timestamp except `generated`.

## 5. Outputs

New: `scripts/ina_index.py`, `scripts/test_ina.py`, `ina/tools.py`, `ina/messages.py`, `ina/server.py`, `ina/check_server.py`, `ina/README.md`, `ina/eval/run.py`, `data/taxonomy-v2/integrare/intrebari.csv`, `data/taxonomy-v2/ina-alias.csv`, `data/taxonomy-v2/judete.csv`, `docs/reports/baby-ina-build.md`.
Changed: `scripts/common.py`, `scripts/validate.py`, `scripts/build.py`, the two workflows, `.gitignore`, `docs/DATA-SCHEMA.md`, `CLAUDE.md`, `docs/BACKLOG.md`, `docs/ACTIVITY.md`.
Not changed: `ina/eval/questions.json`, `docs/specs/baby-ina.md`, `intrari.csv`, the vocabulary files, `colectare-interzisa.csv`, every sibling project.

## 6. Acceptance checks

| Id | Check | Passing evidence |
|---|---|---|
| `INA01-accepted-only` | The index holds no `ascuns` entry and no fact with another state than accepted. | A unit test on a fixture root with one hidden entry, one `propus` card, one `propus` alias and one `propus` question. |
| `INA02-stable` | Two builds from the same inputs give the same bytes, except `generated`; the `generation` is equal. | A unit test. |
| `INA03-counts` | The real index has 201 entries (or the count of `acceptat` rows at the build commit) and every id resolves. | The build output and a unit test. |
| `INA04-recipe` | Every `recipe_checks` row of the evaluation set reports `interzis` with a reason; no URL on a listed host is `permis`. | The evaluation run. |
| `INA05-envelope` | Each tool and each refusal returns the envelope of spec 6.1; a recovery tool call validates against its schema. | Unit tests. |
| `INA06-no-upstream` | The tool layer opens no socket; the server requests only the address of `INA_INDEX`. | A unit test that makes `socket.socket` fail for the tool layer; a code reading for the server, named in the report. |
| `INA07-mcp` | `ina/check_server.py` lists four tools and calls each one over stdio and over HTTP. | Its output. |
| `INA08-eval` | Report A, simulated B and the index built from actual editorial states. Until the owner accepts drafts, the latter can equal A. Assess the 85% target on the actual index: at least 35/41 answer questions, plus all 4 `none`, 2 `hidden` and 3 `broad`. A target miss goes in the report. Zero-tolerance failures fail the build evaluation. | Record the generation, counts and failing IDs for each distinct index. Spec 9.3 defines B as informational. |
| `INA09-repeat` | Two evaluation runs on one index give the same output. | A diff of the two outputs. |
| `INA10-log` | With the log on, an accepted call writes one line with no IP, header or client name; a refused call writes a hash, not the text. | A unit test. |
| `INA11-site` | Without `--with-ina` the build output is byte-equal to the baseline. With it, only `site/ina/index.json` is added. | A diff of two builds in temporary site folders. |

Then run `python3 -m unittest discover -s scripts -p "test_*.py"`, `python3 scripts/validate.py --publication` and `python3 scripts/build.py --with-inventory --with-structure --with-ina --site-dir <temporary folder>`.

### Required fixture cases

- **Admission.** Include a proposed entry, a proposed provider, an unreviewed variable group and a proposed selector. Assert exclusion from search, direct lookup, vocabulary counts and refinements as applicable. Include an accepted entry using a current vocabulary label with `statut=propus`; its label must resolve.
- **Replay.** Build twice with the same reference date under different wall clocks. Compare generation and content. Check each observation date against the source entry. Exercise a date-sensitive score or status with a second reference date.
- **Recipes.** Test an empty web address, a documentation URL, two links of one role, an unblocked file download and an external download owned by a listed entry. Check each item's address, basis and automated-access state. Check which host the restriction names.
- **Routing.** Check the county constraints declared in A04, A15 and A34. Verify A21's archived status. For A36, score the ranked entry and the availability of an evidenced API address separately. Give the related project page when the requested address is unknown.
- **Refresh.** Simulate a valid initial load, a 304, invalid replacement data, an interrupted cache write, restart from a valid copy and recovery after a hidden entry leaves the index. A concurrent call sees one generation throughout. Test with local fixture files and a loopback index server.

## 7. Report and completion

Write `docs/reports/baby-ina-build.md`: the acceptance table with the evidence; the measured numbers of part D (each variant, the chosen weights and floors); the failing questions with the first 5 results of each; the counts of the drafts; the access gaps of part E; what you assumed.
Add an entry to `docs/ACTIVITY.md` (Done / Hard / Decided, with the measured numbers) and update `docs/BACKLOG.md`.
Commit on the local implementation branch. Do not merge, push or tag. The designer reviews the result against this brief and fills Appendix B of the spec.

## 8. Stop and ask

Stop and ask the owner (through the designer) when:

- a step would change the spec, the evaluation set, `intrari.csv`, a vocabulary file or `colectare-interzisa.csv`;
- a runtime feature needs an additional direct dependency or an upstream address other than the configured index; the SDK installation and loopback transport tests are part of the build;
- the package `mcp` does not offer a stateless Streamable HTTP transport as the spec describes;
- a zero-tolerance check cannot pass without a change of the contract;
- baseline B stays below 70% after the tuning of part D.

Report what you measured and what you assumed.
