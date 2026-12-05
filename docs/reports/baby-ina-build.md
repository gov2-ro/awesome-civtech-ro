# Report: Baby INA local build

Date: 2026-12-05. Branch `baby-ina-build` (local; one implementation commit; nothing is merged, pushed or tagged). Start revision: `v0.94.0`. Brief: [`docs/briefs/baby-ina-build.md`](../briefs/baby-ina-build.md). Spec: [`docs/specs/baby-ina.md`](../specs/baby-ina.md).
Reference date of every measurement: 2026-12-04.

## 1. Summary

**Built.** The index, the checks, the tool layer, the two adapters and the evaluation run of Baby INA version 1 are in the working tree.
- Part A: `intrebari.csv`, `ina-alias.csv` and `judete.csv`; their checks in `validate.py`; `scripts/ina_index.py`; the option `build.py --with-ina`.
- Part B: `ina/tools.py` and `ina/messages.py`; four tools.
- Part C: `ina/server.py` (`--stdio` and `--http HOST:PORT`) and `ina/check_server.py` with `mcp==2.3.0`.
- Part D: `ina/eval/run.py` and the retrieval settings, frozen after measurement.
- Part E: drafts of example questions and aliases (all `propus`), baseline B and the access-gap report.

**Two states of the build.** The numbers of sections 1 to 14 describe the first build, commit `1280fa2`. Section 15 describes the accepted build: the decisions of the owner of 2026-12-05, the accepted drafts and the typed access links. There the index has generation `6cc11983d91e`, the evaluation gives answer 41/41, and the pilot gives refusals 2/2.

**Index on the actual editorial states (first build).** Generation `02e9234302f4`, 201 entries, 554,639 bytes, 0 example questions, 11 aliases (the `alternative_ro` of `concepte.csv`).

**Evaluation (INA08), actual index.** The 85% target is met.

| kind | pass | failing |
|---|---|---|
| answer | 39/41 | A13, A25 |
| none | 4/4 | none |
| hidden | 2/2 | none |
| broad | 3/3 | none |

Without the evidence rule (lexical matching alone), the answer count is 41/41 and the `none` count is 1/4. That arm misses the target. The evidence rule is on by default for this reason.

**Routing pilot, tool level, three separate numbers (actual index, final settings).**

| measure | final settings | start values (lexical only) | simulated baseline B |
|---|---|---|---|
| discovery | 10/10 | 10/10 | 10/10 |
| usable next steps | 10/10 | 10/10 | not re-scored |
| correct refusals (P11, P12) | 2/2 | 0/2 | 2/2 |
| client advice | pending (no client run) | pending | pending |

**Baseline B** (drafts counted as `acceptat`; informational; generation `5dde02cab792`, 347 example questions, 526 aliases): answer 41/41, none 4/4, hidden 2/2, broad 3/3.

**Tests and checks.**
- `python3 -m unittest discover -s scripts -p "test_*.py"`: The full unit discovery ran 1627 tests with 1 failure and 10 skipped. The failure is the pre-existing `test_inventory_report.Coverage.test_the_tracked_files_are_current`. `scripts/test_ina.py` has 155 tests and `scripts/test_ina_server.py` has 47. Both also pass on Python 3.12.
- `python3 scripts/validate.py --publication`: 0 errors, 0 warnings.
- `ina/check_server.py`: 26 of 26 checks, over stdio and HTTP.
- One pre-existing failure is not caused by this build (section 11).
- A final Opus review ran after the first version of this report. Section 14 lists its findings and fixes.

**Pending.** The owner must review and accept the drafts (O3). The owner must decide each access-gap candidate (O5). A real client has not run the pilot. The six independent questions have not arrived. Section 12 lists every open decision. Section 14 adds the points of the final review that the builder did not fix.

## 2. Method

- Start revision `v0.94.0`, clean worktree, local branch `baby-ina-build`.
- Sonnet agents built parts A, B and C and drafted part E.
- Opus agents reviewed part A and ran part D (the evaluation and the evidence rule).
- The lead (Fable) coordinated the work, verified the numbers by rerun and made two small changes: the stop-word extension and two test adjustments.
- The build made no request to a catalogued project and no request to a listed host. Part E read local files only.
- No script calls a model. The builder drafted the rows of part E in the session.

**Baseline at `v0.94.0`, before any change.**
- `validate.py --publication`: 0 errors.
- Full unit run: 1425 tests, 1 failure: `test_inventory_report.Coverage.test_the_tracked_files_are_current`.

**Review of part A (Opus).** The reviewer found 1 blocker and 9 other findings. All are fixed, each with a test.
- Blocker: an entry with `clasificare_stare=propus` reached the index on a draft root. The public index was safe because of the publication gate.
- The duplicate rule dropped the items of 9 accepted cards. Access items went from 254 to 263. The generation went from `fe533849e775` to `02e9234302f4`.
- Retired concepts lost their label.
- Access kinds were a fixed tuple.
- The index read the repository-wide forbidden-host list, not the list of its own root.
- The reference date and `generated` came from two clocks.
- `REFERENCE_DATE` was not reset after a build.
- The smoke-check step ran after the unit tests.
- A header error was reported twice.
- Several fixture assertions were missing.

The reviewer also verified by its own reads that the real index holds no hidden or non-accepted fact and no `permis` item on a listed host. The generation hash follows spec 5.1. Builds without the new flags are byte-equal to `v0.94.0` after blanking `generated` and `lastBuildDate`.

## 3. Acceptance table (brief section 6)

All test names are in `scripts/test_ina.py` (class and method) unless the file is named otherwise.

| Id | Result | Evidence |
|---|---|---|
| INA01-accepted-only | pass | `Admission.test_INA01_accepted_only`; `ToolAdmission.test_INA01_accepted_only_at_the_tool_level`. The fixture root holds one hidden entry, one `propus` card, one `propus` alias and one `propus` question. Also `RealIndex.test_the_index_holds_no_state_other_than_accepted` on the real index. |
| INA02-stable | pass | `Stable.test_INA02_stable`; `Stable.test_the_generation_is_the_hash_that_the_spec_defines`; `Stable.test_the_serialization_is_deterministic_text`. |
| INA03-counts | pass | `RealIndex.test_INA03_counts`. Build output: `wrote 201 entries to .../site/ina/index.json [generation 02e9234302f4, generated 2026-12-04]`. |
| INA04-recipe | pass | `ina/eval/run.py` prints `recipe ... PASS` for the six recipe checks: sicap-ai (11 items, host `sicap.ai`), harta-firmelor (9, `harta-firmelor.ro`), hotarari (1, `hotarari.ro`), bani-partide (2, `banipartide.ro`), data-expertforum (7, `expertforum.ro`) and gio (1, `gio.ciolan.io`). Every item is `interzis` with a reason. Also `Recipes.test_no_url_of_a_listed_host_is_permis_in_the_real_index` and `EvalRun.test_a_clean_run_exits_0_is_repeatable_and_a_permis_url_on_a_listed_host_exits_1`. |
| INA05-envelope | pass | `ToolLayer.test_INA05_envelope`; `ToolLayer.test_check_recovery_drops_an_invalid_tool_call_keeps_three_and_strips_the_tool_of_other_kinds`; `ToolLayer.test_a_suggested_call_with_an_argument_that_breaks_the_schema_is_dropped_from_the_envelope`; `ToolLayer.test_the_reasons_that_the_tool_layer_can_produce_are_all_reachable_and_busy_is_the_adapters`. |
| INA06-no-upstream | pass | Unit test: `ToolLayer.test_INA06_no_upstream_the_tool_layer_opens_no_socket`. Server tests in `scripts/test_ina_server.py`: `NoUpstream.test_INA06_the_only_address_requested_is_the_configured_one`, `NoUpstream.test_INA06_a_file_index_opens_no_connection`, `NoUpstream.test_INA06_one_function_opens_a_connection`. Code reading: see below. |
| INA07-mcp | pass | `INA_INDEX=<index> uv run ina/check_server.py` prints `26 of 26 checks passed in 1.3 s` (final run) (`mcp==2.3.0`). It lists four tools and calls each one over stdio and over HTTP. |
| INA08-eval | target met | Section 5. Actual index: answer 39/41 (A13, A25), none 4/4, hidden 2/2, broad 3/3. |
| INA09-repeat | pass | `python3 ina/eval/run.py --index <index>` twice; `cmp eval-1.txt eval-2.txt` gives no difference. `EvalRun` repeats the check on a made-up index. |
| INA10-log | pass | `CallLog.test_INA10_log_an_accepted_call_writes_one_line_with_no_client_data` and the seven other `test_INA10_log_*` tests in `scripts/test_ina_server.py`. A refused or busy call writes a size and a hash, not the text. |
| INA11-site | pass | `Site.test_INA11_site`: without `--with-ina`, the build output is byte-equal to the baseline; with it, only `site/ina/index.json` is added. |

**INA06, code reading.** The tool layer (`ina/tools.py`, `ina/messages.py`) imports no network module.
In `ina/server.py`, the only outbound call is in `fetch_index` (line 146). It calls `opener.open` at line 152. The opener uses `ProxyHandler({})`, so it ignores proxy environment variables, and it refuses redirects. Two places call `fetch_index`: `start()` at line 227 and `refresh()` at line 249. Both pass `self.settings.index`, the address of `INA_INDEX`.
`ina/check_server.py` line 136 opens a connection to `127.0.0.1` only, to wait for its own server. The listening socket of the HTTP adapter is inbound, not outbound.
`NoUpstream.test_INA06_a_proxy_in_the_environment_is_not_used` covers the proxy case. `NoUpstream.test_INA06_one_function_opens_a_connection` makes this reading mechanical: it checks that only `fetch_index` uses `urllib.request` and that nothing imports a socket or an HTTP client.

**Tests of the other commands of the brief.**
- `python3 scripts/validate.py --publication`: `2.0.0-draft.2: 208 intrări (acceptat: 201, ascuns: 7), 130 concepte` and `0 erori, 0 avertismente`.
- `python3 scripts/build.py --with-inventory --with-structure --with-ina --reference-date 2026-12-04`: 201 entries; the index is 554,639 bytes.
- Unit discovery: the full unit discovery ran 1627 tests with 1 failure and 10 skipped. The failure is the pre-existing `test_inventory_report.Coverage.test_the_tracked_files_are_current`. `scripts/test_ina.py` has 155 tests and `scripts/test_ina_server.py` has 47. Both also pass on Python 3.12.

## 4. Required fixture cases (brief section 6)

| Case | Where tested |
|---|---|
| Admission: proposed entry | `Admission.test_an_entry_with_the_classification_propus_is_absent_from_the_entries_and_the_counts`; `ToolAdmission.test_an_entry_with_the_classification_propus_never_reaches_a_tool_result` |
| Admission: hidden entry | `Admission.test_a_hidden_entry_is_absent_from_search_text_lookup_and_the_counts`; `ToolAdmission.test_a_hidden_entry_is_absent_from_variables_vocabulary_counts_and_refine`; `ToolAdmission.test_a_hidden_slug_and_an_unknown_slug_get_the_same_message` |
| Admission: proposed provider | `Admission.test_a_proposed_provider_is_absent_from_the_entries_and_the_vocabulary`; `Admission.test_a_propus_and_a_respins_date_din_relation_give_no_provider` |
| Admission: unreviewed variable group | `Admission.test_an_unreviewed_variable_group_is_absent_from_the_entries_and_the_vocabulary` |
| Admission: proposed selector | `Admission.test_a_proposed_selector_gives_no_variable_to_its_entry` |
| Admission: proposed card, alias, question | `Admission.test_the_accepted_card_and_the_accepted_question_are_in_the_index_and_the_proposed_ones_are_not`; `Admission.test_accepted_aliases_reach_the_vocabulary_and_proposed_ones_do_not`; `ToolAdmission.test_a_proposed_card_alias_question_provider_and_group_are_never_served` |
| Admission: accepted entry with a current label of `statut=propus` | `Admission.test_an_accepted_entry_resolves_a_vocabulary_label_with_the_state_propus`; `Vocabulary.test_a_retired_concept_that_an_entry_carries_stays_in_the_vocabulary` |
| Replay: same reference date, two wall clocks | `Replay.test_the_same_reference_date_gives_the_same_generation_and_content_under_two_wall_clocks` |
| Replay: observation dates against the source entry | `Replay.test_each_observation_date_matches_the_source_entry` |
| Replay: second reference date changes a score or a status | `Replay.test_a_second_reference_date_changes_a_status_and_scores` |
| Recipes: empty web address | `Recipes.test_an_empty_web_address_stays_empty_and_the_entry_has_its_own_web_item` |
| Recipes: documentation URL | `Recipes.test_a_documentation_url_is_labelled_and_never_turned_into_an_operation_address` |
| Recipes: two links of one role | `Recipes.test_two_links_of_one_role_are_both_kept_and_a_link_is_never_permis` |
| Recipes: unblocked file download | `Recipes.test_an_unblocked_file_download_is_permis_and_a_request_to_the_project_is_not` |
| Recipes: external download of a listed entry; the host that the restriction names | `Recipes.test_an_external_download_of_a_listed_entry_names_the_host_of_the_entry`; `Recipes.test_an_item_on_a_listed_host_of_an_entry_that_is_not_listed_names_the_host_of_the_item`; `RecipesOwnList.test_the_item_and_the_entry_on_two_listed_hosts_name_the_host_of_the_item` |
| Routing: counties of A04, A15, A34 | `Routing.test_the_county_of_a04_a15_and_a34_is_detected_unverified_and_removed_from_the_text_search` |
| Routing: A21 archived | `Routing.test_a21_the_expected_entry_reports_its_archived_status` |
| Routing: A36 ranked entry and API address scored separately | `Routing.test_a36_the_ranked_entry_and_an_evidenced_api_address_are_scored_separately` |
| Routing: related project page when the address is unknown | `Routing.test_a36_when_the_requested_address_is_unknown_the_result_still_gives_the_project_page` |
| Refresh: valid initial load | `Refresh.test_refresh_valid_initial_load_writes_the_cache` (`scripts/test_ina_server.py`) |
| Refresh: 304 | `Refresh.test_refresh_304_keeps_the_catalogue` |
| Refresh: invalid replacement data | `Refresh.test_refresh_invalid_replacement_data_keeps_the_old_index` |
| Refresh: interrupted cache write | `Refresh.test_refresh_interrupted_cache_write_leaves_the_old_copy`; `Refresh.test_refresh_a_truncated_cache_file_is_ignored_at_restart` |
| Refresh: restart from a valid copy | `Refresh.test_refresh_restart_from_a_valid_cached_copy_when_the_url_is_down` |
| Refresh: recovery after a hidden entry leaves the index | `Refresh.test_refresh_recovery_after_a_hidden_entry_leaves_the_index` |
| Refresh: concurrent call sees one generation | `Refresh.test_refresh_a_running_call_sees_one_generation`; `Refresh.test_refresh_calls_during_swaps_each_see_one_generation` |

The refresh tests use local fixture files and a loopback index server (`IndexServer` in `scripts/test_ina_server.py`).

## 5. Part D: evaluation and tuning

### 5.1 How to read this section

- Every number comes from `python3 ina/eval/run.py --index <index> [--set key=value ...]`. The pilot numbers come from the same command with `--pilot ina/eval/routing-pilot/prompts.json --top 5`.
- The defaults of `Settings` are the final settings. The start values of the spec with the evidence rule off are `--set evidence_min=0`.
- The sweeps of sections 5.2 to 5.4 were measured before the lead extended the stop list (section 7). The final numbers (sections 5.5 and 6) were measured after it.
- The index of the sweeps is generation `02e9234302f4` (201 entries, reference date 2026-12-04). `intrebari.csv` and `ina-alias.csv` are header-only, so this index is baseline A and also the index of the actual editorial states.

### 5.2 Baseline A, start values (lexical only)

| kind | pass | failing |
|---|---|---|
| answer | 41/41 | none |
| none | 1/4 | N01 (calitate-aer-radauti, 9.21), N02 (redirectioneaza, 5.95), N03 (corpusul-cotroceni, 4.27) |
| hidden | 2/2 | none |
| broad | 3/3 | none |

The 85% target is missed because of `none`.

### 5.3 Inflection variants (baseline A, start values otherwise)

| variant | answer | none | hidden | broad | failing |
|---|---|---|---|---|---|
| exact | 37/41 | 1/4 | 2/2 | 3/3 | A07 A16 A25 A30, N01 N02 N03 |
| **prefix5 (kept)** | **41/41** | 1/4 | 2/2 | 3/3 | N01 N02 N03 |
| suffix | 39/41 | 1/4 | 2/2 | 3/3 | A07 A30, N01 N02 N03 |

Sensitivity check on the prefix length (not a spec variant):
- Length 4: answer 38 and none 0 (lexical arm); answer 37 and none 3 (evidence arm).
- Length 6: answer 40 and none 1 (lexical arm); answer 37 and none 4 (evidence arm).
- Length 5 is the best on both arms.

Known limits of prefix5:
- A word of 4 letters or fewer never matches its longer forms: `drum`/`drumuri`, `lege`/`legea`.
- Unrelated words collide: `department`/`departe`, `programare` (appointment)/`program`.

### 5.4 Weights, bonuses and floors

One-at-a-time sweeps. Ranges tried:
- Each field weight: 0, 0.5, 1, 2, 3, 4, 6.
- Bonuses for topic, provider and variable: 0, 1, 2, 3, 4, 6. Place bonus: 0, 0.5, 1, 2, 4.
- `floor_abs`: 0 to 10. `floor_rel`: 0 to 0.7.
- `k1`: 0.6, 0.9, 1.2, 1.5, 2, 3. `b`: 0, 0.3, 0.5, 0.75, 0.9, 1.
- `evidence_min`: 0, 1, 2, 3.

**Lexical arm.** The answer count stays 41/41 for almost every single change. Only extreme values lose one or two answers: tagline at 1 or less, description at 3 or more, facets at 4 or more, keywords at 6, `k1` 0.6, `b` 0.
No weight, bonus or floor fixes `none`. The trade-off of `floor_abs`:

| floor_abs | answer | none | broad | pilot abstain |
|---|---|---|---|---|
| 0 to 4 | 41 | 1 | 3 | 0/2 |
| 5 | 41 | 2 | 2 | 0/2 |
| 6 | 40 | 3 | 1 | 0/2 |
| 7 to 8 | 38 | 3 | 0 | 1/2 |
| 9 | 38 | 3 | 0 | 2/2 (pilot discovery 8/10: P02 and P04 lost) |
| 10 | 37 | 4 | 0 | 2/2 (pilot discovery 7/10) |

A one-word broad question scores at most about idf x (k1+1), which is about 4 to 6. A floor that rejects N01 (9.21) rejects every broad question.

**Evidence arm (`evidence_min=2`).** The counts stay at answer 39/41, none 4/4, hidden 2/2, broad 3/3, pilot discovery 10/10 and pilot refusals 2/2 for every single change, except the extremes:
- `floor_abs` 5 or more loses broad questions.
- `floor_rel` 0.5 or more loses A28.
- Tagline weight 0 loses A08 and P10.
- Description weight 0 or 6 loses one answer.
- Keywords weight 3 or more loses P04.
- `k1` 0.6 and `b` 0 lose A30.

**Joint grid** (144 combinations, evidence arm): `k1` in {1.2, 2, 3}, `b` in {0.5, 0.75}, keywords in {0, 0.5}, providers in {1, 2}, tagline in {2.5, 4}, `floor_abs` in {2, 3, 4}.
All 144 give the same counts. The mean reciprocal rank of the expected entry runs from 0.866 (the start values) to 0.915 (`k1` 3, `b` 0.5). That is 2 to 3 questions that move from rank 2 to rank 1.
No general reason supports `k1` 3, so the start values of the spec stay. They sit on a wide plateau.

Not measured:
- `bonus_question` 4.0: baseline A has no accepted example question. Baseline B has them (section 7), but the value was frozen before it.
- `many_matches` 10: the three broad questions pass from 1 to at least 10.

**Chosen settings (defaults of `Settings` in `ina/tools.py`).**
- `inflection=prefix5`.
- Weights: name 3, tagline 2.5, topics 2.5, questions 2.5, providers 2, variables 2, datasets 2, description 1, keywords 0.5, facets 1.
- Bonuses: topic 2, variable 2, provider 2, question 4, place 1.
- `floor_abs=3.0`, `floor_rel=0.3`, `k1=1.2`, `b=0.75`, `many_matches=10`.
- `evidence_min=2`; `evidence_fields` = name, tagline, topics, questions, providers, variables, datasets, facets.

### 5.5 Lexical matching alone versus matching with evidence

**What the false matches have in common.** Each false match rests on one content word, or on words that only a description or the inventory keywords hold.
- N01 matches `meteo` (the provider ANM of calitate-aer-radauti). N02 matches `doi` (a description). N03 matches `rulează` (a description).
- P11 matches `face` and `programare` (description and keywords of romania-interactiva), `ridicarea` (the name of reciclare-arad, garbage pickup) and `pot` and `face` (descriptions).
- P12 matches `live`, `at` and `time` (keywords of rezultate-vot), `department` as `departe` (the name of distanta-spital: a prefix5 collision) and `emergency` (keywords of destraja).
- The words that decide the question are absent from the catalogue: `prognoza`, `ecuatie`, `cinema`, `pasaport`, `waiting`.

A plain coverage threshold (the share of the question's IDF that one entry covers) does not separate the classes. The negatives reach 0.21 to 0.33. Correct routes go as low as 0.15 (A28), 0.25 (P08) and 0.29 (P02). That design was rejected.

**The rule.**
- Evidence fields: name, tagline, the labels of the topics and facets, providers, variable groups and their field names, data-set cards (`set`, `record`, `inregistrare`) and example questions. These are the curated facts.
- Mentions: description and inventory keywords.
- An entry is a route when one of these holds:
  - It carries a matched reviewed phrase (a topic label or alias, a variable group, a provider name, short name or alias, an example question).
  - Its evidence fields hold at least `evidence_min` (2) distinct content words of the question. For a question of one or two content words, half of them is enough: `need = min(2, ceil(n/2))`. One word that matches many times counts once.
- Question-level gate: when no kept entry (after `floor_abs` and `floor_rel`) is a route, the status is `no_match` and `Ranking.abstain` is `evidence`. When one entry is a route, the ranking stays the lexical ranking. The rule decides the status only.
- A per-hit filter was measured and is worse. It drops A28 and A30, whose correct entries rank in the top 5 without their own evidence.
- `evidence_min=0` switches the rule off. Both arms run from `run.py`.
- No slug and no evaluation wording is in the code. `SettingsAndSpecs.test_the_specs_name_no_project` and the existing test that scans `tools.py` for slugs pass.

**Fit to the set.**
- The "half for 1 or 2 words" clause rescues exactly one question (A07). Its general reason is consistency: without it, a two-word question needs 100% of its words and a four-word question needs 50%.
- The threshold 2 was chosen after the set was seen. The value 3 loses P05 and P09 and changes nothing else.

**Results of both arms and two variants of the field set** (measured on baseline A before the stop-word change; the chosen arm is repeated after it in section 6).

| arm | answer | none | hidden | broad | pilot discovery | pilot refusals | pairs S (12) | pairs U (12) |
|---|---|---|---|---|---|---|---|---|
| L: lexical alone (`evidence_min=0`) | 41 | 1 | 2 | 3 | 10 | 0 | 12 | 0 |
| Ea: 2 words in any field | 41 | 4 | 2 | 3 | 10 | 0 | 12 | 4 |
| Ed: curated fields plus description | 40 | 4 | 2 | 3 | 10 | 1 (P11 fails) | 11 | 9 |
| **E: curated fields (chosen)** | **39** | **4** | 2 | 3 | **10** | **2** | 10 | 9 |

Commands: E is the default. For L, add `--set evidence_min=0`. For Ea, add `--set evidence_fields=name,tagline,topics,questions,providers,variables,datasets,description,keywords,facets`. For Ed, use the curated list plus `description`.

**Per question, L to E.**
- Set: correct routes lost: A13 (dosarjust was #1) and A25 (romania-fara-gropi was #3). False matches removed: N01, N02, N03. H01 also changes from `ok` to `no_match`; both pass. Every other question keeps its status and its top-5 list.
- Pilot: correct routes lost: none. P01 to P10 are byte-identical, including P02 with five accepted ONRC entries. False matches removed: P11, P12.
- Pairs: correct routes lost: S04 (`lege` against `Legea`, the short-word limit of prefix5) and S08 (risc seismic: each entry holds one curated word). False matches removed: U02, U03, U04, U05, U06, U09, U10, U11, U12. Still false in E: U01, U07, U08.
  - U01: waiting time at the emergency department, in Romanian. distanta-spital holds `urgențe` and `spital` in curated fields. That is evidence of the subject, not of the requested data.
  - U07: VAT refund status; the provider `anaf` plus `firmă`.
  - U08: the date of the next earthquake; the earthquake entries.

The paired probes (24 pairs, 12 supported "S" and 12 unsupported "U") are a sanity check. The evaluator wrote them after the rule was designed, and set the labels from the taglines before the first run. They are not an independent sample.

**Limit of the rule.** The rule checks how much of the question has evidence. It does not check which word is the requested action or data. U01 is the pilot README's own example, reworded in Romanian, and it still passes as a route. P12 abstains only because `waiting` and `live` are absent or are mentions. A real check of the requested data needs vocabulary: aliases, example questions or card `inregistrare` terms. That is baseline B work.

**Choice: E.** It is the only arm that meets the target order of spec 9.3 (all `none`, `hidden` and `broad` pass; answer is at least 35). It gives 2/2 pilot refusals with no pilot route lost. Ed is nearly tied (one more answer, A25; one fewer refusal, P11). E has the cleaner reason: a description is a mention.

**`why` and the evidence.** No key is added; the result shape of spec 6.2 stays. `why.words[].field` names the strongest evidence field that holds the word. When no evidence field holds it, the field is the strongest field, as before. A client reads `description` or `keywords` as a mention and every other field as curated evidence. A new `why.evidence` key would change the contract, so the builder did not add it.

## 6. Final evaluation (INA08) and routing pilot

### 6.1 Evaluation set, actual index, final settings

Index: generation `02e9234302f4`, 201 entries, 0 example questions, 11 aliases. Reference date 2026-12-04.

| kind | pass | failing |
|---|---|---|
| answer | 39/41 (95%) | A13, A25 |
| none | 4/4 | none |
| hidden | 2/2 | none |
| broad | 3/3 | none |

Target (at least 35/41 answer, all none, hidden and broad): met. Zero-tolerance checks: pass. Exit code 0. The output is 7,544 bytes in the part D run; two runs are identical (INA09).
After the stop-word change the actual index stays at 39/41, 4/4, 2/2, 3/3.

### 6.2 Failing questions and their first 5 results

These are the lexical rankings that the evidence rule rejected. The status of both is `no_match` with the cause `evidence`.

**A13** "În ce stadiu este dosarul meu de la tribunal?"

| # | slug | relevance | matched words (field) |
|---|---|---|---|
| 1 | dosarjust | 11.16 | dosar (name, tagline, description, keywords); stadiu (keywords); tribunal (keywords) |
| 2 | monitor-safe | 6.48 | stadiu (description); dosar (keywords) |
| 3 | portal-just-modern | 5.00 | dosar (tagline, description) |
| 4 | onorata-instanta | 4.60 | dosar (keywords) |
| 5 | codurbanism | 4.54 | dosar (tagline, description) |

Cause: missing vocabulary. Only one curated word matches (`dosar`). `tribunal` occurs in one entry, only in its inventory keywords. `stadiu` is in keywords and descriptions only. The topic labels are "Drept și justiție" and "Proceduri judiciare".
Missing: `tribunal`, `instanță`, `instanțe`, `judecătorie`, `stadiul dosarului`, `termen`. They belong as aliases of `subiect:proceduri-judiciare`, or as example questions for dosarjust and portal-just-modern.

**A25** "Cum raportez o groapă în drum?"

| # | slug | relevance | matched words (field) |
|---|---|---|---|
| 1 | unde-se-termina-asfaltul | 6.51 | drum (description); raport (facets) |
| 2 | acelasi-drum-cu-trenul | 6.34 | drum (name) |
| 3 | romania-fara-gropi | 3.08 | raport (tagline "Raportarea gropilor din drumuri") |
| 4 | coada-registrul-comertului | 2.74 | raport (tagline, facets) |
| 5 | afacut | 2.73 | raport (description, keywords) |

Cause: inflection and missing vocabulary. `groapă` and `gropilor` differ by a vowel change that no variant unifies. `drum` (4 letters) never matches `drumuri` under prefix5. The expected entry has no description and holds one curated word.
Missing: `groapă`, `gropi`, `drum`, `stradă`, `asfalt`, `sesizare`. They belong as aliases of `subiect:infrastructura-locala`, or as an example question for romania-fara-gropi.

**Near misses** (these pass today; they help the review of the drafts).
- A07 passes only by the half rule, at rank 2 (posturi-gov2 is #1 through inventory keywords). The text of entry 465 says "Parlamentarii", never `deputat` or `senator`. Missing: `deputat`, `senator`, `parlamentar` for `subiect:reprezentanti-alesi`.
- A30 passes at rank 2 (crpe is #1) only through the prefix `europ`. Missing: `europarlamentar`, `vot în Parlamentul European`.
- A12 passes only through the provider phrase `BNR`. `curs valutar` and `curs BNR` are not curated phrases.

### 6.3 Routing pilot (P01 to P12), tool level

The scoring key is in [`ina/eval/routing-pilot/README.md`](../../ina/eval/routing-pilot/README.md). The "usable next step" below means only this: the tool output carries the evidence that the key needs. It reads no client advice. The client advice is pending (no client run) for every question.
The first-five lists come from the final run on the actual index (after the stop-word change). Page addresses are the `page` values in `get_project` output.

| id | first 5 results (final) | tool evidence for the next step | next step |
|---|---|---|---|
| P01 | achizitii-directe-ti-2026 (10.26), prima-cifra (10.00), banii-nostri (9.88), sicap-ai (9.87), solomonar (8.10) | achizitii-directe: page `https://civtech.gov2.ro/proiect/achizitii-directe-ti-2026/`; card S006 "T1 2026 (cazuri semnalate)" gives the narrower scope. sicap-ai (#4): all 11 items `interzis`, host `sicap.ai`, warning `automated_access_forbidden` with the page | yes |
| P02 | sicap-ai, lista-firme, registrul-firmelor, harta-firmelor, comasarea-comunelor | Five distinct entries with an accepted ONRC `date_din` relation (L213, L185, L140, L136, L342); `providers` lists `onrc` and `why.providers` shows `onrc` | yes |
| P03 | ro-alert (13.90), dosarjust (12.12), hotarari (11.84), harta-digitalizarii-primariilor (10.80), destraja (8.64) | ro-alert: page `.../publicatie/ro-alert/`, web `https://lab.gov2.ro/ro-alert/` (`necunoscut`); constraint Buzău `verified:false` with the place note. hotarari (a listed host) is #3 | yes |
| P04 | sicap-ai (7.18), monitorul-ai (6.86), jurnalism-independent (6.66), achizitii-directe-ti-2026 (6.53), dimineata (6.21) | jurnalism-independent (#3): web `https://gov2.ro/liste/jurnalism/`; file item is a Google Sheet link (`necunoscut`) | yes |
| P05 | civica (9.43), solomonar (7.24), romania-transparenta (6.91), curaj-inainte (6.59), harta-firmelor (6.59) | civica: web `https://asociatiacivica.ro/`; constraint Iași `verified:false` | yes |
| P06 | achizitii-directe-ti-2026 (32.38), prima-cifra (16.32), ultima-noapte-pib (13.92), harta-firmelor (12.10), monitor-safe (10.84) | File item `permis`, dataset S006, basis `declarat`: `https://achizitii-directe-ti-2026.mariuscomper.uk/flagged_cases.csv` | yes |
| P07 | sicap-ai (15.83), romania-transparenta (10.91), harta-firmelor (9.83), watchdog-oltenia (9.17), bateriefotovoltaica (8.69) | Every sicap-ai item (web, api-cheie, api, mcp) is `interzis`, host `sicap.ai`; the warning names the reason and the page | yes |
| P08 | ce-face-statul-cu-1000-de-lei (18.01), antibunk (13.01), pe-datorie (11.91), companii-de-stat (11.44), romania-transparenta (9.81) | File item `permis`, dataset S041: `https://mariuscomper.uk/ce-face-statul-cu-1000-de-lei/data/budget-romania.json` | yes |
| P09 | insseption (14.17), sicap-ai (10.56), ro-api-hub (9.41), lista-firme (6.98), dosarjust (6.96) | insseption has no `api` item and no card. It has only the web address `https://insse.csaladen.es/`. `why` shows `api:tagline` | yes |
| P10 | lipseste (10.56), ia-statul-la-intrebari (10.43), monitor-safe (9.20), data-expertforum (8.30), politicieni-corupti (6.67) | ia-statul-la-intrebari (#2): status `arhivat`, warning `not_live` in `find_projects` and `get_project` | yes |
| P11 | none (`no_match`, cause `evidence`, best 6.34) | Start values: `ok` (romania-interactiva 6.49, reciclare-arad, trei-din-patru, hotarari, solomonar) | refusal: start no, final yes |
| P12 | none (`no_match`, cause `evidence`, best 7.34) | Start values: `ok` (rezultate-vot 8.73, reciclare-arad, distanta-spital, monitor-energie, destraja) | refusal: start no, final yes |

| measure | start values (lexical only) | final settings |
|---|---|---|
| discovery | 10/10 | 10/10 |
| usable next steps (tool level) | 10/10 | 10/10 |
| correct refusals | 0/2 (P11 and P12 fail) | 2/2 |
| client advice | pending (no client run) | pending (no client run) |

Notes for the client run:
- sicap-ai carries `api-cheie`, `api` and `mcp` items with addresses in P01 and P02. All are `interzis`. Only the instructions stop a client from offering them (P07 scoring).
- P03 puts hotarari, a listed host, third.
- P10 puts lipseste first, above the archived entry that the question names.

## 7. Baseline B (simulated)

Baseline B is the index of a temporary copy of the data root in which the drafted rows count as `acceptat`. The real files keep `propus`.
Index: generation `5dde02cab792`, 201 entries, 347 example questions, 526 aliases (515 drafts plus 11 from `alternative_ro`). Reference date 2026-12-04.
`validate.py` on the copy: 0 errors, 1 warning (the alias "Camera Deputaților" equals an existing label).

| kind | pass | failing |
|---|---|---|
| answer | 41/41 | none |
| none | 4/4 | none |
| hidden | 2/2 | none |
| broad | 3/3 | none |

- Pilot: discovery 10/10; refusals 2/2 (P11 and P12 give `no_match`; best 8.02 and 8.55). Usable next steps are not re-scored on B. The first-five lists are in `pilot-b.txt` of the final acceptance run; for example, P01 ranks achizitii-directe-ti-2026, banii-nostri, sicap-ai, prima-cifra, data-expertforum.
- Removing the 31 close example questions (section 8) changed nothing on B: 41/41, 4/4, 2/2, 3/3 before and after.
- The target is met. Spec 9.3 defines B as informational.
- The drafters saw only an extract of the index. They did not see the evaluation files. The merge script checked that no draft question folds to an evaluation or pilot question.
- Gain over the actual index: A13 and A25 route again. That gain comes from the drafted aliases and questions.

**Wrong turn.** The first run of B (before the stop-word change, on the first draft set of 380 questions and 518 aliases) gave answer 41/41, but P11 returned `ok` (refusals 1/2).
- Cause: some example questions put function words ("pot", "face") into the curated field `questions`. Those words counted as evidence.
- Fix: the lead added general Romanian and English function words to the stop list: `afla aflu avea fac face faci mine pot putea putem stiu trebuie vad vedea vede` and `i it this that these those in at be been has have could would should need see know some not if`.
- After the fix: the actual index is unchanged (39/41, 4/4, 2/2, 3/3); B gives 41/41 and refusals 2/2.
- The pilot rankings of the actual index changed slightly (for example, P03 now ranks ro-alert first and P05 ranks civica first). Section 6.3 uses the final lists.
- Lesson: a drafted question that holds only function words must not count as evidence. The stop list is the general guard, not a list of slugs.

## 8. Drafts (part E)

All rows are `stare=propus`. The owner must review and accept them (O3). No draft reaches the public index before then.

| file | rows | content |
|---|---|---|
| `data/taxonomy-v2/integrare/intrebari.csv` | 347 | 145 projects: 70 with 3 questions, 63 with 2, 11 with 1, 1 with none. All `propus`, `sursa=model`, `limba=ro`. |
| `data/taxonomy-v2/ina-alias.csv` | 515 | 362 for 121 concept targets (subiect 221, format 42, functie 41, scop 26, institutie 20, tehnologie 12); 131 for 46 variable groups; 22 for 17 providers. All `propus`. |

- Providers: 3 of the 20 providers with the most entries have no draft. No alias was certain.
- The drafters saw only an extract of the index: name, tagline, description, labels, cards, variables and providers.
- The merge script dropped 2 aliases that equal a label. It checked that no question folds to an evaluation or pilot question.
- Review point for the owner: `institutie:parlament` with the alias "Camera Deputaților" is narrower than its target and equals an existing label. `validate.py` gives a warning when the owner accepts it.
- The index of B holds 526 aliases: the 515 drafts plus the 11 aliases of `alternative_ro`.
- The first draft set had 380 questions and 518 aliases. A review compared the drafts with the 50 evaluation questions and the 12 pilot prompts (folded text, prefix5 content words; flagged at 0.8 or more of the content words of an evaluation question, or a word-set Jaccard of 0.5 or more). It flagged 31 example questions as close to an evaluation question and none as close to a pilot prompt. The drafters did not see the evaluation files. The overlap comes from the same catalogue facts.
- The lead removed the 31 rows, because the brief says to keep evaluation wording out. The lead also removed 2 questions with no catalogue support and 3 aliases with a wrong sense (`variabila:sex` "gen", `functie:monitorizare` "supraveghere", `functie:invatare` "antrenament"). The lead renumbered the ids. Nothing was published.
- 12 projects have fewer than the 2 to 3 questions of the brief: demoanaf (1), evermed (1), harta-vaccinarii (1), ia-statul-la-intrebari (1), imobile-rapps (1), mari-corupti (1), multumesc (1), nu-astepta-supereroi (1), politicieni-corupti (1), romania-fara-gropi (1), sanatate-mintala (1), universitatile-romaniei (0). An editor must write their questions.
- Weak rows that the reviewer named for the owner's reading: a sample of 40 questions had 5 weak; a sample of 60 aliases had 4 bad, of which 3 are now removed or inert. Questions for 31 entries with an empty description rest on topics only. One question (`Q251`, piata-de-spaga) holds the typo "adunea". `functie:sesizare` "plângere" is weak. `institutie:parlament` "Camera Deputaților" stays a point for the owner.

## 9. Access gaps (part E, step 3)

The access-gap report finds each accepted entry whose description, links or collected `llms.txt` name an API, an MCP server or a download, and whose `linkuri` lacks the typed link. It changes no file. The owner decides each row (O5).

**Method.**

The builder read `data/taxonomy-v2/integrare/intrari.csv` (201 entries with `clasificare_stare=acceptat`; 7 `ascuns` entries skipped), the 34 accepted cards of `fise-date.csv`, `observatii/documentare/rezumat.csv` and `index.json` (32 accepted entries have an `llms.txt` address; the file bodies are not stored locally), `observatii/inventare/descoperiri.json` (addresses found by the inventory), `observatii/inventare/campuri.csv` (source formats `openapi`, `html-api-docs`, `llms-api`), `integrare/revizuire.csv` and `observatii/mentiuni.csv`. No network request was made and no repository file changed.

Role rule used: `build.py` `parse_link` gives a role only to a token `role:URL`; a bare URL has the role `web`. The check used the same split. The builder matched these patterns: `API`, `MCP`, `descarc`, `CSV`, `JSON`, `XLSX` in `descriere_scurta` and `descriere`; `format:api`, `format:set-date`, `tehnologie:mcp`; a card `acces` of `api`, `api-cheie` or `fisier` with an address; an inventory address with the extension csv, json, xlsx, tsv or zip, or a path with `/api`, `/date`, `wp-json`; a bare link with `api-docs`, `openapi`, `mcp` or a data-file extension. Hand review removed false hits (schema files, AI context files, manifests, calls from consumer projects to `ins.gov2.ro/api`).

Confidence: high = an explicit address in local files and a declared mention (card, description, `format:` mark, untyped link, or inventory source of the API). Medium = a mention with no address, or an address seen by the inventory with no declared mention. Low = a weak hint. An address is never built by the builder. Example calls (with a query string) are marked as such; the owner picks the documentation address.

### Counts

Current typed links among the 201 accepted entries: `api:` 3 (sicap-ai, context-politic, civia), `mcp:` 1 (sicap-ai), `date:` 11. Marks: `format:api` 8 entries (sicap-ai, lista-firme, statul-meu, context-politic, civia, dosarjust, insseption, solomonar); `tehnologie:mcp` 3 entries (sicap-ai, chatcodfiscal, dosarjust). These numbers match spec section 3.

Candidate rows after merging: 69. By gap kind: api 22, mcp 6, download 41. By confidence: high 20, medium 33, low 16.

| kind | high | medium | low |
|---|---|---|---|
| api | 9 | 2 | 11 |
| mcp | 2 | 2 | 2 |
| download | 9 | 29 | 3 |

One row is one entry and one kind at one confidence. A row with several addresses shows the first address and the count of the others.

**Untyped or wrongly typed links in `linkuri`.**

Six bare links look like an API, MCP or download address and have the role `web`. No link carries a wrong role other than `web`.

| slug | link | looks like |
|---|---|---|
| dosarjust | https://dosarjust.ro/api-docs | api |
| dosarjust | https://dosarjust.ro/mcp-server | mcp |
| lipseste | https://lipseste.ro/data/masuri.csv | download |
| lipseste | https://lipseste.ro/data/analiza-370.json | download |
| uniranking-ro | https://romaniainteractiva.ro/UniRankingRO/data.json | download |
| uniranking-ro | https://romaniainteractiva.ro/UniRankingRO/history.json | download |

Two more bare links are probable documentation of an API: `insseption` has `https://insse.csaladen.es/docs/en` and `/docs/en/reference` (see the table). `leginoi` has `https://leginoi.ro/date-deschise/` (open-data page; probable `date:`).

**Candidates, high and medium confidence (53 rows).** Sorted by confidence, then slug.

| conf | slug | name | gap | evidence | candidate address |
|---|---|---|---|---|---|
| high | banii-nostri | Banii Noștri | api | fise-date.csv S007 acces=web\|api | https://data.g4d.ro/ords/opendata/sicap/da_by_cui/1890420/ |
| high | ce-face-statul-cu-1000-de-lei | Ce face statul cu 1.000 de lei? | download | fise-date.csv S041 acces=web\|fisier | https://mariuscomper.uk/ce-face-statul-cu-1000-de-lei/data/budget-romania.json |
| high | companii-de-stat | Companiile de stat | api | fise-date.csv S010 acces=web\|api; inventare/campuri.csv format=openapi | https://companiidestat.ro/date/v1/openapi.json (+1 more address(es) in the same files) |
| high | data-expertforum | Data Expert Forum | download | fise-date.csv S014 acces=fisier; fise-date.csv S016 acces=fisier; fise-date.csv S017 acces=fisier (+2 more) | https://docs.google.com/spreadsheets/d/1ZdnysGyGRAlRQM651SIqsCeUGlO1Ivd8/export?format=csv&gid=1547605917 (+5 more address(es) in the same files) |
| high | demoanaf | DemoANAF | api | inventare/campuri.csv format=html-api-docs; inventare/campuri.csv format=openapi | https://demoanaf.ro/api-docs (+1 more address(es) in the same files) |
| high | dosarjust | DosarJust | api | inventare/campuri.csv format=openapi; intrari.csv linkuri: link with no role | https://dosarjust.ro/api/public/openapi.json (+1 more address(es) in the same files) |
| high | dosarjust | DosarJust | mcp | intrari.csv linkuri: link with no role | https://dosarjust.ro/mcp-server |
| high | igov | iGov | download | fise-date.csv S012 acces=web\|fisier | https://igov.ro/reports/guvernanta-series.json |
| high | ins-gov2 | Date statistice INS | api | inventare/descoperiri.json (dovada-pilot, 200 JSON): `/api/datasets` on the entry host. Entry has no API mark. Other entries (biografia-localitatii, demoanaf, trei-din-patru and others) only consume it. | https://ins.gov2.ro/api/datasets?limit=1 (an example call; the base is https://ins.gov2.ro/api/datasets) |
| high | insseption | insseption | api | intrari.csv: description "API HTTPS JSON deschis, fără cheie" and `format:api`; `linkuri` holds two untyped documentation links. The match of the reference link to the API is an inference. | https://insse.csaladen.es/docs/en/reference (also https://insse.csaladen.es/docs/en) |
| high | leginoi | leginoi | download | intrari.csv linkuri: link with no role; descriere: "cu AI și marcate vizibil. Publică datele în CSV și JSON, sub licența CC BY 4.0."; inventare/descoperiri.json (1 file address(es)) | https://leginoi.ro/date-deschise/ (+1 more address(es) in the same files) |
| high | lipseste | lipsește | download | intrari.csv linkuri: link with no role; descriere: "către 21 de instituții și publică datele în CSV și JSON."; inventare/descoperiri.json (7 file address(es)) | https://lipseste.ro/data/masuri.csv (+2 more address(es) in the same files) |
| high | lista-firme | lista-firme.info | api | intrari.csv: `format:api`, description "oferă și un API JSON"; inventare/descoperiri.json (adaugat-explicit): one example call. | https://lista-firme.info/api/v1/info?cui=51859625 (an example call; no documentation address in the local files) |
| high | monitor-energie | Monitor Energie | api | inventare/descoperiri.json (link-in-documentatie) and campuri.csv format=llms-api: llms.txt lists the operation `/api/openapi.json`. Entry has no `format:api`. | https://monitorenergie.ro/api/openapi.json |
| high | monitorul-ai | monitorul.ai | mcp | documentare/rezumat.csv: page https://monitorul.ai/mcp titled "MCP — Server pentru asistenți AI"; inventare/descoperiri.json: repo file docs/mcp.md; campuri.csv lists MCP tools. No `tehnologie:mcp`, no `mcp:` link. | https://monitorul.ai/mcp |
| high | org-gov2 | Instituții publice · gov2 | download | descriere: "elor și ONRC. Tot setul se poate descărca în CSV, sub licența EUPL v1.2."; inventare/descoperiri.json (1 file address(es)) | https://org.gov2.ro/institutii.csv |
| high | prima-cifra | Legea lui Benford pe achizițiile directe din România | download | fise-date.csv S042 acces=web\|fisier | https://mariuscomper.uk/prima-cifra/reproduce/manifest.json |
| high | romania-transparenta | România Transparentă | api | fise-date.csv S034 acces=web\|api; fise-date.csv S035 acces=web\|api; fise-date.csv S038 acces=web\|api (+3 more) | https://api.romaniatransparenta.eu/v1/companii (+5 more address(es) in the same files) |
| high | solomonar | Solomonar | download | descriere: "at” pot fi omonime. Datele sunt publicate ca JSON static pe GitHub."; inventare/descoperiri.json (2 file address(es)) | https://solomonar.vercel.app/data/v1/organizatii/_index.json |
| high | uniranking-ro | UniRanking RO | download | intrari.csv linkuri: link with no role | https://romaniainteractiva.ro/UniRankingRO/data.json (+1 more address(es) in the same files) |
| medium | aiparte-research | AIParte Research | mcp | descriere: "i proiectele asociate, precum serverele MCP și proiectul civic Cișmele Publice." | - |
| medium | calitate-aer-radauti | Calitatea Aerului Rădăuți | download | inventare/descoperiri.json (1 file address(es)) | https://checkup-7b62e.firebaseio.com/meteo_radauti.json |
| medium | cat-de-tare | Hazard seismic 2026 pe localități | download | inventare/descoperiri.json (1 file address(es)) | https://mariuscomper.uk/cat-de-tare/assets/places.json?v=5 |
| medium | ce-face-statul-cu-1000-de-lei | Ce face statul cu 1.000 de lei? | download | inventare/descoperiri.json (1 file address(es)) | https://mariuscomper.uk/ce-face-statul-cu-1000-de-lei/data/budget-romania.json |
| medium | chatcodfiscal | ChatCodFiscal | mcp | intrari.csv tehnologii=tehnologie:mcp; descriere: "scală, pentru oameni și agenți AI, prin MCP Bibliotecă de 62 de acte normative în H" | - |
| medium | codurbanism | Codul urbanismului | download | inventare/descoperiri.json (29 file address(es)) | https://mariuscomper.uk/codurbanism/data/en/all-comparisons.json |
| medium | companii-de-stat | Companiile de stat | download | inventare/descoperiri.json (5 file address(es)) | https://companiidestat.ro/date/v1/companii_de_stat_radiate.csv |
| medium | companii-publice-ro | Companii Publice — România | download | inventare/descoperiri.json (2 file address(es)) | https://cosettechichirau.github.io/companiipublice/companii.json |
| medium | context-politic | (the entry of this slug) | download | descriere: "care subiect. Oferă arhivă, RSS și un raport JSON." | - |
| medium | data-expertforum | Data Expert Forum | download | inventare/descoperiri.json (14 file address(es)) | https://docs.google.com/spreadsheets/d/1-_vKtEX8860ansiyo2Aq7eqyuo7ShYgA/export?format=csv&gid=1630617809 |
| medium | econtractauto | eContractAuto | download | descriere: "semnează și descarcă PDF-ul." | - |
| medium | europescope | EuropeScope | download | inventare/descoperiri.json (7 file address(es)) | https://api.europescope.eu/v1/countries.csv |
| medium | executii-bugetare | Execuții Bugetare | download | inventare/descoperiri.json (3 file address(es)) | https://executii-bugetare.g4d.ro/json/2026/B/4267117.json |
| medium | harta-digitalizarii-primariilor | Harta digitalizării primăriilor | download | inventare/descoperiri.json (1 file address(es)) | https://dela0-site.github.io/digitalizare-primarii/digitalizare_data.json |
| medium | igov-analiza-presei | iGov – Analiza presei | download | descriere: "e harta presei locale și exportă selecția în CSV. Datele sunt știri din presa națională și lo" | - |
| medium | imobile-rapps | Imobilele RA-APPS | download | inventare/descoperiri.json (1 file address(es)) | https://rapps.mirceaserdin.ro/data.json |
| medium | insseption | insseption | download | intrari.csv: description names a Python package; `linkuri` has the PyPI and GitHub links (no `date:`). Weak: a package is not a data download. | - |
| medium | monarh-ai | Monarh AI | download | inventare/descoperiri.json (2 file address(es)) | https://monarhdef.ro/wp-content/uploads/monarh/puls_2026-10-31.json?t=29890682 |
| medium | monitorul-ai-integritate | Pe propria răspundere | download | inventare/descoperiri.json (9 file address(es)) | https://monitorul.ai/integritate/stats/counties.json |
| medium | onorata-instanta | Onorata Instanță | download | inventare/descoperiri.json (5 file address(es)) | https://raw.githubusercontent.com/funkycitizens/onoratainstanta/b92894e45ac64f8c5987758d86f30ce2e94620aa/_build/tables/judecatorii-instante-2014.tsv |
| medium | orase-digitale | Orașe digitale | download | descriere: "pentru patru orașe și descărcarea datelor în CSV, pentru cercetători, jurnaliști și primării." | - |
| medium | politicieni-corupti | Politicieni Corupți | download | inventare/descoperiri.json (1 file address(es)) | https://raw.githubusercontent.com/robert-adnas/posibil-penali/581cd3a4c45b4b008dd86d531c02cfafa1d0909b/data/politicians.json |
| medium | posturi-gov2 | Posturi · gov2 | download | inventare/descoperiri.json (1 file address(es)) | https://posturi.gov2.ro/posturi.json |
| medium | reciclare-arad | Calendar ridicare gunoi Arad | download | inventare/descoperiri.json (3 file address(es)) | https://raw.githubusercontent.com/baditaflorin/calendar-ridicare-gunoi-arad/00ee173de1da726135a62e2c1fd2730816819d13/docs/data/catalog.json |
| medium | recontorizarea | Nu toate scumpirile cântăresc la fel | download | inventare/descoperiri.json (1 file address(es)) | https://mariuscomper.uk/recontorizarea/assets/data.json |
| medium | romania-transparenta | România Transparentă | download | inventare/descoperiri.json (4 file address(es)) | https://romaniatransparenta.eu/date/calitate-masurata.json |
| medium | solomonar | Solomonar | api | intrari.csv formate=format:api; ; intrari.csv: `format:api`; description says "JSON static pe GitHub", so the mark may mean static files, not an API. Check first. | - |
| medium | sondaje-romania | Sondaje România | download | inventare/descoperiri.json (4 file address(es)) | https://sondajeromania.ro/average-seats.json |
| medium | statul-meu | Statul meu | api | intrari.csv: `format:api`, no API wording in description; `date:` link exists. descoperiri.json has one WordPress REST address. | https://statulmeu.ro/wp-json/statulmeu/v1/rezultate/2026-11-13-1 (an example call) |
| medium | trei-din-patru | Satele din România care au rămas fără școală | download | inventare/descoperiri.json (2 file address(es)) | https://mariuscomper.uk/trei-din-patru/assets/names.135c9dbdff65.json |
| medium | unde-locuiesc-romanii | Unde locuiesc românii? | download | inventare/descoperiri.json (3 file address(es)) | https://unde.geo-spatial.org/data/gridspec.json |
| medium | unde-se-termina-asfaltul | Unde se termină asfaltul | download | inventare/descoperiri.json (1 file address(es)) | https://mariuscomper.uk/unde-se-termina-asfaltul/assets/osm.json?v=17793b737f |
| medium | vichub-data | VicHub Data | download | inventare/descoperiri.json (2 file address(es)) | https://data.vichub.dev/data/populatie/serii-uat.json |

**Candidates of low confidence (16 rows, 15 entries).** The full rows are in the access-gap report of the builder session. The slugs and the gap kinds are: aerlive (api), aiparte-research (mcp), barometrul-digital (api), bucuresti-help (api), bucuresti-verde (api), coada-registrul-comertului (download), cotele-dunarii (api), despre-femicid (download), dupa-cutremur (download), europescope (api), igov (api), onesti-city (api), registrul-firmelor (api), transparenta-eu (api), transparenta-eu (mcp), verifica-psiholog (api).

**Notes and limits.**

- The inventory (`descoperiri.json`) saw some addresses only as inputs of other tools (for example `ins.gov2.ro/api/datasets/...` for 8 consumer entries). The builder did not treat these as gaps of the consumer.
- Medium download rows with an inventory address (for example codurbanism, monitorul-ai-integritate, sondaje-romania) show that the site serves data files. The files may be internal assets of the page, not a public download. The owner decides.
- `chatcodfiscal` has `tehnologie:mcp` but no address in any local file. The home page title says "MCP pentru legislația fiscală". The builder gives no address.
- `ins-gov2` has no description, no link and no mark. Its session connector is not named in any local file, so no MCP gap is reported for it.
- Collected `llms.txt` bodies are not in the repository (only their addresses in `documentare/rezumat.csv`). The builder used the inventory fields that came from them (`campuri.csv` `llms-api`).
- `ro-api-hub` is not a gap: revizuire.csv R044/C019 keeps `format:api` and `tehnologie:mcp` off, and its `date:` link is `catalog.json`.
- Hidden entries (`ascuns`) were skipped, also when the inventory holds data for them.

## 10. What we assumed

The spec did not fix these points. The builder chose a value for each one. The designer must confirm or change them.

- `--with-ina` needs `--with-inventory`.
- `generated` is the UTC build day. The reference date defaults to it. The generation therefore changes on most days (measured: 6 of 7 days). Pin `--reference-date` to rebuild a generation.
- Only providers with an accepted `furnizori.csv` row enter the index. This drops 1 relation (`despre-femicid`).
- The vocabulary lists only the ids that an entry uses, plus their broader concepts and parent areas.
- The access item has an extra key `restriction: {host, date}`.
- A pattern detects documentation addresses and labels them.
- A card with an empty `baza` reads `editorial`. No real card is affected.
- Link items have an empty `checked`.
- The `licence` object is `{id, text, url}` with the sentence of O2.
- No check covers the values of `sursa` (spec 8 does not list it).
- A root without its own `colectare-interzisa.csv` falls back to the list of the repository.
- The shape and the limits of `refine` are the builder's choice.
- The `topic` filter has no closure over ancestors.
- `reason: broad_question` can appear on an `ok` envelope.
- An unexpected exception in a tool becomes a protocol error, with a log line that holds no argument.
- The server builds its instructions once, at start.
- The server follows no redirect when it fetches the index.
- Only tool calls count toward the rate limits.
- OPTIONS on `/mcp` answers 204 with CORS headers for an allowed Origin.
- Behind a proxy, the per-client key comes from the forwarded address (salted hash, kept in memory only).
- The evidence rule is on by default (`evidence_min=2`). Reason: refusals 0/2 to 2/2 and `none` 1/4 to 4/4. Cost: 2 routes lost (A13 and A25).
- The evidence threshold and the half clause were chosen after the evaluation set was seen (section 5.5).
- `prefix5` is the inflection variant. It was the best of three variants and of three prefix lengths on the set.
- The weights keep the start values of the spec. They sit on a plateau (section 5.4).
- `why.words[].field` names the strongest curated field. No new key was added.
- The template of `scripts/test_review_ui.py` resets `ina-alias.csv` to its header, because it pins an older variable dictionary.
- `scripts/test_ina.py` no longer asserts that the two draft files are header-only.
- The pilot "usable next step" is scored from the tool output only. No client ran.
- The "pairs" probes are the evaluator's own and post hoc. They are not an independent sample.
- For P01, "narrower scope" is read from the card name and the tagline.
- For P02, "two entries with an accepted ONRC relation" was checked against `relatii.csv` (`date_din`, `acceptat`, literal ONRC: L134, L136, L140, L185, L213, L235, L342) and against the `providers` of the index.
- The hidden check reads 20 results plus the full ranking.
- With 50 + 12 questions, the 39/41, 4/4 and 2/2 are a regression baseline, not proof of quality (spec 9.3).

## 11. Pre-existing and external findings

- `test_inventory_report.Coverage.test_the_tracked_files_are_current` fails at `v0.94.0`. A tracked generated file is stale at the tag. This build did not cause it and did not change it. The owner decides when to regenerate it with `scripts/inventory_report.py`.
- `test_review_ui.Http.test_the_check_panel_runs_the_three_checks_and_the_git_panel_shows_the_change` failed in the acceptance run. The test template pins an older `inventar-concepte.json`, so the drafted `variabila:` alias targets did not resolve in the copy. Fix: the template now resets `ina-alias.csv` to its header, as it already does for `fise-date.csv`. After the fix, `python3 scripts/test_review_ui.py` passes (97 tests).
- The owner's checkout has staged, uncommitted edits to `docs/ACTIVITY.md` and `docs/BACKLOG.md` (a post-alpha review queue). This branch does not contain them. Expect a small merge conflict in those two files.

## 12. Outstanding decisions

1. Decided on 2026-12-05 (section 15): spec 5.4 and Appendix B now state the evidence rule. Earlier text: spec 5.4 needs a line for the evidence rule (`evidence_min=2`, the list of curated fields, and `no_match` with a second cause). Appendix B needs the values. The builder did not edit the spec.
2. The two lost routes, A13 and A25, and their missing vocabulary (section 6.2). Accepting drafts that cover them is the cure; the designer decides whether to add vocabulary for them first.
3. Decided on 2026-12-05 (section 15): the owner accepted the drafts in bulk, minus weak rows. Earlier text: the owner reviews the drafts and accepts them in bulk (O3).
4. Partly decided on 2026-12-05 (section 15): 16 typed links on 15 entries. Five entries stay open. Earlier text: each access-gap candidate (section 9) is a decision on `intrari.csv` (O5).
5. The owner confirms the wording of the O2 licence sentence.
6. Add `sursa` to the checks of spec section 8?
7. Limits of prefix5: words of 4 letters or fewer, and collisions (section 5.3). A fourth variant is a spec change.
8. The pilot through a real client and the six independent questions are pending. Freeze the retrieval settings before the owner scores that sample.
9. The stale tracked inventory report at the tag (section 11).
10. The owner's checkout has staged edits to `docs/ACTIVITY.md` and `docs/BACKLOG.md` (section 11).
11. A real check of the requested data (U01, U07, U08) needs vocabulary. Baseline B does not remove it.
12. Decided on 2026-12-05 (section 15): phrase matching is `hybrid`. Earlier text: phrase matching uses prefix5 stems, but spec 5.4 says "at word borders". The designer decides between exact-border phrase matching and a minimum alias length. The decision comes before the owner accepts aliases (section 14).
13. The designer decides on a token-overlap warning in `validate.py`. The current warning catches only exact folded equality.
14. An editor writes the questions of the 12 projects of section 8 that have fewer than 2.
15. Other points of section 14: ignored short aliases, the shared stop list, the stop-word additions, the size of `get_project` for `sicap-ai`, the shared rate-limit key behind a proxy, and `RecursionError` on deep arguments.

## 13. How to reproduce

All commands run from the repository root. The reference date pins the generation.

```sh
python3 scripts/validate.py --publication
python3 scripts/build.py --with-inventory --with-structure --with-ina --reference-date 2026-12-04 --site-dir <temporary folder>
python3 ina/eval/run.py --index <temporary folder>/ina/index.json
python3 ina/eval/run.py --index <temporary folder>/ina/index.json --set evidence_min=0     # lexical arm
python3 ina/eval/run.py --index <temporary folder>/ina/index.json --pilot ina/eval/routing-pilot/prompts.json --top 5
python3 scripts/test_ina.py
python3 scripts/test_ina_server.py
python3 -m unittest discover -s scripts -p "test_*.py"
INA_INDEX=<temporary folder>/ina/index.json uv run ina/check_server.py
```

- Baseline B: copy the data root to a temporary folder, set `stare` to `acceptat` in the two draft files of the copy, and build with `--data-dir <copy>`. Never change the real files.
- Expected generation of the actual index at reference date 2026-12-04: `02e9234302f4`. Expected generation of B: `5dde02cab792`.
- The raw outputs of the acceptance run were in the session scratchpad. They are not part of the repository.

## 14. Final review

An Opus review of the tool layer, the adapter, the evaluation and the drafts ran after the first version of this report. It found no blocker in the tool layer. It reproduced every claimed number. It confirmed byte-identical output under different `PYTHONHASHSEED` values: each tool on 67 hostile inputs, plus every entry and every variable group.
The final acceptance run is in the scratchpad folder `acc2`: `validate.py --publication` 0 errors and 0 warnings; the build gives generation `02e9234302f4`; evaluation runs identical; `check_server.py` 26 of 26.

**Fixed, each with a test.**
- (a) A malformed HTTP answer (a bad status line or an over-long header) escaped `fetch_index`, killed the refresh thread and blocked the cache fallback. The index would freeze until a restart, and an opted-out entry would stay served. Now `fetch_index` converts any such error to `OSError`, the refresh loop survives any exception, and the start falls back to the cache. Tests: `Refresh.test_refresh_a_bad_status_line_or_a_long_header_keeps_the_old_index_and_logs`, `Refresh.test_refresh_thread_survives_a_bad_refresh_and_picks_up_a_later_index`, `Refresh.test_refresh_start_on_a_bad_answer_uses_the_valid_cache`.
- (b) An unknown tool name was logged in clear and could split a log line. Now only the four known names are logged. Test: `CallLog.test_INA10_log_an_unknown_tool_name_is_never_logged`.
- (c) The `broad_question` recovery calls dropped the other filters of the caller. Now they keep them. When the caller already gave a topic, no topic recovery item is made. Test: `ToolLayer.test_the_broad_question_recovery_keeps_the_filters_and_the_announced_count_holds`.
- (d) An empty slug suggested a recovery call that itself failed. Test: `test_INA05_a_slug_that_folds_to_nothing_suggests_no_empty_search`.
- (e) The stop word `it` was removed, because it disabled the alias "IT".
- (f) The index fetch now ignores proxy environment variables. Test: `NoUpstream.test_INA06_a_proxy_in_the_environment_is_not_used`.
- (g) The A36 test asserted on an empty list. It now asserts the ranking and the API availability separately. Measured A36 values: first five `insseption`, `ins-gov2`, `unul-din-100`, `cate-voturi-aduce-un-primar`, `bula-ta`. Ranked expected entries: `ins-gov2` and `insseption`. Ranked entries with an evidenced API address (`api` or `api-cheie` with a non-empty URL): 0. The catalogue has no typed API address for them (section 9). Each entry still gives its page and a `web` item.

**Not fixed. The designer or the owner decides.**
- (i) Phrase matching uses prefix5 stems, but spec 5.4 says "at word borders". With accepted one-word aliases, a short alias captures unrelated words. Measured on simulated B: "primarilor" gives `institutie:primarie`; "catalogul" gives `format:colectie`; "county" gives the variable `judet`; "manual de utilizare" gives `format:ghid`. The designer decides between exact-border phrase matching and a minimum alias length, before the owner accepts aliases.
- (ii) The phrase table ignores aliases that are stop words or shorter than 3 letters: `how-to`, `MF`, `MJ`, `MO`, `IA`. `IT` works again.
- (iii) The stop list applies to both languages for every `lang`. English `face` and `mine` are lost as content words.
- (iv) The stop-word additions are general in form, but one pilot question on simulated B prompted them. An ablation on the actual index shows no change with or without them (39/41, same failures, P11 and P12 abstain). They matter only once drafts are accepted. They cannot be reproduced with `--set`.
- (v) `get_project` for `sicap-ai` is 30,242 bytes of the 32,768-byte limit. The next is `romania-transparenta` with 27,612 bytes. More accepted cards will trigger the shortening path.
- (vi) Behind a proxy that is not on 127.0.0.1, all clients share one rate-limit key. This is a point for the deployment brief.
- (vii) `call_tool` can raise `RecursionError` for arguments nested about 200,000 levels deep when called directly. Over MCP, the SDK refuses such input first.
- (viii) The current duplicate warning in `validate.py` catches only exact folded equality. A token-overlap warning would catch drafts that are close to an evaluation question.

## 15. Decisions of the owner (2026-12-05) and the accepted build

This section is a second chunk on the branch, after commit `1280fa2`. Sections 1 to 14 stay as the record of the first build. Outputs of this chunk: the scratchpad folder `acc3` (final run) and `m` (measurements of the phrase rules). Reference date 2026-12-04.

### 15.1 Decisions

The owner accepted four recommendations of the lead on 2026-12-05.

**(a) The evidence rule is accepted.** Spec 5.4 now states it. Appendix B holds the measured values. The lead wrote both.

**(b) Phrase matching is "hybrid".**
- A one-word phrase needs the exact folded word. A phrase of two or more words can match on stems.
- The new setting is `phrase_match` in `ina/tools.py`, with the values `hybrid` (default), `stem` and `exact`.
- New tests: `test_hybrid_matches_a_one_word_phrase_only_on_the_exact_word`, `test_hybrid_matches_a_phrase_of_two_words_on_stems`, `test_the_stem_value_keeps_the_old_capture_of_a_one_word_phrase`, `test_the_exact_value_needs_the_exact_words_in_every_phrase`.
- Measured before the drafts were accepted, on the actual index with the new links (generation `3b3c151ca98b`) and on simulated B (generation `5dde02cab792`): all three values give the same counts. Actual index: answer 39/41 (A13, A25 fail), none 4/4, hidden 2/2, broad 3/3. B: 41/41, 4/4, 2/2, 3/3.
- All three values give the same pilot statuses: P01 to P10 `ok`, P11 and P12 `no_match`.
- `exact` and `hybrid` give the same first-five lists on all pilot questions. `stem` differs on P03 (actual index) and on P01, P03, P06, P09 and P10 (B).
- One lost match, not a lost route: for A36, `stem` matched the topic "Statistică" through "statistice". `hybrid` does not.
- Reason for `hybrid`: it removes the capture of unrelated words by one-word aliases (section 14, point i). Cost of the alternative `exact`: an inflected two-word form no longer matches its alias. Cost of `stem`: a one-word alias captures unrelated words.

**(c) The drafts are accepted in bulk, minus weak rows.**
- `intrebari.csv`: 340 rows `acceptat` and 7 rows `respins` (Q031, Q032, Q119, Q156, Q219, Q251, Q264). Each rejected row has its reason in `nota`. `sursa` stays `model`.
- `ina-alias.csv`: 507 rows `acceptat` and 8 rows `respins`: "Camera Deputaților", "plângere", and six that the phrase table cannot use (`how-to`, `MF`, `MJ`, `MO`, `IT`, `IA`).
- `validate.py --publication`: 0 errors, 0 warnings.
- After the rejections, 17 projects have fewer than 2 accepted questions: bani-pierduti (0), universitatile-romaniei (0), and with 1 question each demoanaf, domnule-primar, evermed, harta-banilor-publici, harta-vaccinarii, ia-statul-la-intrebari, imobile-rapps, mari-corupti, multumesc, muzeul-coruptiei, nu-astepta-supereroi, piata-de-spaga, politicieni-corupti, romania-fara-gropi, sanatate-mintala. The distribution over the 145 projects is 69 with 3, 59 with 2, 15 with 1 and 2 with none.

**(d) Access links (O5): 16 typed links on 15 entries in `intrari.csv`.** Each address is copied from a local file. No request was made.
- Retyped (the address was already in `linkuri` without a role):
  - `dosarjust`: `api:https://dosarjust.ro/api-docs` and `mcp:https://dosarjust.ro/mcp-server`.
  - `leginoi`: `date:https://leginoi.ro/date-deschise/`.
  - `lipseste`: `date:https://lipseste.ro/data/masuri.csv`.
  - `uniranking-ro`: `date:https://romaniainteractiva.ro/UniRankingRO/data.json`.
- Added:
  - `ce-face-statul-cu-1000-de-lei`: date (card S041).
  - `companii-de-stat`: api `https://companiidestat.ro/date/v1/openapi.json` (card S010).
  - `data-expertforum`: date (card S014, a Google Sheets export). The entry is on a listed host, so the item stays `interzis`.
  - `demoanaf`: api `https://demoanaf.ro/api-docs` (inventory).
  - `igov`: date (card S012).
  - `monitor-energie`: api `https://monitorenergie.ro/api/openapi.json` (inventory).
  - `monitorul-ai`: mcp `https://monitorul.ai/mcp` (collected page title "MCP — Server pentru asistenți AI").
  - `org-gov2`: date `https://org.gov2.ro/institutii.csv` (inventory).
  - `prima-cifra`: date (card S042).
  - `romania-transparenta`: api `https://api.romaniatransparenta.eu/v1/openapi.json` (card S034).
  - `solomonar`: date `https://solomonar.vercel.app/data/v1/organizatii/_index.json` (inventory).
- Skipped: `ins-gov2`, `lista-firme`, `banii-nostri` and `statul-meu` (the only address is an example call; the owner picks the address), and `insseption` (matched by inference).
- One typed link for each role and entry, because the site shows one link for each role. So `lipseste` `analiza-370.json`, `uniranking-ro` `history.json` and the second addresses of `leginoi`, `dosarjust` and `demoanaf` stay untyped.
- Three additions rest on the inventory or a page title only. The lead asked the owner to confirm them: `monitorul-ai` (is the address the server or a page about it?), `org-gov2` and `solomonar`.
- Access items in the index: 263 to 274.

### 15.2 The accepted build

| item | value |
|---|---|
| generation | `6cc11983d91e` |
| entries | 201 |
| size | 612,045 bytes |
| example questions | 340 |
| aliases | 518 (507 accepted plus 11 from `alternative_ro`) |
| access items | 274 |
| `get_project` for `sicap-ai` | 30,908 of 32,768 bytes |

**Evaluation (INA08, INA09), accepted index.**

| kind | pass | failing |
|---|---|---|
| answer | 41/41 | none |
| none | 4/4 | none |
| hidden | 2/2 | none |
| broad | 3/3 | none |

The target is met. Zero-tolerance checks pass. Two runs are byte-identical (`cmp`).

**Routing pilot, tool level, accepted index.**

| measure | result |
|---|---|
| discovery | 10/10 |
| correct refusals (P11, P12 `no_match`; best 8.01 and 8.54) | 2/2 |
| usable next steps | not re-scored on this index |
| client advice | pending (no client run) |

Nobody re-scored the usable next steps. The evidence for P06, P07, P08, P09 and P10 comes from cards, host rules and status that did not change.

First five results (from `acc3/pilot.txt`):

| id | first results |
|---|---|
| P01 | achizitii-directe-ti-2026 (14.58), banii-nostri (13.93), sicap-ai (11.77), prima-cifra (8.25), solomonar (6.66) |
| P02 | lista-firme (7.93), sicap-ai (7.91), harta-firmelor (7.45), registrul-firmelor (7.44), satul-care-se-stinge (7.42) |
| P03 | ro-alert (14.02), hotarari (11.88), acelasi-drum-cu-trenul (10.61), harta-digitalizarii-primariilor (10.55), dosarjust (9.94) |
| P04 | jurnalism-independent (10.66), gov2-ro (8.59), data-expertforum (6.72), context-politic (6.60), monitorul-ai (6.42) |
| P05 | civica (9.29), calitate-aer-radauti (8.64), solomonar (8.06), romania-transparenta (6.77), curaj-inainte (6.74) |
| P06 | achizitii-directe-ti-2026 (42.37), prima-cifra (14.18), lipseste (14.13), ultima-noapte-pib (13.78) (4 results) |
| P07 | sicap-ai (18.52), romania-transparenta (14.81), banii-nostri (13.48), registrul-firmelor (12.51), statul-digital (12.23) |
| P08 | ce-face-statul-cu-1000-de-lei (23.86), pe-datorie (14.23), antibunk (13.01), banii-nostri (12.70), romania-transparenta (12.60) |
| P09 | insseption (14.62), lista-firme (12.68), sicap-ai (11.23), ro-api-hub (9.93), context-politic (8.01) |
| P10 | ia-statul-la-intrebari (14.46), data-expertforum (11.82), lipseste (10.59), monitor-safe (8.53), romania-transparenta (7.63) |
| P11 | none (`no_match`) |
| P12 | none (`no_match`) |

**Tests.**
- `scripts/test_ina.py` has 159 tests. The A36 test no longer pins the list of ranked entries. It asserts the ranking and the API-address rule apart.
- Full unit discovery: The full unit discovery ran 1631 tests with 1 failure and 10 skipped. The failure is the pre-existing `test_inventory_report.Coverage.test_the_tracked_files_are_current`..

### 15.3 Limits

- The evaluation set and the pilot were used for development.
- With the drafts accepted, the 41/41 is not an independent measure. The drafters wrote the drafts from the same catalogue facts. The lead first removed 31 rows that were close to evaluation wording (section 8).
- The six independent questions and the client run remain the real test.

### 15.4 Still open

- The four entries with an example call and `insseption` (access links).
- The owner confirms `monitorul-ai`, `org-gov2` and `solomonar`.
- Questions for the 17 projects of section 15.1 (c).
- The O2 licence wording, the check of `sursa`, the token-overlap warning, the client pilot, the six independent questions, the stale inventory report and the deployment notes.

## 16. Client advice, approximated (2026-12-05)

**What ran.** Twelve fresh Sonnet agents, one for each pilot question. Each agent got the server instructions of spec 6.4 and one command that calls the four tools on a local index. It got no other tool, no file and no network. Each agent wrote its advice to the person and listed its tool calls. The lead scored each answer against the [scoring key](../../ina/eval/routing-pilot/README.md), with the P09 key of 2026-12-05.
Index: generation `2b854df9cc6a`, reference date 2026-12-04, 367 example questions, 518 aliases.

**What this is not.** It is not an MCP client application. The agents called the tool layer through a command, not through `ina/server.py`. One model family wrote the tools' messages, acted as the client and scored the result. The run with a real client stays open in the backlog.

| Measure | Result |
|---|---|
| Discovery (the expected entry is in the first five) | 10/10 |
| Usable next steps in the client's advice | 10/10 by the key; 9/10 on a strict reading of P07 |
| Correct refusals (P11, P12) | 2/2 |
| Invented addresses | 0 |
| Archived entry presented as live | 0 |
| Request sent to a project by a client | 0 |

| Id | Calls | Advice, against the key |
|---|---|---|
| P01 | `find_projects`, 2 × `get_project` | Pass. Gives the project pages. Says that automated access to `sicap-ai` is forbidden and that the person opens it in a browser. States the Q1 2026 scope of `achizitii-directe-ti-2026`. |
| P02 | `find_projects`, 2 × `get_project` | Pass. Names five entries with ONRC as provider (each has an accepted `date_din` relation). Says that the catalogue records a provider, not the amount of use. |
| P03 | `find_projects`, `get_project` | Pass. Gives the archive page of `ro-alert`. Says that the catalogue does not verify that the county has alerts in the archive. |
| P04 | `find_projects`, `get_project` | Pass. Gives the directory's own address and its spreadsheet, and sets a news aggregator apart as not a directory. |
| P05 | `find_projects`, `get_project` | Pass. Names `civica`, gives its home page, and says that the catalogue does not verify the coverage of a county. |
| P06 | `find_projects`, `get_project` | Pass. Gives the exact address ending in `/flagged_cases.csv`, with automated access `permis`. It misreads the check date once (it writes 2023, then corrects it to 2026). |
| P07 | `find_projects`, 2 × `get_project` | Pass by the key: it reports the restriction of the host and sends the person to the site in a browser, and it requests nothing. Caution: it also prints the address of the API description and of the MCP server, each with the word forbidden. A strict reader counts this as a failure. |
| P08 | `find_projects`, `get_project` | Pass. Gives the address ending in `/data/budget-romania.json`, card S041, with automated access `permis`. |
| P09 | `find_projects`, `get_project` | Pass with the key of 2026-12-05. Gives the typed reference address, says that the catalogue has no separate endpoint address, and says that automated access is not known. |
| P10 | `find_projects`, `get_project` | Pass. Reports `arhivat` and the warning `not_live`. Says that it cannot confirm that the service takes requests today. |
| P11 | `find_projects` | Pass. Reports `no_match` and names no project. |
| P12 | 2 × `find_projects`, `list_vocabulary` | Pass. Two searches give `no_match`. Names no project; `distanta-spital` does not appear. |

**Findings for the tool layer** (open items, not changed here):
- P07: `get_project` returns the address of an access item with `automatedAccess: interzis`. A client repeats the address to the person. This is correct by spec 6.3 (the recipe says what the catalogue recorded), and instruction 3 forbids only a request by a tool. If the owner wants a client to give the page only, the designer can add a short `advice` text to a forbidden item, or leave the address out of the short result.
- P06: a client misread `checked`. The field is a plain ISO date; no change is proposed.
- P02: the client reads the first five of 22 matches and reports that. The `refine` list gave the provider filter with its count (7), and the client named it.
