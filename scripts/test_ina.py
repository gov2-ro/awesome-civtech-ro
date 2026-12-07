"""Offline tests of Baby INA, part A: the data files, their checks and the index (docs/specs/baby-ina.md, docs/briefs/baby-ina-build.md).

Every test that needs an edited catalogue uses a temporary package (`ina_fixture.make_root`): links to the real files and copies of the files that it edits.
No test writes into the real data root; `tearDownModule` proves it. The tool layer adds its tests to this file (`ina_fixture.build_index` gives it an index).

Part B (the tool layer, `ina/tools.py`, `ina/messages.py`) is in the classes from `ToolLayer` on.
Acceptance ids: INA01-accepted-only (also at the tool level), INA02-stable, INA03-counts, INA05-envelope, INA06-no-upstream and INA11-site have a test whose name starts with its id.
"""
import contextlib
import io
import csv
import json
import os
import re
import shutil
import socket
import string
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock

import build
import common
import ina_fixture as fx
import ina_index
import taxonomy_v2
from common import ALIAS_COLS, QUESTION_COLS
from ina_fixture import alias, card, question

SCRIPTS = Path(__file__).parent
sys.path.insert(0, str(SCRIPTS.parent))  # the repo root: `ina` is a plain folder of modules (no install step)
from ina import messages, tools  # noqa: E402
TMP = None
BEFORE = {}
REAL_INDEX = None


def setUpModule():
    global TMP, BEFORE, REAL_INDEX
    BEFORE = {p: p.read_bytes() for p in fx.GUARDED}
    TMP = Path(tempfile.mkdtemp(prefix="ina-test-"))
    REAL_INDEX = fx.build_index(common.PUBLIC_ROOT, TMP / "real-site")


def tearDownModule():
    shutil.rmtree(TMP, True)
    for path, data in BEFORE.items():
        assert path.read_bytes() == data, f"a test changed the real file {path}"


def run(*args):
    done = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=SCRIPTS.parent,
                          env={k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"})
    return done.returncode, done.stdout + done.stderr


def entry(index: dict, slug: str) -> dict:
    return next(e for e in index["entries"] if e["slug"] == slug)


class RealFiles(unittest.TestCase):
    def test_the_two_new_files_have_the_header_and_only_known_states(self):
        # The drafted rows of the build are `propus`; only the owner sets `acceptat`, so the test accepts every listed state.
        for path, cols in ((common.PUBLIC_ROOT / common.QUESTIONS_FILE, QUESTION_COLS), (common.ina_alias_path(), ALIAS_COLS)):
            with open(path, encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
                self.assertEqual(list(rows[0].keys()) if rows else cols, cols, path.name)
            self.assertLessEqual({r["stare"] for r in rows}, {"propus", "acceptat", "respins"}, path.name)

    def test_the_question_file_is_declared_in_the_package_as_the_card_file_is(self):
        pachet = json.loads((common.PUBLIC_ROOT / "pachet.json").read_text(encoding="utf-8"))
        self.assertEqual(pachet["headers"][common.QUESTIONS_FILE], QUESTION_COLS)
        self.assertIn(common.QUESTIONS_FILE, pachet["local_files"])
        self.assertEqual(taxonomy_v2.check(common.PUBLIC_ROOT, publication=True)[0], [])

    def test_the_county_list_has_the_two_columns_that_the_server_reads_and_42_rows(self):
        header = fx.read_rows(common.counties_path())[0]
        self.assertTrue(set(common.COUNTY_COLUMNS) <= set(header))
        self.assertEqual(ina_index.county_problems(common.load_counties(), header), [])
        self.assertEqual(len(common.load_counties()), 42)

    def test_the_real_root_passes_validation_with_the_three_files(self):
        code, out = run("scripts/validate.py", "--publication")
        self.assertEqual(code, 0, out)
        self.assertIn("0 erori", out)


class Checks(unittest.TestCase):
    """One test for each error and each warning of spec section 8."""

    CONTEXT = {"slugs": {"a", "b", "hidden"}, "hidden": {"hidden"}, "eval": {ina_index.fold("Care este bugetul orașului?")}}
    ALIASES = {"targets": {"subiect:educatie", "subiect:sanatate", "tema:buget", "variabila:cui", "furnizor:ins", "furnizor:anaf"},
               "labels": {ina_index.fold("Educație"), ina_index.fold("Health")}}

    def questions(self, *rows):
        errors, warnings = ina_index.question_problems(list(rows), self.CONTEXT)
        return [m for _, m in errors], [m for _, m in warnings]

    def good_question(self, **changes):
        return question(**{"id": "Q001", "slug": "a", "intrebare": "Ce date are proiectul?", "limba": "ro", "stare": "propus", "sursa": "editor", **changes})

    def good_alias(self, **changes):
        return alias(**{"tinta": "subiect:educatie", "alias": "abandon școlar", "limba": "ro", "stare": "propus", **changes})

    def aliases(self, *rows):
        errors, warnings = ina_index.alias_problems(list(rows), self.ALIASES)
        return [m for _, m in errors], [m for _, m in warnings]

    def assertHas(self, text, messages):
        self.assertTrue(any(text in m for m in messages), (text, messages))

    # intrebari.csv, errors
    def test_a_good_question_gives_no_message(self):
        self.assertEqual(self.questions(self.good_question()), ([], []))

    def test_question_error_unknown_slug(self):
        self.assertHas("slug necunoscut", self.questions(self.good_question(slug="nu-exista"))[0])

    def test_question_error_id_is_badly_formed(self):
        self.assertHas("id invalid", self.questions(self.good_question(id="X1"))[0])
        self.assertHas("id invalid", self.questions(self.good_question(id="Q1"))[0])

    def test_question_error_id_is_not_unique(self):
        self.assertHas("id duplicat", self.questions(self.good_question(), self.good_question(intrebare="Altă întrebare?"))[0])

    def test_question_error_empty_question(self):
        self.assertHas("lipsește intrebare", self.questions(self.good_question(intrebare=""))[0])

    def test_question_error_over_200_characters(self):
        self.assertEqual(self.questions(self.good_question(intrebare="a" * 200))[0], [])
        self.assertHas("cel mult 200", self.questions(self.good_question(intrebare="a" * 201))[0])

    def test_question_error_language_outside_the_list(self):
        self.assertHas("limba necunoscută", self.questions(self.good_question(limba="fr"))[0])

    def test_question_error_state_outside_the_list(self):
        self.assertHas("stare necunoscută", self.questions(self.good_question(stare="gata"))[0])

    def test_question_error_same_folded_question_twice_for_one_slug(self):
        twice = self.questions(self.good_question(), self.good_question(id="Q002", intrebare="  CE date are, proiectul "))[0]
        self.assertHas("aceeași întrebare", twice)
        self.assertEqual(self.questions(self.good_question(), self.good_question(id="Q002", slug="b"))[0], [])  # the same text for another entry is fine

    # intrebari.csv, warnings
    def test_question_warning_accepted_question_of_a_hidden_entry(self):
        errors, warnings = self.questions(self.good_question(slug="hidden", stare="acceptat"))
        self.assertHas("intrarea ascunsă", warnings)
        self.assertEqual(errors, [])
        self.assertEqual(self.questions(self.good_question(slug="hidden", stare="propus"))[1], [])

    def test_question_warning_equal_to_a_question_of_the_evaluation_set(self):
        errors, warnings = self.questions(self.good_question(stare="acceptat", intrebare="Care este bugetul orasului"))
        self.assertHas("ina/eval/questions.json", warnings)
        self.assertEqual(errors, [])
        self.assertEqual(self.questions(self.good_question(stare="propus", intrebare="Care este bugetul orasului"))[1], [])

    # ina-alias.csv, errors
    def test_a_good_alias_gives_no_message(self):
        self.assertEqual(self.aliases(self.good_alias()), ([], []))

    def test_alias_error_target_not_found(self):
        self.assertHas("tinta nu există", self.aliases(self.good_alias(tinta="subiect:nu-exista"))[0])
        self.assertHas("tinta nu există", self.aliases(self.good_alias(tinta="variabila:nu-exista"))[0])
        self.assertHas("tinta nu există", self.aliases(self.good_alias(tinta="furnizor:nu-exista"))[0])

    def test_alias_error_empty_alias(self):
        self.assertHas("lipsește alias", self.aliases(self.good_alias(alias=""))[0])

    def test_alias_error_over_six_words(self):
        self.assertEqual(self.aliases(self.good_alias(alias="unu doi trei patru cinci șase"))[0], [])
        self.assertHas("cel mult 6", self.aliases(self.good_alias(alias="unu doi trei patru cinci șase șapte"))[0])

    def test_alias_error_language_outside_the_list(self):
        self.assertHas("limba necunoscută", self.aliases(self.good_alias(limba="de"))[0])

    def test_alias_error_state_outside_the_list(self):
        self.assertHas("stare necunoscută", self.aliases(self.good_alias(stare=""))[0])

    def test_alias_error_same_folded_alias_accepted_for_two_targets_of_one_kind(self):
        a, b = self.good_alias(stare="acceptat"), self.good_alias(stare="acceptat", tinta="subiect:sanatate", alias="Abandon  ȘCOLAR")
        self.assertHas("același alias acceptat", self.aliases(a, b)[0])
        self.assertEqual(self.aliases(a, {**b, "stare": "propus"})[0], [])  # a proposed row does not count
        self.assertEqual(self.aliases(a, {**b, "tinta": "furnizor:ins"})[0], [])  # another kind of target does not count

    # ina-alias.csv, warnings
    def test_alias_warning_equal_to_a_label_that_exists(self):
        errors, warnings = self.aliases(self.good_alias(stare="acceptat", alias="educatie"))
        self.assertHas("etichetă", warnings)
        self.assertEqual(errors, [])
        self.assertEqual(self.aliases(self.good_alias(stare="propus", alias="educatie"))[1], [])

    # judete.csv
    def test_county_error_not_42_rows(self):
        rows = [{"cod": f"C{n}", "nume": f"N{n}"} for n in range(41)]
        self.assertTrue(any("41 rânduri" in m for _, m in ina_index.county_problems(rows, ["cod", "nume"])))

    def test_county_error_duplicate_code_and_duplicate_name(self):
        rows = [{"cod": f"C{n}", "nume": f"N{n}"} for n in range(42)]
        self.assertEqual(ina_index.county_problems(rows, ["cod", "nume"]), [])
        found = ina_index.county_problems([*rows[:41], {"cod": "C0", "nume": "Nou"}], ["cod", "nume"])
        self.assertTrue(any("cod duplicat" in m for _, m in found), found)
        found = ina_index.county_problems([*rows[:41], {"cod": "C99", "nume": "N0"}], ["cod", "nume"])
        self.assertTrue(any("nume duplicat" in m for _, m in found), found)

    def test_county_error_missing_column(self):
        self.assertTrue(any("cod" in m for _, m in ina_index.county_problems([], ["nume"])))
        self.assertTrue(any("nume" in m for _, m in ina_index.county_problems([], ["cod"])))

    # the header
    def test_a_wrong_header_is_reported(self):
        self.assertEqual(ina_index.header_problem(QUESTION_COLS, QUESTION_COLS), "")
        self.assertIn("lipsesc coloanele: nota", ina_index.header_problem(QUESTION_COLS[:-1], QUESTION_COLS))
        self.assertIn("coloane necunoscute: x", ina_index.header_problem([*QUESTION_COLS, "x"], QUESTION_COLS))

    def test_validate_reports_the_rows_of_a_temporary_root(self):
        with tempfile.TemporaryDirectory(dir=TMP) as tmp:
            slug = REAL_INDEX["entries"][0]["slug"]
            root = fx.make_root(Path(tmp), questions=[question(id="Q001", slug="nu-exista", intrebare="Ce?", limba="ro", stare="propus"),
                                                      question(id="Q002", slug=slug, intrebare="Ce date are?", limba="ro", stare="acceptat", sursa="editor")],
                                aliases=[alias(tinta="subiect:nu-exista", alias="x", limba="ro", stare="propus")])
            code, out = run("scripts/validate.py", "--data-dir", root)
            self.assertEqual(code, 1, out)
            self.assertIn("intrebari.csv:2: error: Q001: slug necunoscut", out)
            self.assertIn("ina-alias.csv:2: error: subiect:nu-exista «x»: tinta nu există", out)
            self.assertNotIn("Q002", out)

    def test_a_wrong_header_of_the_question_file_is_reported_once(self):
        with tempfile.TemporaryDirectory(dir=TMP) as tmp:
            root = fx.make_root(Path(tmp))
            (root / common.QUESTIONS_FILE).write_text(",".join([*QUESTION_COLS, "x"]) + "\n", encoding="utf-8")
            code, out = run("scripts/validate.py", "--data-dir", root)
            self.assertEqual(code, 1, out)
            self.assertEqual(out.count("intrebari.csv:1: error"), 1, out)  # the package check reports it; check_ina stays silent
            self.assertNotIn("coloane necunoscute", out)

    def test_a_root_that_uses_baby_ina_needs_the_county_list_and_another_root_does_not(self):
        with tempfile.TemporaryDirectory(dir=TMP) as tmp:
            root = fx.make_root(Path(tmp))
            code, out = run("scripts/validate.py", "--data-dir", root)
            self.assertEqual(code, 0, out)
            (root.parent / common.COUNTIES_FILE).unlink()
            code, out = run("scripts/validate.py", "--data-dir", root)
            self.assertEqual(code, 1, out)
            self.assertIn("judete.csv:1: error: lipsește lista județelor", out)
            (root / common.QUESTIONS_FILE).unlink()
            (root.parent / common.ALIAS_FILE).unlink()  # no file of Baby INA: the root does not use it and the missing list is silent
            code, out = run("scripts/validate.py", "--data-dir", root)
            self.assertNotIn("judete.csv", out)


class Admission(unittest.TestCase):
    """INA01: the index holds accepted facts only. One fixture root holds the cases; `self.F` is its index, `self.R` the index of the real data."""

    @classmethod
    def setUpClass(cls):
        cls.R = REAL_INDEX
        cls.tmp = Path(tempfile.mkdtemp(dir=TMP))
        R = cls.R
        slugs = [e["slug"] for e in R["entries"]]
        cls.hidden, cls.asked, cls.carded, cls.proposed_card = slugs[0], slugs[1], slugs[2], slugs[3]
        cls.draft = next(e["slug"] for e in R["entries"][4:] if e["providers"] and e["variables"])  # becomes an entry with the classification `propus`
        cls.related = next(e["slug"] for e in R["entries"][4:] if not e["providers"] and e["slug"] != cls.draft)  # gets a date_din relation that is not accepted
        cls.provider = R["vocabulary"]["providers"][0]["id"]  # becomes a proposed provider
        cls.aliased_provider = R["vocabulary"]["providers"][1]["id"]
        cls.aliased_group = R["vocabulary"]["variables"][1]["id"]
        cls.group = R["vocabulary"]["variables"][0]["id"]  # becomes an unreviewed group
        cls.concept = next(t["id"] for t in R["vocabulary"]["topics"] if t["entries"] > 1)
        cls.picks = {}

        def hide(rows):
            for r in rows:
                if r["slug"] == cls.hidden:
                    r["clasificare_stare"] = "ascuns"
                if r["slug"] == cls.draft:
                    r["clasificare_stare"] = "propus"

        def relate(rows):  # two date_din relations to an accepted provider name, one proposed and one rejected
            source = next(r["nume_sursa"] for r in common.read_csv(common.PUBLIC_ROOT.parent / "furnizori.csv") if r["stare"] == "acceptat")
            for n, state in enumerate(("propus", "respins"), 1):
                rows.append({"id": f"L90{n}", "subiect": cls.related, "predicat": "date_din", "obiect": "", "obiect_literal": source, "camp_sursa": "surse_date",
                             "valoare_sursa": "https://example.org/", "stare": state})

        def propose_provider(rows):
            for r in rows:
                if r["furnizor"] == cls.provider:
                    r["stare"] = "propus"

        def propose(document):
            for g in document["concepte"]:
                if g["id"] == cls.group:
                    g["stare"] = "propus"
            # a selector that alone gives one entry a group: its entry loses the group when the selector is only proposed
            for g in document["concepte"]:
                if g["id"] == cls.group or g.get("stare") != "revizuit":
                    continue
                for s in g["selectors"]:
                    for slug in s["projects"]:
                        alone = sum(slug in t["projects"] for t in g["selectors"]) == 1
                        public = any(e["slug"] == slug for e in R["entries"])  # a selector can still name a hidden entry
                        if alone and public and any(v["id"] == g["id"] for v in entry(R, slug)["variables"]) and not cls.picks:
                            s["stare"] = "propus"
                            cls.picks = {"group": g["id"], "slug": slug}

        cards = [card(id="S901", slug=cls.carded, set="Set acceptat fixture", furnizor="autor", acces="fisier", url_acces="https://example.org/a.csv", stare="acceptat"),
                 card(id="S902", slug=cls.proposed_card, set="Set propus fixture", furnizor="autor", acces="fisier", url_acces="https://example.org/p.csv", stare="propus"),
                 card(id="S903", slug=cls.hidden, set="Set ascuns fixture", furnizor="autor", acces="fisier", url_acces="https://example.org/h.csv", stare="acceptat")]
        questions = [question(id="Q001", slug=cls.asked, intrebare="Întrebare acceptată fixture", limba="ro", stare="acceptat", sursa="editor"),
                     question(id="Q002", slug=cls.asked, intrebare="Întrebare propusă fixture", limba="ro", stare="propus", sursa="model"),
                     question(id="Q003", slug=cls.asked, intrebare="Întrebare respinsă fixture", limba="ro", stare="respins", sursa="editor"),
                     question(id="Q004", slug=cls.hidden, intrebare="Întrebare a intrării ascunse fixture", limba="ro", stare="acceptat", sursa="editor")]
        aliases = [alias(tinta=cls.concept, alias="alias acceptat fixture", limba="ro", stare="acceptat"),
                   alias(tinta=cls.concept, alias="alias propus fixture", limba="ro", stare="propus"),
                   alias(tinta=f"variabila:{cls.aliased_group}", alias="alias variabila fixture", limba="en", stare="acceptat"),
                   alias(tinta=f"furnizor:{cls.aliased_provider}", alias="alias furnizor fixture", limba="ro", stare="acceptat"),
                   alias(tinta=f"variabila:{cls.aliased_group}", alias="alias variabila propus fixture", limba="en", stare="propus"),
                   alias(tinta=f"furnizor:{cls.aliased_provider}", alias="alias furnizor propus fixture", limba="ro", stare="propus")]
        cls.root = fx.make_root(cls.tmp, cards=cards, questions=questions, aliases=aliases, edit_intrari=hide, edit_providers=propose_provider, edit_groups=propose, edit_relations=relate)
        cls.F = fx.build_index(cls.root, cls.tmp / "site")
        cls.text = json.dumps(cls.F, ensure_ascii=False)

    def test_INA01_accepted_only(self):
        F, R = self.F, self.R
        self.assertNotIn(self.hidden, [e["slug"] for e in F["entries"]])
        self.assertNotIn(self.draft, [e["slug"] for e in F["entries"]])
        self.assertEqual(len(F["entries"]), len(R["entries"]) - 2)  # the hidden entry and the entry with the classification `propus`
        for text in ("Set propus fixture", "Set ascuns fixture", "Întrebare propusă", "Întrebare respinsă", "Întrebare a intrării ascunse", "alias propus"):
            self.assertNotIn(text, self.text)
        self.assertIn("Set acceptat fixture", self.text)

    def test_a_hidden_entry_is_absent_from_search_text_lookup_and_the_counts(self):
        F, R = self.F, self.R
        hidden = entry(R, self.hidden)
        self.assertNotIn(hidden["name"], [e["name"] for e in F["entries"]])
        recount = {}  # every count of the vocabulary is the count of the entries that are in the index
        for e in F["entries"]:
            for c in {c for f in ina_index.FACETS for c in e[f]}:
                recount[c] = recount.get(c, 0) + 1
        self.assertEqual({t["id"]: t["entries"] for t in F["vocabulary"]["topics"] if t["entries"]}, recount)
        lost = {c for f in ina_index.FACETS for c in hidden[f]}
        before = {t["id"]: t["entries"] for t in R["vocabulary"]["topics"]}
        after = {t["id"]: t["entries"] for t in F["vocabulary"]["topics"]}
        self.assertTrue(all(after.get(c, 0) == before[c] - self.gone(c) for c in lost))

    def gone(self, concept):
        """How many of the two entries that the fixture takes out (hidden, `propus`) carry the concept."""
        return sum(any(concept in entry(self.R, s)[f] for f in ina_index.FACETS) for s in (self.hidden, self.draft))

    def test_an_entry_with_the_classification_propus_is_absent_from_the_entries_and_the_counts(self):
        draft = entry(self.R, self.draft)
        self.assertNotIn(self.draft, [e["slug"] for e in self.F["entries"]])
        self.assertNotIn(draft["name"], [e["name"] for e in self.F["entries"]])
        count = {}
        for e in self.F["entries"]:
            for c in {c for f in ina_index.FACETS for c in e[f]}:
                count[c] = count.get(c, 0) + 1
        self.assertEqual({t["id"]: t["entries"] for t in self.F["vocabulary"]["topics"] if t["entries"]}, count)
        self.assertEqual({p["id"]: p["entries"] for p in self.F["vocabulary"]["providers"]},
                         {p: sum(p in [x["id"] for x in e["providers"]] for e in self.F["entries"]) for p in {x["id"] for e in self.F["entries"] for x in e["providers"]}})
        self.assertTrue(draft["variables"] and draft["providers"])  # the real index has them: the test proves a change

    def test_a_propus_and_a_respins_date_din_relation_give_no_provider(self):
        self.assertEqual(entry(self.F, self.related)["providers"], [])
        self.assertEqual(entry(self.R, self.related)["providers"], [])

    def test_the_accepted_card_and_the_accepted_question_are_in_the_index_and_the_proposed_ones_are_not(self):
        carded = entry(self.F, self.carded)
        self.assertEqual([d["id"] for d in carded["datasets"]][-1:], ["S901"])
        self.assertTrue(any(a["dataset"] == "S901" and a["url"] == "https://example.org/a.csv" for a in carded["access"]))
        self.assertNotIn("S902", [d["id"] for d in entry(self.F, self.proposed_card)["datasets"]])
        self.assertFalse(any(a["dataset"] == "S902" for a in entry(self.F, self.proposed_card)["access"]))
        self.assertEqual(entry(self.F, self.asked)["questions"], [{"text": "Întrebare acceptată fixture", "lang": "ro"}])

    def test_accepted_aliases_reach_the_vocabulary_and_proposed_ones_do_not(self):
        topic = next(t for t in self.F["vocabulary"]["topics"] if t["id"] == self.concept)
        self.assertIn({"text": "alias acceptat fixture", "lang": "ro"}, topic["aliases"])
        self.assertNotIn("alias propus fixture", json.dumps(topic, ensure_ascii=False))
        variables = {v["id"]: v for v in self.F["vocabulary"]["variables"]}
        self.assertEqual(variables[self.aliased_group]["aliases"], [{"text": "alias variabila fixture", "lang": "en"}])
        providers = {p["id"]: p for p in self.F["vocabulary"]["providers"]}
        self.assertEqual(providers[self.aliased_provider]["aliases"], [{"text": "alias furnizor fixture", "lang": "ro"}])
        self.assertNotIn("propus fixture", json.dumps([variables[self.aliased_group], providers[self.aliased_provider]], ensure_ascii=False))  # a proposed alias of a group or a provider

    def test_a_proposed_provider_is_absent_from_the_entries_and_the_vocabulary(self):
        self.assertNotIn(self.provider, [p["id"] for p in self.F["vocabulary"]["providers"]])
        self.assertFalse([e["slug"] for e in self.F["entries"] if self.provider in [p["id"] for p in e["providers"]]])
        self.assertTrue([e["slug"] for e in self.R["entries"] if self.provider in [p["id"] for p in e["providers"]]])  # the real index has it: the test proves a change
        count = {}
        for e in self.F["entries"]:
            for p in e["providers"]:
                count[p["id"]] = count.get(p["id"], 0) + 1
        self.assertEqual({p["id"]: p["entries"] for p in self.F["vocabulary"]["providers"]}, count)

    def test_an_unreviewed_variable_group_is_absent_from_the_entries_and_the_vocabulary(self):
        self.assertNotIn(self.group, [v["id"] for v in self.F["vocabulary"]["variables"]])
        self.assertFalse([e["slug"] for e in self.F["entries"] if self.group in [v["id"] for v in e["variables"]]])
        self.assertTrue([e["slug"] for e in self.R["entries"] if self.group in [v["id"] for v in e["variables"]]])

    def test_a_proposed_selector_gives_no_variable_to_its_entry(self):
        self.assertTrue(self.picks, "the fixture found no selector to propose")
        group, slug = self.picks["group"], self.picks["slug"]
        self.assertIn(group, [v["id"] for v in entry(self.R, slug)["variables"]])
        self.assertNotIn(group, [v["id"] for v in entry(self.F, slug)["variables"]])
        count = {v["id"]: v["entries"] for v in self.F["vocabulary"]["variables"]}
        removed = sum(group in [v["id"] for v in entry(self.R, s)["variables"]] for s in (self.hidden, self.draft))
        self.assertEqual(count.get(group, 0), {v["id"]: v["entries"] for v in self.R["vocabulary"]["variables"]}[group] - 1 - removed)

    def test_an_accepted_entry_resolves_a_vocabulary_label_with_the_state_propus(self):
        pkg = taxonomy_v2.load(self.root)
        used = {c for e in self.F["entries"] for f in ina_index.FACETS for c in e[f]}
        self.assertTrue(used and all(pkg.concepts[c]["statut"] == "propus" for c in used))  # the labels are all proposed, and the entries use them
        self.assertEqual(fx.references(self.F), [])
        labels = {t["id"]: t["labelRo"] for t in self.F["vocabulary"]["topics"]}
        self.assertTrue(all(labels[c] for c in used))


class Recipes(unittest.TestCase):
    """The access recipe (spec 6.3) on a fixture: an empty web address, a documentation URL, two links of one role, an unblocked file download, and an external
    download that a listed entry owns."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(dir=TMP))
        R = REAL_INDEX
        plain = [e for e in R["entries"] if e["url"] and not common.forbidden(e["url"]) and not e["datasets"] and len(e["access"]) == 1]
        listed = [e for e in R["entries"] if e["url"] and common.forbidden(e["url"]) and not e["datasets"] and len(e["access"]) == 1]
        cls.plain, cls.listed = plain[0], listed[0]
        cls.other, cls.third = plain[1], plain[2]  # entries that are not listed and have no link of the cases above
        cls.row = common.forbidden(cls.listed["url"])
        cards = [card(id="S901", slug=cls.plain["slug"], set="Set documentat", furnizor="autor", acces="web|api", url_acces="|https://example.org/api/openapi.json",
                      baza="declarat", verificat_la="2026-11-01", stare="acceptat"),
                 card(id="S902", slug=cls.plain["slug"], set="Set fără adresă", furnizor="autor", acces="web", url_acces="", baza="observat",
                      verificat_la="2026-11-02", stare="acceptat"),
                 card(id="S903", slug=cls.plain["slug"], set="Set de fișiere", furnizor="autor", acces="fisier|la-cerere", url_acces="https://example.org/data/a.csv|",
                      baza="declarat", verificat_la="2026-11-03", stare="acceptat"),
                 card(id="S904", slug=cls.plain["slug"], set="Set cu cheie", furnizor="autor", acces="api-cheie", url_acces="https://api.example.org/v1", baza="",
                      verificat_la="2026-11-04", stare="acceptat"),
                 card(id="S905", slug=cls.listed["slug"], set="Fișier extern", furnizor="autor", acces="fisier|la-cerere", url_acces="https://files.example.net/data.csv|",
                      baza="declarat", verificat_la="2026-11-05", stare="acceptat"),
                 card(id="S906", slug=cls.other["slug"], set="Primul set cu adresa comună", furnizor="autor", acces="fisier", url_acces="https://example.org/shared.csv",
                      baza="declarat", verificat_la="2026-11-06", stare="acceptat"),
                 card(id="S907", slug=cls.other["slug"], set="Al doilea set cu adresa comună", furnizor="autor", acces="fisier|api", url_acces="https://example.org/shared.csv|https://example.org/shared.csv",
                      baza="declarat", verificat_la="2026-11-07", stare="acceptat"),
                 card(id="S908", slug=cls.other["slug"], set="Set pe o gazdă listată", furnizor="autor", acces="fisier", url_acces="https://files." + cls.row["gazda"] + "/d.csv",
                      baza="declarat", verificat_la="2026-11-08", stare="acceptat"),
                 card(id="S910", slug=cls.third["slug"], set="Set pe adresa intrării", furnizor="autor", acces="web", url_acces=cls.third["url"], baza="observat",
                      verificat_la="2026-11-10", stare="acceptat"),
                 card(id="S909", slug=cls.other["slug"], set="Cerere cu adresă", furnizor="autor", acces="la-cerere", url_acces="https://example.org/cerere",
                      baza="declarat", verificat_la="2026-11-09", stare="acceptat")]

        def links(rows):
            for r in rows:
                if r["slug"] == cls.plain["slug"]:
                    r["linkuri"] = "api:https://a.example.org/api api:https://b.example.org/api date:https://a.example.org/d.csv mcp:https://m.example.org/mcp"
                if r["slug"] == cls.listed["slug"]:
                    r["linkuri"] = "api:https://api." + cls.row["gazda"] + "/v1"

        cls.root = fx.make_root(cls.tmp, cards=cards, edit_intrari=links)
        cls.F = fx.build_index(cls.root, cls.tmp / "site")

    def access(self, slug):
        return entry(self.F, slug)["access"]

    def item(self, slug, kind, dataset="", url=None):
        found = [a for a in entry(self.F, slug)["access"] if a["kind"] == kind and a["dataset"] == dataset and (url is None or a["url"] == url)]
        self.assertEqual(len(found), 1, (slug, kind, dataset, url, found))
        return found[0]

    def test_the_order_of_the_sources_is_cards_then_links_then_the_entry_address(self):
        kinds = [(a["kind"], a["dataset"]) for a in self.access(self.plain["slug"])]
        self.assertEqual(kinds, [("web", "S901"), ("api", "S901"), ("web", "S902"), ("fisier", "S903"), ("la-cerere", "S903"), ("api-cheie", "S904"),
                                 ("api", ""), ("api", ""), ("fisier", ""), ("mcp", ""), ("web", "")])

    def test_an_empty_web_address_stays_empty_and_the_entry_has_its_own_web_item(self):
        a = self.item(self.plain["slug"], "web", "S902")
        self.assertEqual((a["url"], a["basis"], a["automatedAccess"], a["checked"], a["restriction"]), ("", "observat", "necunoscut", "2026-11-02", None))
        own = self.item(self.plain["slug"], "web", "")
        self.assertEqual((own["url"], own["basis"], own["automatedAccess"]), (self.plain["url"], "legatura", "necunoscut"))

    def test_a_documentation_url_is_labelled_and_never_turned_into_an_operation_address(self):
        a = self.item(self.plain["slug"], "api", "S901")
        self.assertEqual((a["url"], a["basis"], a["automatedAccess"], a["checked"]), ("https://example.org/api/openapi.json", "declarat", "permis", "2026-11-01"))
        self.assertTrue(a["label"].endswith(ina_index.DOCUMENTATION_SUFFIX), a["label"])
        self.assertFalse(any(x["url"].startswith("https://example.org/api/") and x["url"] != a["url"] for x in self.access(self.plain["slug"])))
        self.assertTrue(ina_index.is_documentation("https://docs.example.org/") and not ina_index.is_documentation("https://example.org/data/a.csv"))

    def test_two_links_of_one_role_are_both_kept_and_a_link_is_never_permis(self):
        apis = [a for a in self.access(self.plain["slug"]) if a["kind"] == "api" and not a["dataset"]]
        self.assertEqual([a["url"] for a in apis], ["https://a.example.org/api", "https://b.example.org/api"])
        for a in apis:
            self.assertEqual((a["basis"], a["automatedAccess"], a["checked"]), ("legatura", "necunoscut", ""))
        d = self.item(self.plain["slug"], "fisier", "")
        self.assertEqual((d["url"], d["basis"], d["automatedAccess"]), ("https://a.example.org/d.csv", "legatura", "necunoscut"))  # the role `date` is the kind `fisier`
        self.assertEqual(self.item(self.plain["slug"], "mcp", "")["url"], "https://m.example.org/mcp")

    def test_an_unblocked_file_download_is_permis_and_a_request_to_the_project_is_not(self):
        a = self.item(self.plain["slug"], "fisier", "S903")
        self.assertEqual((a["url"], a["basis"], a["automatedAccess"], a["reason"], a["restriction"]), ("https://example.org/data/a.csv", "declarat", "permis", "", None))
        r = self.item(self.plain["slug"], "la-cerere", "S903")
        self.assertEqual((r["url"], r["automatedAccess"]), ("", "necunoscut"))

    def test_an_api_with_a_key_is_unknown_and_an_empty_basis_reads_editorial(self):
        a = self.item(self.plain["slug"], "api-cheie", "S904")
        self.assertEqual((a["automatedAccess"], a["basis"]), ("necunoscut", "editorial"))

    def test_an_external_download_of_a_listed_entry_names_the_host_of_the_entry(self):
        slug, gazda = self.listed["slug"], self.row["gazda"]
        a = self.item(slug, "fisier", "S905")
        self.assertEqual(a["automatedAccess"], "interzis")
        self.assertEqual(a["restriction"], {"host": gazda, "date": self.row["data"]})
        self.assertEqual(a["reason"], self.row["motiv"])
        self.assertEqual(a["url"], "https://files.example.net/data.csv")
        self.assertNotIn("example.net", json.dumps(a["restriction"]))

    def test_two_accepted_cards_with_one_address_keep_both_items_and_the_dataset_ids(self):
        shared = [(a["kind"], a["dataset"]) for a in self.access(self.other["slug"]) if a["url"] == "https://example.org/shared.csv"]
        self.assertEqual(shared, [("fisier", "S906"), ("fisier", "S907"), ("api", "S907")])  # the same address under one kind and two cards, and under a second kind
        own = [(a["kind"], a["dataset"]) for a in self.access(self.third["slug"]) if a["url"] == self.third["url"]]
        self.assertEqual(own, [("web", "S910")])  # the entry address (no card) is dropped when an earlier item has the same kind and address

    def test_an_item_on_a_listed_host_of_an_entry_that_is_not_listed_names_the_host_of_the_item(self):
        self.assertFalse(common.forbidden(self.other["url"]))
        a = self.item(self.other["slug"], "fisier", "S908")
        self.assertEqual((a["automatedAccess"], a["restriction"], a["reason"]), ("interzis", {"host": self.row["gazda"], "date": self.row["data"]}, self.row["motiv"]))
        own = self.item(self.other["slug"], "web", "")
        self.assertEqual(own["automatedAccess"], "necunoscut")  # the entry itself is not listed

    def test_a_request_to_the_project_with_an_address_on_an_unlisted_host_is_unknown(self):
        r = self.item(self.other["slug"], "la-cerere", "S909")
        self.assertEqual((r["url"], r["automatedAccess"], r["reason"], r["restriction"]), ("https://example.org/cerere", "necunoscut", "", None))

    def test_every_item_of_a_listed_entry_is_interzis_with_the_entry_host(self):
        for a in self.access(self.listed["slug"]):
            self.assertEqual((a["automatedAccess"], a["restriction"]["host"]), ("interzis", self.row["gazda"]), a)
        r = self.item(self.listed["slug"], "la-cerere", "S905")
        self.assertEqual((r["url"], r["automatedAccess"]), ("", "interzis"))  # the host check comes before the access-kind rule
        link = self.item(self.listed["slug"], "api", "")
        self.assertEqual(link["restriction"]["host"], self.row["gazda"])  # a subdomain of a listed host is covered

    def test_no_url_of_a_listed_host_is_permis_in_the_real_index(self):
        for e in REAL_INDEX["entries"]:
            for a in e["access"]:
                for url in (a["url"], e["url"]):
                    if url and common.forbidden(url):
                        self.assertEqual(a["automatedAccess"], "interzis", (e["slug"], a))
                if a["automatedAccess"] == "interzis":
                    self.assertTrue(a["reason"] and a["restriction"]["host"] and a["restriction"]["date"], (e["slug"], a))
                else:
                    self.assertEqual((a["reason"], a["restriction"]), ("", None))


class RecipesOwnList(unittest.TestCase):
    """The list of forbidden hosts is the one of the data root, not the one of the repository (spec 6.3): a fixture root with its own list is honoured."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(dir=TMP))
        R = REAL_INDEX
        cls.real_row = next(common.forbidden(e["url"]) for e in R["entries"] if e["url"] and common.forbidden(e["url"]))
        cls.listed = next(e for e in R["entries"] if e["url"] and common.forbidden(e["url"]) and not e["datasets"])
        free = [e for e in R["entries"] if e["url"] and not common.forbidden(e["url"]) and not e["datasets"]]
        cls.entry, cls.second = free[0]["slug"], free[1]["slug"]
        alfa, beta = ({"gazda": h, "motiv": f"motiv {h}", "dovada": "https://example.org/d", "data": d, "nota": ""} for h, d in (("alfa.example", "2026-01-01"), ("beta.example", "2026-02-02")))
        cards = [card(id="S901", slug=cls.entry, set="Pe a doua gazdă", furnizor="autor", acces="fisier", url_acces="https://files.beta.example/d.csv", baza="declarat",
                      verificat_la="2026-11-01", stare="acceptat"),
                 card(id="S902", slug=cls.second, set="Pe gazda listată a depozitului", furnizor="autor", acces="fisier", url_acces="https://" + cls.real_row["gazda"] + "/d.csv",
                      baza="declarat", verificat_la="2026-11-02", stare="acceptat")]

        def entry_on_alfa(rows):
            for r in rows:
                if r["slug"] == cls.entry:
                    r["url"] = "https://alfa.example/"

        cls.root = fx.make_root(cls.tmp, cards=cards, edit_intrari=entry_on_alfa, forbidden=[alfa, beta])
        cls.F = fx.build_index(cls.root, cls.tmp / "site")

    def test_the_item_and_the_entry_on_two_listed_hosts_name_the_host_of_the_item(self):
        items = {(a["kind"], a["dataset"]): a for a in entry(self.F, self.entry)["access"]}
        self.assertEqual(items[("fisier", "S901")]["restriction"], {"host": "beta.example", "date": "2026-02-02"})
        self.assertEqual(items[("fisier", "S901")]["reason"], "motiv beta.example")
        self.assertEqual(items[("web", "")]["restriction"], {"host": "alfa.example", "date": "2026-01-01"})

    def test_a_host_that_only_the_repository_lists_is_not_forbidden_in_a_root_with_its_own_list(self):
        a = next(a for a in entry(self.F, self.second)["access"] if a["dataset"] == "S902")
        self.assertEqual((a["automatedAccess"], a["restriction"]), ("permis", None))

    def test_a_root_without_the_list_uses_the_list_of_the_repository(self):
        root = fx.make_root(Path(tempfile.mkdtemp(dir=TMP)))
        self.assertEqual(ina_index.forbidden_list(root), common.forbidden_rows())
        (root.parent / common.FORBIDDEN_PATH.name).unlink()
        self.assertEqual(ina_index.forbidden_list(root), common.forbidden_rows())
        self.assertTrue(ina_index.forbidden_list(root))


class Vocabulary(unittest.TestCase):
    """The vocabulary follows the files: a retired concept that an entry uses resolves, and the access kinds are the codes of the list `acces_set`."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(dir=TMP))
        R = REAL_INDEX
        cls.slug = next(e["slug"] for e in R["entries"] if e["topics"] and not e["datasets"])
        cls.concept = entry(R, cls.slug)["topics"][0]

        def retire(rows):
            for r in rows:
                if r["id"] == cls.concept:
                    r["statut"] = "retras"

        def add_code(rows):
            rows.append({"lista": "acces_set", "cod": "sql", "eticheta_ro": "SQL", "eticheta_en": "SQL access", "definitie_ro": "Acces direct la o bază de date.", "statut": "propus",
                         "ordine": "5"})

        cls.root = fx.make_root(cls.tmp, cards=[card(id="S901", slug=cls.slug, set="Set SQL", furnizor="autor", acces="sql", url_acces="https://example.org/sql", baza="declarat",
                                                     verificat_la="2026-11-01", stare="acceptat")], edit_concepts=retire, edit_valori=add_code)
        cls.F = fx.build_index(cls.root, cls.tmp / "site")

    def test_a_retired_concept_that_an_entry_carries_stays_in_the_vocabulary(self):
        self.assertIn(self.concept, entry(self.F, self.slug)["topics"])
        self.assertIn(self.concept, [t["id"] for t in self.F["vocabulary"]["topics"]])
        self.assertEqual(fx.references(self.F), [])

    def test_the_access_kinds_are_the_codes_of_the_list_in_file_order_and_mcp(self):
        kinds = [k["code"] for k in self.F["vocabulary"]["accessKinds"]]
        self.assertEqual(kinds, ["web", "fisier", "api", "api-cheie", "la-cerere", "sql", "mcp"])
        sql = next(k for k in self.F["vocabulary"]["accessKinds"] if k["code"] == "sql")
        self.assertEqual((sql["labelRo"], sql["labelEn"], sql["entries"]), ("SQL", "SQL access", 1))
        self.assertEqual([a["kind"] for a in entry(self.F, self.slug)["access"] if a["dataset"] == "S901"], ["sql"])

    def test_the_tool_layer_loads_an_index_with_a_new_access_kind_and_resolves_it(self):
        c = tools.prepare(self.F)
        env = c.call_tool("get_project", {"slug": self.slug})
        self.assertEqual(env["status"], "ok", env)
        self.assertIn("sql", [a["kind"] for a in env["data"]["access"]])
        self.assertIn("sql", [i["id"] for i in c.call_tool("list_vocabulary", {"kind": "access"})["data"]["items"]])


class Replay(unittest.TestCase):
    """One reference date for the build: the same date gives the same index under any wall clock, and another date moves what depends on age."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(dir=TMP))
        stare = {r["slug"]: r["stare"] for r in common.read_csv(common.PUBLIC_ROOT / "intrari.csv")}
        cls.slug = next(e["slug"] for e in REAL_INDEX["entries"] if not stare[e["slug"]])

        def observe(rows):
            for r in rows:
                if r["slug"] == cls.slug:
                    r.update(status="offline", last_capture="2026-06-01", fetched_at="2026-11-02T10:00:00+00:00", updated="2026-10-01", first_seen="2015-03-04",
                             repo_created="", cert_first="", archive_months="60")

        cls.root = fx.make_root(cls.tmp, edit_profile=observe)

    def build(self, day, clock, generated=None):
        class Wall(date):
            @classmethod
            def today(cls):
                return clock

        with mock.patch.object(common, "date", Wall), mock.patch.object(build, "date", Wall):
            return fx.build_index(self.root, self.tmp / f"site-{day}-{clock}", day, generated)

    def test_the_same_reference_date_gives_the_same_generation_and_content_under_two_wall_clocks(self):
        one = self.build(date(2026, 12, 4), date(2020, 1, 1), "2020-01-01")  # `generated` is the one value that the wall clock sets
        two = self.build(date(2026, 12, 4), date(2035, 5, 5), "2035-05-05")
        self.assertEqual((one["generated"], two["generated"]), ("2020-01-01", "2035-05-05"))
        self.assertEqual(one["generation"], two["generation"])
        self.assertEqual(ina_index.serialize({**one, "generated": ""}), ina_index.serialize({**two, "generated": ""}))

    def test_each_observation_date_matches_the_source_entry(self):
        index = self.build(date(2026, 12, 4), date(2020, 1, 1))
        e = entry(index, self.slug)
        self.assertEqual((e["checked"], e["updated"], e["since"], e["status"]), ("2026-11-02", "2026-10-01", "2015-03-04", "offline"))
        path = common.observation_paths(self.root)["profile"]
        profile, site_profile = common.load_profile(path), build.site_profile(path)
        self.assertEqual(profile[self.slug]["fetched_at"][:10], e["checked"])
        for e in index["entries"]:  # every entry, against its row of the profile
            p = profile.get(e["slug"], {})
            self.assertEqual((e["checked"], e["updated"]), ((p.get("fetched_at") or "")[:10], p.get("updated", "")))
            self.assertEqual(e["since"], build.since(site_profile.get(e["slug"], {}))[0])
        self.assertEqual(index["checked"], max(e["checked"] for e in index["entries"]))

    def test_a_second_reference_date_changes_a_status_and_scores(self):
        first = self.build(date(2026, 12, 4), date(2020, 1, 1))
        later = self.build(date(2027, 12, 4), date(2020, 1, 1))
        self.assertEqual(entry(first, self.slug)["status"], "offline")
        self.assertEqual(entry(later, self.slug)["status"], "arhivat")  # offline, and the last Wayback capture is more than a year old
        self.assertNotEqual(first["generation"], later["generation"])
        self.assertTrue(any(entry(first, e["slug"])["score"] != e["score"] for e in later["entries"]))


class Stable(unittest.TestCase):
    def test_INA02_stable(self):
        again = fx.build_index(common.PUBLIC_ROOT, TMP / "again-site")
        self.assertEqual(ina_index.serialize(again), ina_index.serialize(REAL_INDEX))
        other = fx.build_index(common.PUBLIC_ROOT, TMP / "other-site", generated="2030-01-01")
        self.assertEqual(other["generation"], REAL_INDEX["generation"])  # `generated` is outside the hash...
        self.assertEqual(ina_index.serialize({**other, "generated": REAL_INDEX["generated"]}), ina_index.serialize(REAL_INDEX))  # ...and is the only difference
        self.assertNotEqual(ina_index.serialize(other), ina_index.serialize(REAL_INDEX))

    def test_the_generation_is_the_hash_that_the_spec_defines(self):
        import hashlib
        body = {k: v for k, v in REAL_INDEX.items() if k not in ("generated", "generation")}
        text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        self.assertEqual(REAL_INDEX["generation"], hashlib.sha256(text.encode("utf-8")).hexdigest()[:12])
        self.assertTrue(re.fullmatch(r"[0-9a-f]{12}", REAL_INDEX["generation"]))

    def test_the_serialization_is_deterministic_text(self):
        text = ina_index.serialize(REAL_INDEX)
        self.assertEqual(json.loads(text), REAL_INDEX)
        self.assertNotIn("\\u", text)  # literal Unicode, as the spec says
        self.assertNotIn(": ", text[:2000])


class RealIndex(unittest.TestCase):
    def test_INA03_counts(self):
        accepted = [r["slug"] for r in common.read_csv(common.PUBLIC_ROOT / "intrari.csv") if r["clasificare_stare"] == "acceptat"]
        slugs = [e["slug"] for e in REAL_INDEX["entries"]]
        self.assertEqual(slugs, sorted(accepted))
        self.assertEqual(len(slugs), len(accepted))
        self.assertEqual(slugs, sorted({e["slug"] for e in common.public_catalogue(common.PUBLIC_ROOT)}))
        self.assertEqual(fx.references(REAL_INDEX), [])  # every id resolves
        self.assertEqual({e["kind"] for e in REAL_INDEX["entries"]} - {"proiect", "organizatie", "resursa", "publicatie"}, set())

    def test_the_contract_and_the_top_level_keys(self):
        self.assertEqual(REAL_INDEX["contract"], "baby-ina-index/1")
        self.assertEqual(set(REAL_INDEX), {"contract", "generation", "generated", "checked", "catalogue", "licence", "entries", "vocabulary"})
        self.assertEqual(set(REAL_INDEX["vocabulary"]), {"topics", "variables", "providers", "accessKinds", "areas", "counties"})
        self.assertEqual(REAL_INDEX["catalogue"], build.SITE_URL)
        self.assertEqual(ina_index.CATALOGUE_URL, build.SITE_URL)
        self.assertTrue(REAL_INDEX["licence"]["text"])

    def test_an_entry_has_every_field_of_spec_5_3(self):
        names = {"slug", "kind", "name", "tagline", "description", "url", "page", "status", "since", "updated", "score", "checked", "descSrc", "subjects", "topics",
                 "purposes", "capabilities", "formats", "technologies", "institutions", "coverageLevel", "areas", "dataDetail", "dataRelation", "providers",
                 "datasets", "variables", "access", "questions", "keywords"}
        for e in REAL_INDEX["entries"]:
            self.assertEqual(set(e), names, e["slug"])
            self.assertEqual(e["page"], f"https://civtech.gov2.ro/{e['kind']}/{e['slug']}/")

    def test_the_status_score_since_and_updated_are_those_of_the_site(self):
        common.set_reference_date(fx.REFERENCE)  # the date of the index
        try:
            items, _ = build.items_v2(common.PUBLIC_ROOT, TMP / "site-compare")
        finally:
            common.set_reference_date(None)
        by = {i["slug"]: i for i in items}
        for e in REAL_INDEX["entries"]:
            i = by[e["slug"]]
            self.assertEqual({k: e[k] for k in ("status", "score", "since", "updated", "checked", "descSrc")}, {k: i[k] for k in ("status", "score", "since", "updated", "checked", "descSrc")})

    def test_the_vocabulary_has_areas_and_the_42_counties(self):
        v = REAL_INDEX["vocabulary"]
        self.assertEqual(len(v["counties"]), 42)
        self.assertEqual(v["counties"][0].keys(), {"code": 0, "name": 0}.keys())
        self.assertTrue(v["areas"] and all(a["label"] for a in v["areas"]))
        pkg = taxonomy_v2.load(common.PUBLIC_ROOT)
        self.assertEqual([k["code"] for k in v["accessKinds"]], [*pkg.codes["acces_set"], "mcp"])
        self.assertEqual([k["code"] for k in v["accessKinds"]], ["web", "fisier", "api", "api-cheie", "la-cerere", "mcp"])  # today's list

    def test_the_index_holds_no_state_other_than_accepted(self):
        indexed = {d["id"] for e in REAL_INDEX["entries"] for d in e["datasets"]}
        self.assertEqual(indexed - {r["id"] for r in common.load_cards(accepted_only=True)}, set())
        self.assertEqual(indexed & {r["id"] for r in common.load_cards() if r["stare"] != "acceptat"}, set())
        groups = {g["id"]: g for g in json.loads((common.PUBLIC_ROOT.parent / "inventar-concepte.json").read_text(encoding="utf-8"))["concepte"]}
        for v in REAL_INDEX["vocabulary"]["variables"]:
            self.assertEqual(groups[v["id"]]["stare"], "revizuit")
        for e in REAL_INDEX["entries"]:
            for v in e["variables"]:
                self.assertEqual(groups[v["id"]]["stare"], "revizuit")
                self.assertTrue(v["fields"] and v["fields"] == sorted(set(v["fields"])))


class Site(unittest.TestCase):
    """INA11: without --with-ina the build is what it was; with it, one file is added."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(dir=TMP))
        cls.codes = {}
        for name, flags in (("plain", []), ("ina", ["--with-ina"])):
            code, out = run("scripts/build.py", "--with-inventory", "--reference-date", fx.REFERENCE.isoformat(), "--site-dir", cls.tmp / name, *flags)
            cls.codes[name] = (code, out)
        day = datetime.now(timezone.utc).date().isoformat()  # the default reference date is the UTC day that `generated` has
        cls.codes["default"] = run("scripts/build.py", "--with-inventory", "--with-ina", "--site-dir", cls.tmp / "default")
        cls.codes["explicit"] = run("scripts/build.py", "--with-inventory", "--with-ina", "--reference-date", day, "--site-dir", cls.tmp / "explicit")

    @staticmethod
    def files(folder: Path) -> dict:
        found = {}
        for p in sorted(folder.rglob("*")):
            if p.is_file():
                data = p.read_bytes()
                if p.name == "data.json":  # the only clock reading of a build: the time of day
                    data = re.sub(rb'"generated":"[^"]*"', b'"generated":""', data, count=1)
                elif p.name == "summary.json":  # the same clock reading, as `generated_at`
                    data = re.sub(rb'"generated_at":"[^"]*"', b'"generated_at":""', data, count=1)
                elif p.name == "feed.xml":
                    data = re.sub(rb"<lastBuildDate>[^<]*</lastBuildDate>", b"", data)
                found[p.relative_to(folder).as_posix()] = data
        return found

    def test_INA11_site(self):
        for name in ("plain", "ina"):
            self.assertEqual(self.codes[name][0], 0, self.codes[name][1])
        plain, ina = self.files(self.tmp / "plain"), self.files(self.tmp / "ina")
        self.assertEqual(set(ina) - set(plain), {"ina/index.json"})
        self.assertEqual(set(plain) - set(ina), set())
        self.assertEqual([k for k in plain if plain[k] != ina[k]], [])

    def test_a_build_without_the_reference_date_uses_the_utc_day_for_it_and_for_generated(self):
        for name in ("default", "explicit"):
            self.assertEqual(self.codes[name][0], 0, self.codes[name][1])
        default, explicit = self.files(self.tmp / "default"), self.files(self.tmp / "explicit")
        self.assertEqual(set(default), set(explicit))
        self.assertEqual([k for k in default if default[k] != explicit[k]], [])  # the index too: same generation and same `generated`
        index = json.loads(default["ina/index.json"])
        self.assertEqual(index["generated"], datetime.now(timezone.utc).date().isoformat())

    def test_the_reference_date_is_reset_when_the_build_ends(self):
        with tempfile.TemporaryDirectory(dir=TMP) as tmp, mock.patch.object(sys, "argv", ["build.py", "--with-inventory", "--reference-date", "2026-12-04", "--site-dir", tmp]):
            with contextlib.redirect_stdout(io.StringIO()):
                build.main()
            self.assertIsNone(common.REFERENCE_DATE)
        with mock.patch.object(sys, "argv", ["build.py", "--with-ina", "--reference-date", "2026-12-04"]), self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            build.main()  # the error of the arguments comes after the date is set: the date is reset too
        self.assertIsNone(common.REFERENCE_DATE)

    def test_the_command_line_index_is_the_index_of_the_fixture_builder(self):
        built = json.loads((self.tmp / "ina" / "ina" / "index.json").read_text(encoding="utf-8"))
        self.assertRegex(built["generated"], r"^\d{4}-\d\d-\d\d$")
        self.assertEqual(ina_index.serialize({**built, "generated": ""}), ina_index.serialize({**REAL_INDEX, "generated": ""}))
        self.assertIn(f"generation {REAL_INDEX['generation']}", self.codes["ina"][1])

    def test_a_build_without_the_option_removes_an_old_index(self):
        shutil.copytree(self.tmp / "ina", self.tmp / "again")
        code, out = run("scripts/build.py", "--with-inventory", "--reference-date", fx.REFERENCE.isoformat(), "--site-dir", self.tmp / "again")
        self.assertEqual(code, 0, out)
        self.assertFalse((self.tmp / "again" / "ina").exists())

    def test_the_option_needs_the_inventory(self):
        code, out = run("scripts/build.py", "--with-ina", "--site-dir", self.tmp / "none")
        self.assertEqual(code, 2, out)
        self.assertIn("--with-ina needs --with-inventory", out)


# ======================================================================================================================================
# Part B: the tool layer (ina/tools.py, ina/messages.py)
# ======================================================================================================================================

ENVELOPE_KEYS = {"contract", "tool", "status", "reason", "message", "data", "provenance", "warnings", "recovery"}
REASONS = {"", "broad_question", "invalid_input", "unknown_slug", "unknown_variable", "busy", "response_budget"}
LIMIT = tools.MAX_RESULT_BYTES


def web_item(url, state="necunoscut", restriction=None, reason=""):
    return {"kind": "web", "url": url, "dataset": "", "label": "Site", "basis": "legatura", "automatedAccess": state, "reason": reason, "restriction": restriction,
            "checked": "2026-11-01"}


def mini_entry(slug, **values) -> dict:
    e = {"slug": slug, "kind": "proiect", "name": slug.title(), "tagline": "", "description": "", "url": f"https://{slug}.example/",
         "page": f"https://civtech.gov2.ro/proiect/{slug}/", "status": "activ", "since": "", "updated": "2026-11-01", "score": 10, "checked": "2026-11-01",
         "descSrc": "catalog", **{f: [] for f in tools.FACETS}, "coverageLevel": "national", "areas": [], "dataDetail": "", "dataRelation": "date-publice",
         "providers": [], "datasets": [], "variables": [], "questions": [], "keywords": ""}
    e.update(values)
    e.setdefault("access", [web_item(e["url"])])
    return e


def mini_index(entries=None, **vocabulary) -> dict:
    """A small valid index with made-up entries: tie order, floors, places, phrases and limits are exact there. The vocabulary counts come from the entries."""
    inx = {"id": "inx", "name": "Institutul X (INX)"}
    entries = entries if entries is not None else [
        mini_entry("alpha", description="Promovabilitatea la examen, pe județe și localități.", tagline="Rezultate la examen", topics=["subiect:educatie"], providers=[inx],
                   dataDetail="judete", variables=[{"id": "judet", "fields": ["Județ"]}], score=50, access=[web_item("https://alpha.example/"), {
                       **web_item("https://alpha.example/data.csv"), "kind": "fisier", "automatedAccess": "permis", "dataset": "S001"}]),
        mini_entry("beta", description="Examen vechi, promovabilitate", status="arhivat", score=90, topics=["subiect:educatie"]),
        mini_entry("gamma", description="Examen de admitere", score=10),
        mini_entry("delta", description="Examen online", status="offline", score=70),
        mini_entry("epsilon", kind="organizatie", description="Organizație de elevi.", questions=[{"text": "Cum aflu notele elevilor la examen?", "lang": "ro"}]),
        mini_entry("zeta", description="Registrul firmelor", providers=[inx], topics=["subiect:economie"], access=[web_item("https://zeta.example/"), {
            **web_item("https://zeta.example/api"), "kind": "api-cheie"}]),
        mini_entry("eta", description="Date despre firme", access=[web_item("https://eta.example/", "interzis", {"host": "eta.example", "date": "2026-10-27"}, "Termeni")]),
        mini_entry("theta", kind="resursa", description="Carnaval carnaval", topics=["subiect:festival"], score=5),
        *[mini_entry(f"f{n:03d}", description="lorem ipsum dolor sit amet") for n in range(1, 151)],
    ]
    count = lambda key, ident: sum(ident in {x if isinstance(x, str) else x["id"] for x in e[key]} for e in entries)  # noqa: E731
    voc = {
        "topics": [{"id": "subiect:educatie", "scheme": "subiect", "labelRo": "Educație", "labelEn": "Education", "aliases": [{"text": "învățământ", "lang": "ro"}],
                    "broader": [], "entries": count("topics", "subiect:educatie")},
                   {"id": "subiect:economie", "scheme": "subiect", "labelRo": "Economie", "labelEn": "Economy", "aliases": [], "broader": [], "entries": count("topics", "subiect:economie")},
                   {"id": "subiect:festival", "scheme": "subiect", "labelRo": "Carnaval costume", "labelEn": "Festival", "aliases": [], "broader": [], "entries": count("topics", "subiect:festival")},
                   {"id": "subiect:costum", "scheme": "subiect", "labelRo": "Costume", "labelEn": "Costume", "aliases": [], "broader": [], "entries": 0}],
        "variables": [{"id": "judet", "label": "Județ", "definition": "Numele unui județ.", "category": "dimensiune", "family": "geografie", "ambiguities": ["Nu este cod."],
                       "aliases": [], "entries": count("variables", "judet")}],
        "providers": [{"id": "inx", "name": inx["name"], "short": "INX", "type": "institutie-publica", "aliases": [{"text": "institutul de examene", "lang": "ro"}],
                       "entries": count("providers", "inx")}],
        "accessKinds": [{"code": c, "labelRo": c, "labelEn": c.upper(), "entries": sum(any(a["kind"] == c for a in e["access"]) for e in entries)} for c in tools.ACCESS_KINDS],
        "areas": [], "counties": [{"code": "VS", "name": "Vaslui"}, {"code": "SM", "name": "Satu Mare"}, {"code": "IS", "name": "Iași"}]}
    voc.update(vocabulary)
    index = {"contract": tools.INDEX_CONTRACT, "generated": "2026-12-04", "checked": "2026-11-01", "catalogue": "https://civtech.gov2.ro/",
             "licence": {"id": "EUPL-1.2", "text": "Source", "url": "https://example.org/"}, "entries": entries, "vocabulary": voc}
    index["generation"] = tools.generation_of(index)
    return index


def mini(settings=None, **kw) -> tools.Catalogue:
    return tools.prepare(mini_index(**kw), settings)


# Pure lexical matching (the evidence rule off). The made-up entries hold most of their words in the description only, which the evidence rule treats as
# mentions; the feature tests of `ToolLayer` use this so that each one tests its own feature. The class `Evidence` tests the rule; `Routing` uses the defaults.
LEXICAL = tools.Settings(evidence_min=0)


def slugs(env) -> list[str]:
    return [r["slug"] for r in env["data"]["results"]]


def assert_envelope(case: unittest.TestCase, env: dict, tool: str | None = None):
    """The envelope of spec 6.1: the keys, the values, the limits, and a recovery tool call that validates against the schema of its tool."""
    case.assertEqual(set(env), ENVELOPE_KEYS)
    case.assertEqual(env["contract"], "baby-ina/1")
    if tool:
        case.assertEqual(env["tool"], tool)
    case.assertIn(env["status"], ("ok", "no_match", "error"))
    case.assertIn(env["reason"], REASONS)
    case.assertTrue(env["message"] and isinstance(env["message"], str))
    case.assertIsInstance(env["data"], dict)
    case.assertEqual(set(env["provenance"]), {"generation", "checked", "catalogue", "licence"})
    for w in env["warnings"]:
        case.assertEqual(set(w), {"code", "message"})
    case.assertLessEqual(len(env["recovery"]), 3)
    for item in env["recovery"]:
        case.assertEqual(set(item), {"kind", "message", "tool", "arguments"})
        case.assertIn(item["kind"], ("tool_call", "narrow", "retry"))
        case.assertTrue(item["message"])
        if item["kind"] == "tool_call":
            case.assertEqual(tools.argument_problems(tools.SCHEMAS[item["tool"]], item["arguments"]), [])
    case.assertLessEqual(tools.compact_size(env), LIMIT)
    case.assertEqual(json.loads(json.dumps(env)), env)
    if env["status"] == "error":
        case.assertNotEqual(env["reason"], "")


class Messages(unittest.TestCase):
    def test_both_languages_have_the_same_keys_and_the_same_placeholders(self):
        self.assertEqual(set(messages.RO), set(messages.EN))
        fields = lambda text: {f for _, f, _, _ in string.Formatter().parse(text) if f}  # noqa: E731
        for key in messages.RO:
            self.assertEqual(fields(messages.RO[key]), fields(messages.EN[key]), key)
            self.assertNotEqual(messages.RO[key], messages.EN[key], key)

    def test_every_message_key_that_the_tool_layer_uses_exists(self):
        source = (SCRIPTS.parent / "ina" / "tools.py").read_text(encoding="utf-8")
        used = set(re.findall(r'"((?:invalid|error|find|project|variable|vocabulary|warning|recovery)\.[a-z_]+)"', source))
        self.assertTrue(used)
        self.assertEqual(used - set(messages.RO), set())

    def test_t_fills_the_values_and_falls_back_to_romanian_for_an_unknown_language(self):
        self.assertIn("5", messages.t("en", "find.ok", total=5, shown=2))
        self.assertEqual(messages.t("fr", "find.ok", total=5, shown=2), messages.t("ro", "find.ok", total=5, shown=2))
        with self.assertRaises(KeyError):
            messages.t("ro", "no.such.key")


class Parity(unittest.TestCase):
    """The tool layer holds its own copy of the text folding and the generation hash (it imports nothing of `scripts/`). A test keeps both copies equal."""

    def test_the_folding_equals_the_one_of_the_index_build(self):
        for text in ("Câți locuitori a pierdut satul între recensăminte?", "ȘȚĂÎÂ șțăîâ", "Bistrița-Năsăud", "  A_B,C  ", "", "3,5% din impozit"):
            self.assertEqual(tools.fold(text), ina_index.fold(text))

    def test_the_generation_hash_equals_the_one_of_the_index_build(self):
        self.assertEqual(tools.generation_of(REAL_INDEX), REAL_INDEX["generation"])
        self.assertEqual(tools.generation_of(REAL_INDEX), ina_index.generation(REAL_INDEX))


class LoadIndex(unittest.TestCase):
    def test_a_valid_index_loads_from_a_file_and_the_real_index_validates(self):
        path = Path(tempfile.mkdtemp(dir=TMP)) / "index.json"
        path.write_text(ina_index.serialize(REAL_INDEX), encoding="utf-8")
        self.assertEqual(tools.load_index(path), REAL_INDEX)
        self.assertEqual(tools.open_catalogue(path).generation, REAL_INDEX["generation"])

    def test_an_invalid_index_raises_a_clear_exception(self):
        good = mini_index()
        def broken(change):
            index = json.loads(json.dumps(good))
            change(index)
            return index
        cases = {
            "contract": broken(lambda i: i.update(contract="baby-ina-index/9")),
            "missing top key": broken(lambda i: i.pop("licence")),
            "no entries": broken(lambda i: i.update(entries=[])),
            "missing entry key": broken(lambda i: i["entries"][0].pop("access")),
            "list type": broken(lambda i: i["entries"][0].update(topics="x")),
            "kind": broken(lambda i: i["entries"][0].update(kind="altceva")),
            "repeated slug": broken(lambda i: i["entries"][1].update(slug=i["entries"][0]["slug"])),
            "access item": broken(lambda i: i["entries"][0]["access"][0].pop("automatedAccess")),
            "vocabulary key": broken(lambda i: i["vocabulary"].pop("counties")),
            "vocabulary record": broken(lambda i: i["vocabulary"]["topics"][0].pop("labelRo")),
            "generation": broken(lambda i: i["entries"][0].update(name="Changed")),  # the hash no longer matches
        }
        for name, index in cases.items():
            with self.subTest(name), self.assertRaises(tools.InvalidIndex):
                tools.prepare(index)
        for not_an_index in ([], "text", None):
            with self.assertRaises(tools.InvalidIndex):
                tools.validate_index(not_an_index)

    def test_an_unreadable_or_truncated_file_raises_the_same_exception(self):
        folder = Path(tempfile.mkdtemp(dir=TMP))
        with self.assertRaises(tools.InvalidIndex):
            tools.load_index(folder / "missing.json")
        (folder / "cut.json").write_text(ina_index.serialize(REAL_INDEX)[:500], encoding="utf-8")  # an interrupted write
        with self.assertRaises(tools.InvalidIndex):
            tools.load_index(folder / "cut.json")


class SettingsAndSpecs(unittest.TestCase):
    def test_the_defaults_are_the_frozen_values_of_the_measurement(self):
        """Part D (2026-12-04) kept the start weights of the spec, `prefix5` and the start floors, and switched the evidence rule on (`evidence_min` 2)."""
        s = tools.Settings()
        self.assertEqual(s.weights, {"name": 3, "tagline": 2.5, "topics": 2.5, "questions": 2.5, "providers": 2, "variables": 2, "datasets": 2, "description": 1,
                                     "keywords": 0.5, "facets": 1})
        self.assertEqual((s.k1, s.b), (1.2, 0.75))
        self.assertEqual(s.inflection, "prefix5")
        self.assertEqual(s.phrase_match, "hybrid")
        self.assertEqual((s.bonus_topic, s.bonus_variable, s.bonus_provider, s.bonus_question, s.bonus_place), (2.0, 2.0, 2.0, 4.0, 1.0))
        self.assertEqual((s.floor_abs, s.floor_rel, s.many_matches), (3.0, 0.3, 10))
        self.assertEqual(s.evidence_min, 2)
        self.assertEqual(s.evidence_fields, ("name", "tagline", "topics", "questions", "providers", "variables", "datasets", "facets"))
        self.assertNotIn("description", s.evidence_fields)
        self.assertNotIn("keywords", s.evidence_fields)
        self.assertEqual(set(s.as_dict()), {"inflection", "phrase_match", "weights", "bonus_topic", "bonus_variable", "bonus_provider", "bonus_question", "bonus_place", "floor_abs",
                                            "floor_rel", "k1", "b", "many_matches", "evidence_min", "evidence_fields"})

    def test_with_merges_a_partial_weight_dict_and_validates(self):
        s = tools.Settings().with_(weights={"name": 5}, floor_abs=1)
        self.assertEqual((s.weights["name"], s.weights["description"], s.floor_abs), (5, 1.0, 1))
        self.assertEqual(tools.Settings().with_(evidence_fields=["name", "tagline"]).evidence_fields, ("name", "tagline"))  # a list becomes a tuple
        for bad in ({"inflection": "stem"}, {"phrase_match": "prefix5"}, {"weights": {"nope": 1}}, {"floor_rel": -1}, {"b": 2}, {"many_matches": 0}, {"k1": "x"}, {"evidence_min": -1},
                    {"evidence_min": True}, {"evidence_min": 1.5}, {"evidence_fields": ()}, {"evidence_fields": ("name", "nope")}):
            with self.subTest(bad), self.assertRaises(ValueError):
                tools.Settings().with_(**bad)

    def test_the_four_tool_specs_carry_the_annotations_and_a_schema(self):
        specs = tools.tool_specs()
        self.assertEqual([s["name"] for s in specs], ["find_projects", "get_project", "get_variable", "list_vocabulary"])
        for s in specs:
            self.assertEqual({k: s["annotations"][k] for k in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint")},
                             {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False})
            self.assertEqual(s["inputSchema"]["type"], "object")
            self.assertIs(s["inputSchema"]["additionalProperties"], False)
            self.assertEqual(s["inputSchema"]["properties"]["lang"]["enum"], ["ro", "en"])
            self.assertTrue(s["description"])
        specs[0]["inputSchema"]["properties"].clear()  # a copy: the module stays unchanged
        self.assertTrue(tools.tool_specs()[0]["inputSchema"]["properties"])

    def test_the_specs_name_no_project(self):
        text = json.dumps(tools.tool_specs()) + (SCRIPTS.parent / "ina" / "tools.py").read_text(encoding="utf-8")
        for slug in [e["slug"] for e in REAL_INDEX["entries"]]:
            if len(slug) > 5:  # a short slug is a common word
                self.assertNotIn(f'"{slug}"', text)
                self.assertNotIn(f"'{slug}'", text)


class ToolLayer(unittest.TestCase):
    """The four tools on a small made-up index, with the lexical settings (`LEXICAL`) unless a test names its own."""

    @classmethod
    def setUpClass(cls):
        cls.c = mini(LEXICAL)

    def find(self, **args):
        return self.c.call_tool("find_projects", args)

    # -- find_projects

    def test_a_question_finds_the_entries_that_hold_its_words_with_the_reason(self):
        env = self.find(question="Care este promovabilitatea la examen?")
        assert_envelope(self, env, "find_projects")
        self.assertEqual(env["status"], "ok")
        first = env["data"]["results"][0]
        self.assertEqual(first["slug"], "alpha")
        self.assertEqual(set(first), {"slug", "name", "kind", "tagline", "page", "url", "status", "why", "dataRelation", "providers", "access", "placeDetail"})
        self.assertEqual(first["providers"], ["Institutul X (INX)"])
        self.assertEqual(first["access"], [{"kind": "web", "automatedAccess": "necunoscut"}, {"kind": "fisier", "automatedAccess": "permis"}])
        self.assertTrue(first["placeDetail"])
        self.assertLessEqual(len(first["why"]["words"]), 3)
        self.assertEqual({w["word"] for w in first["why"]["words"]}, {"promovabilitatea", "examen"})
        self.assertTrue(all(w["field"] in tools.FIELDS for w in first["why"]["words"]))

    def test_the_stop_and_question_words_are_not_search_terms(self):
        r = self.c.rank("Care este promovabilitatea la examen? Cum unde what is the")
        self.assertEqual(r.words, ["promovabilitatea", "examen"])

    def test_the_tie_order_is_live_then_score_then_slug(self):
        env = self.find(kind="proiect", limit=20)
        live = sorted((e for e in mini_index()["entries"] if e["kind"] == "proiect" and e["status"] not in tools.NOT_LIVE), key=lambda e: (-e["score"], e["slug"]))
        stale = sorted((e for e in mini_index()["entries"] if e["kind"] == "proiect" and e["status"] in tools.NOT_LIVE), key=lambda e: (-e["score"], e["slug"]))
        self.assertEqual(slugs(env), [e["slug"] for e in live + stale][:20])
        self.assertEqual(env["data"]["total"], len(live + stale))

    def test_a_filter_only_call_lists_all_eligible_entries_with_no_relevance_floor(self):
        env = self.find(topic="subiect:educatie", limit=20)
        self.assertEqual(slugs(env), ["alpha", "beta"])  # alpha is live, beta is archived (and has the higher score)
        self.assertEqual(env["data"]["results"][0]["why"], {"topics": [], "variables": [], "providers": [], "question": None, "words": []})
        self.assertEqual(slugs(self.find(access="fisier")), ["alpha"])
        self.assertEqual(slugs(self.find(variable="judet")), ["alpha"])
        self.assertEqual(slugs(self.find(provider="inx", limit=20)), ["alpha", "zeta"])
        self.assertEqual(slugs(self.find(live_only=True, kind="resursa")), ["theta"])
        self.assertNotIn("beta", slugs(self.find(topic="subiect:educatie", live_only=True)))

    def test_filters_apply_together_before_the_ranking(self):
        env = self.find(question="promovabilitatea", provider="inx", kind="proiect")
        self.assertEqual(slugs(env), ["alpha"])
        self.assertEqual(set(slugs(self.find(question="promovabilitatea", kind="proiect"))), {"alpha", "beta"})
        self.assertEqual(slugs(self.find(question="promovabilitatea", provider="inx", kind="organizatie")), [])
        self.assertEqual(self.find(question="examen", kind="organizatie")["data"]["total"], 1)

    def test_the_total_and_refine_are_computed_before_the_limit(self):
        full = self.find(question="examen", limit=20)
        one = self.find(question="examen", limit=1)
        self.assertEqual(len(one["data"]["results"]), 1)
        self.assertEqual(one["data"]["total"], full["data"]["total"])
        self.assertEqual(one["data"]["refine"], full["data"]["refine"])
        self.assertGreater(full["data"]["total"], 1)
        self.assertEqual(slugs(one), slugs(full)[:1])

    def test_refine_gives_ready_filters_and_leaves_out_a_value_that_every_match_holds(self):
        env = self.find(question="firme")  # zeta and eta
        self.assertEqual(env["data"]["total"], 2)
        refine = env["data"]["refine"]
        self.assertTrue(refine)
        for item in refine:
            self.assertEqual(set(item), {"filter", "id", "label", "count"})
            self.assertLess(item["count"], env["data"]["total"])
        self.assertIn({"filter": "topic", "id": "subiect:economie", "label": "Economie", "count": 1}, refine)
        for item in refine:  # each one is a filter that the tool accepts, and it gives that many entries
            narrowed = self.find(question="firme", **{item["filter"]: item["id"]})
            self.assertEqual(narrowed["data"]["total"], item["count"])
        self.assertNotIn("web", [x["id"] for x in refine])

    def test_lang_changes_the_messages_and_the_labels_only(self):
        ro, en = self.find(question="firme"), self.find(question="firme", lang="en")
        self.assertNotEqual(ro["message"], en["message"])
        self.assertEqual(slugs(ro), slugs(en))
        labels = lambda env: [x["label"] for x in env["data"]["refine"] if x["filter"] == "topic"]  # noqa: E731
        self.assertEqual(labels(en), ["Economy"])
        self.assertEqual(labels(ro), ["Economie"])

    def test_an_archived_or_offline_result_carries_its_status_and_a_warning(self):
        env = self.find(question="examen vechi online", limit=20)
        status = {r["slug"]: r["status"] for r in env["data"]["results"]}
        self.assertEqual((status["beta"], status["delta"]), ("arhivat", "offline"))
        warning = next(w for w in env["warnings"] if w["code"] == "not_live")
        self.assertIn("beta", warning["message"])

    def test_no_match_is_the_status_when_the_best_relevance_is_below_the_floor(self):
        env = self.find(question="sarmale cu smântână")
        assert_envelope(self, env, "find_projects")
        self.assertEqual((env["status"], env["reason"], env["data"]["total"], env["data"]["results"]), ("no_match", "", 0, []))
        self.assertTrue(env["recovery"])
        high = tools.prepare(mini_index(), tools.Settings(floor_abs=1000))
        self.assertEqual(high.call_tool("find_projects", {"question": "examen"})["status"], "no_match")

    def test_a_question_of_stop_words_alone_is_no_match_and_with_a_filter_it_lists_the_filter(self):
        self.assertEqual(self.find(question="care este cum")["status"], "no_match")
        self.assertEqual(slugs(self.find(question="care este cum", provider="inx", limit=20)), ["alpha", "zeta"])

    def test_the_relative_floor_cuts_the_weak_tail(self):
        loose = tools.prepare(mini_index(), tools.Settings(floor_rel=0.0)).call_tool("find_projects", {"question": "examen promovabilitatea", "limit": 20})
        tight = tools.prepare(mini_index(), tools.Settings(floor_rel=0.9)).call_tool("find_projects", {"question": "examen promovabilitatea", "limit": 20})
        self.assertGreater(loose["data"]["total"], tight["data"]["total"])
        self.assertEqual(slugs(tight)[0], slugs(loose)[0])

    # -- inflection, weights and bonuses (settings)

    def test_the_inflection_variants_differ_as_they_should(self):
        # "promovabilitate" (the question) and "promovabilitatea" (alpha's description) share a prefix and a stem, but they are different tokens
        found = {}
        for variant in tools.INFLECTIONS:
            r = tools.prepare(mini_index(), LEXICAL.with_(inflection=variant, floor_abs=0.1)).rank("promovabilitate")
            found[variant] = [h.idx for h in r.hits]
        alpha = next(i for i, e in enumerate(mini_index()["entries"]) if e["slug"] == "alpha")
        self.assertNotIn(alpha, found["exact"])  # alpha has "promovabilitatea"; beta has "promovabilitate"
        self.assertIn(alpha, found["prefix5"])
        self.assertIn(alpha, found["suffix"])
        self.assertEqual(tools.stem_prefix5("promovabilitatea"), "promo")
        self.assertEqual(tools.stem_suffix("judetele"), "judet")
        self.assertEqual(tools.stem_suffix("judetul"), "judet")
        self.assertEqual(tools.stem_suffix("sat"), "sat")  # a short word stays
        self.assertEqual(tools.stem_suffix("ale"), "ale")

    def test_a_field_weight_changes_the_ranking_without_an_edit_of_the_code(self):
        entries = [mini_entry("one", name="Zebra", description="aurora"), mini_entry("two", name="Aurora", description="zebra"),
                   *[mini_entry(f"f{n:02d}", description="lorem ipsum") for n in range(1, 10)]]
        index = mini_index(entries)
        by_name = tools.prepare(index, tools.Settings(weights={"name": 10, "description": 1})).rank("zebra").hits
        by_text = tools.prepare(index, tools.Settings(weights={"name": 1, "description": 10})).rank("zebra").hits
        self.assertEqual([index["entries"][h.idx]["slug"] for h in (by_name[0], by_text[0])], ["one", "two"])

    def test_bonuses_are_additive_and_set_by_the_settings(self):
        base = tools.prepare(mini_index(), tools.Settings(bonus_topic=0, bonus_question=0))
        topped = tools.prepare(mini_index(), tools.Settings(bonus_topic=2, bonus_question=0))
        question = "învățământ"  # an accepted alias of the topic
        a = {h.idx: h.relevance for h in base.rank(question).hits}
        b = {h.idx: h.relevance for h in topped.rank(question).hits}
        self.assertEqual(set(a), set(b))  # the alias is also a word of the topic field: both entries match with and without the bonus
        self.assertEqual({round(b[i] - a[i], 6) for i in a}, {2.0})  # alpha and beta carry the topic
        why = topped.rank(question).hits[0].why
        self.assertEqual(why["topics"], ["subiect:educatie"])
        asked = tools.prepare(mini_index(), tools.Settings(bonus_question=7)).rank("Cum aflu notele elevilor la examen?")
        plain = tools.prepare(mini_index(), tools.Settings(bonus_question=0)).rank("Cum aflu notele elevilor la examen?")
        epsilon = next(i for i, e in enumerate(mini_index()["entries"]) if e["slug"] == "epsilon")
        self.assertAlmostEqual({h.idx: h.relevance for h in asked.hits}[epsilon] - {h.idx: h.relevance for h in plain.hits}[epsilon], 7, places=5)
        self.assertEqual(asked.hits[0].why["question"], "Cum aflu notele elevilor la examen?")

    def test_a_longer_reviewed_phrase_wins_over_a_shorter_phrase_inside_it(self):
        r = self.c.rank("carnaval costume")
        self.assertEqual([(p["type"], p["id"]) for p in r.phrases], [("topic", "subiect:festival")])  # the topic "Costume" is inside "Carnaval costume"
        self.assertEqual([(p["id"]) for p in self.c.rank("costume").phrases], ["subiect:costum"])

    def phrase_ids(self, mode, question):
        index = mini_index()
        economy = next(t for t in index["vocabulary"]["topics"] if t["id"] == "subiect:economie")
        economy["aliases"] = [{"text": "registrul firmelor", "lang": "ro"}]
        index["generation"] = tools.generation_of(index)
        return [p["id"] for p in tools.prepare(index, LEXICAL.with_(phrase_match=mode)).rank(question).phrases]

    def test_hybrid_matches_a_one_word_phrase_only_on_the_exact_word(self):
        self.assertEqual(self.phrase_ids("hybrid", "învățământ"), ["subiect:educatie"])  # the alias, exact
        self.assertEqual(self.phrase_ids("hybrid", "învățământul"), [])  # same 5-letter stem, another word

    def test_hybrid_matches_a_phrase_of_two_words_on_stems(self):
        self.assertEqual(self.phrase_ids("hybrid", "registrele firmei"), ["subiect:economie"])

    def test_the_stem_value_keeps_the_old_capture_of_a_one_word_phrase(self):
        self.assertEqual(self.phrase_ids("stem", "învățământul"), ["subiect:educatie"])
        self.assertEqual(self.phrase_ids("stem", "registrele firmei"), ["subiect:economie"])

    def test_the_exact_value_needs_the_exact_words_in_every_phrase(self):
        self.assertEqual(self.phrase_ids("exact", "învățământ"), ["subiect:educatie"])
        self.assertEqual(self.phrase_ids("exact", "registrul firmelor"), ["subiect:economie"])
        self.assertEqual(self.phrase_ids("exact", "registrele firmei"), [])

    def test_a_provider_alias_and_a_parenthesis_short_name_match(self):
        self.assertEqual([p["id"] for p in self.c.rank("institutul de examene").phrases], ["inx"])
        self.assertEqual([p["id"] for p in self.c.rank("date de la INX").phrases], ["inx"])
        self.assertEqual(slugs(self.find(question="datele INX", limit=20))[:2], ["alpha", "zeta"])

    def test_many_matches_and_the_broad_question(self):
        c = tools.prepare(mini_index(), tools.Settings(many_matches=3))
        env = c.call_tool("find_projects", {"question": "examen"})
        assert_envelope(self, env, "find_projects")
        self.assertEqual((env["status"], env["reason"]), ("ok", "broad_question"))
        self.assertIn("broad_question", [w["code"] for w in env["warnings"]])
        self.assertTrue(env["data"]["refine"])
        topics = [x for x in env["data"]["refine"] if x["filter"] == "topic"]
        tool_calls = [r for r in env["recovery"] if r["kind"] == "tool_call"]
        self.assertEqual([r["arguments"]["topic"] for r in tool_calls], [x["id"] for x in topics][:3])
        for item in tool_calls:  # each recovery call runs and narrows the result
            self.assertEqual(item["tool"], "find_projects")
            narrowed = c.call_tool(item["tool"], item["arguments"])
            assert_envelope(self, narrowed, "find_projects")
            self.assertLess(narrowed["data"]["total"], env["data"]["total"])
        self.assertEqual(env["status"], "ok")

    def test_the_broad_question_recovery_keeps_the_filters_and_the_announced_count_holds(self):
        entries = [mini_entry(f"p{n:02d}", description="buget", topics=[f"subiect:t{n % 3}"], kind="proiect" if n % 4 else "resursa",
                              status="activ" if n % 5 else "offline") for n in range(40)]
        entries += [mini_entry(f"f{n:03d}", description="altceva") for n in range(150)]
        topics = [{"id": f"subiect:t{n}", "scheme": "subiect", "labelRo": f"Tema {n}", "labelEn": f"Theme {n}", "aliases": [], "broader": [], "entries": 4} for n in range(3)]
        c = tools.prepare(mini_index(entries, topics=topics), LEXICAL.with_(floor_abs=0.5, many_matches=3))
        env = c.call_tool("find_projects", {"question": "buget", "kind": "proiect", "live_only": True, "limit": 20})
        self.assertEqual(env["reason"], "broad_question")
        calls = [r for r in env["recovery"] if r["kind"] == "tool_call"]
        self.assertTrue(calls)
        for item in calls:
            self.assertEqual((item["arguments"]["kind"], item["arguments"]["live_only"]), ("proiect", True))
            narrowed = c.call_tool(item["tool"], item["arguments"])
            self.assertTrue(all(r["kind"] == "proiect" and r["status"] not in tools.NOT_LIVE for r in narrowed["data"]["results"]))
            announced = next(x["count"] for x in env["data"]["refine"] if x["filter"] == "topic" and x["id"] == item["arguments"]["topic"])
            self.assertEqual(narrowed["data"]["total"], announced)
            self.assertIn(str(announced), item["message"])

    def test_the_broad_question_has_up_to_three_recovery_items_and_a_longer_question_has_none(self):
        entries = [mini_entry(f"p{n:02d}", description="buget", topics=[f"subiect:t{n % 5}"]) for n in range(20)] + [mini_entry(f"f{n:03d}", description="altceva") for n in range(150)]
        topics = [{"id": f"subiect:t{n}", "scheme": "subiect", "labelRo": f"Tema {n}", "labelEn": f"Theme {n}", "aliases": [], "broader": [], "entries": 4} for n in range(5)]
        c = tools.prepare(mini_index(entries, topics=topics), LEXICAL.with_(floor_abs=0.5))  # a low floor: the made-up index is small
        env = c.call_tool("find_projects", {"question": "buget"})
        self.assertEqual(env["data"]["total"], 20)
        self.assertEqual(len([r for r in env["recovery"] if r["kind"] == "tool_call"]), 3)
        self.assertEqual(len(env["recovery"]), 3)
        longer = c.call_tool("find_projects", {"question": "buget pentru drumuri locale"})
        self.assertNotIn("broad_question", [w["code"] for w in longer["warnings"]])
        self.assertEqual(longer["reason"], "")
        filter_only = c.call_tool("find_projects", {"kind": "proiect"})
        self.assertEqual(filter_only["reason"], "")

    # -- places (spec 5.5)

    def test_a_county_is_reported_unverified_and_removed_from_the_text_search(self):
        env = self.find(question="Care este promovabilitatea la examen în județul Vaslui?")
        assert_envelope(self, env, "find_projects")
        self.assertEqual(env["data"]["constraints"], [{"kind": "judet", "value": "Vaslui", "code": "VS", "verified": False}])
        self.assertIn(messages.t("ro", "find.place_note"), env["message"])
        r = self.c.rank("Care este promovabilitatea la examen în județul Vaslui?")
        self.assertEqual(r.words, ["promovabilitatea", "examen"])  # neither the county nor the word before it
        self.assertEqual(slugs(env)[0], "alpha")
        self.assertIn(messages.t("en", "find.place_note"), self.find(question="examen Iași", lang="en")["message"])
        self.assertEqual([c["value"] for c in self.find(question="examen din Satu Mare și Iași")["data"]["constraints"]], ["Satu Mare", "Iași"])

    def test_the_place_bonus_goes_to_place_detail_entries_that_already_have_topical_evidence(self):
        s = tools.Settings()
        plain = {h.idx: h.relevance for h in self.c.rank("examen").hits}
        placed = {h.idx: h.relevance for h in self.c.rank("examen Vaslui").hits}
        alpha = next(i for i, e in enumerate(mini_index()["entries"]) if e["slug"] == "alpha")
        self.assertAlmostEqual(placed[alpha] - plain[alpha], s.bonus_place, places=6)
        self.assertEqual({i: v for i, v in placed.items() if i != alpha}, {i: v for i, v in plain.items() if i != alpha})

    def test_a_place_constraint_alone_gives_no_topical_evidence(self):
        env = self.find(question="Vaslui")
        assert_envelope(self, env, "find_projects")
        self.assertEqual((env["status"], env["data"]["total"]), ("no_match", 0))
        self.assertEqual(env["data"]["constraints"][0]["value"], "Vaslui")
        self.assertIn(messages.t("ro", "find.place_note"), env["message"])
        filtered = self.find(question="județul Vaslui", kind="resursa")  # a filter: the list of the filter, in the tie order, with no relevance floor
        self.assertEqual(slugs(filtered), ["theta"])
        self.assertEqual(filtered["data"]["results"][0]["why"]["words"], [])
        both = self.find(question="Vaslui", kind="proiect", limit=20)
        self.assertEqual(slugs(both), slugs(self.find(kind="proiect", limit=20)))

    # -- get_project, get_variable, list_vocabulary

    def test_get_project_gives_every_field_with_labels_and_the_access_recipe(self):
        env = self.c.call_tool("get_project", {"slug": "alpha"})
        assert_envelope(self, env, "get_project")
        d = env["data"]
        self.assertTrue(set(tools.ENTRY_KEYS) <= set(d))
        self.assertEqual(d["labels"]["concepts"]["subiect:educatie"], "Educație")
        self.assertEqual(d["variables"], [{"id": "judet", "label": "Județ", "fields": ["Județ"]}])
        self.assertEqual([a["kind"] for a in d["access"]], ["web", "fisier"])
        self.assertEqual(self.c.call_tool("get_project", {"slug": "alpha", "lang": "en"})["data"]["labels"]["concepts"]["subiect:educatie"], "Education")

    def test_get_project_warns_about_a_forbidden_host_a_key_and_a_status(self):
        eta = self.c.call_tool("get_project", {"slug": "eta"})
        warning = next(w for w in eta["warnings"] if w["code"] == "automated_access_forbidden")
        self.assertIn("eta.example", warning["message"])
        self.assertIn("https://civtech.gov2.ro/proiect/eta/", warning["message"])
        self.assertEqual(eta["data"]["access"][0]["restriction"], {"host": "eta.example", "date": "2026-10-27"})
        self.assertIn("key_required", [w["code"] for w in self.c.call_tool("get_project", {"slug": "zeta"})["warnings"]])
        self.assertIn("not_live", [w["code"] for w in self.c.call_tool("get_project", {"slug": "beta"})["warnings"]])

    def test_an_unknown_slug_is_a_refusal_with_a_recovery_call(self):
        env = self.c.call_tool("get_project", {"slug": "nu-exista"})
        assert_envelope(self, env, "get_project")
        self.assertEqual((env["status"], env["reason"]), ("error", "unknown_slug"))
        item = env["recovery"][0]
        self.assertEqual((item["kind"], item["tool"], item["arguments"]["question"]), ("tool_call", "find_projects", "nu exista"))
        self.assertEqual(self.c.call_tool("find_projects", item["arguments"])["status"], "no_match")

    def test_get_variable_lists_the_entries_with_the_real_field_names(self):
        env = self.c.call_tool("get_variable", {"id": "judet"})
        assert_envelope(self, env, "get_variable")
        d = env["data"]
        self.assertEqual((d["label"], d["category"], d["family"], d["ambiguities"]), ("Județ", "dimensiune", "geografie", ["Nu este cod."]))
        self.assertEqual(d["entries"], [{"slug": "alpha", "name": "Alpha", "fields": ["Județ"], "page": "https://civtech.gov2.ro/proiect/alpha/"}])
        for key in ("definition",):
            self.assertIn(key, d)
        bad = self.c.call_tool("get_variable", {"id": "nu-exista"})
        assert_envelope(self, bad, "get_variable")
        self.assertEqual((bad["status"], bad["reason"]), ("error", "unknown_variable"))
        self.assertEqual(self.find(variable="nu-exista")["reason"], "unknown_variable")

    def test_list_vocabulary_sorts_by_count_then_id_and_counties_by_code(self):
        topics = self.c.call_tool("list_vocabulary", {"kind": "topics"})
        assert_envelope(self, topics, "list_vocabulary")
        items = topics["data"]["items"]
        self.assertEqual([(i["id"], i["entries"]) for i in items], sorted([(i["id"], i["entries"]) for i in items], key=lambda x: (-x[1], x[0])))
        self.assertEqual(set(items[0]), {"id", "label", "entries"})
        counties = self.c.call_tool("list_vocabulary", {"kind": "counties"})
        self.assertEqual([i["id"] for i in counties["data"]["items"]], ["IS", "SM", "VS"])
        self.assertTrue(all(set(i) == {"id", "label"} for i in counties["data"]["items"]))
        for kind in tools.VOCABULARY_KINDS:
            env = self.c.call_tool("list_vocabulary", {"kind": kind, "lang": "en"})
            assert_envelope(self, env, "list_vocabulary")
            self.assertTrue(env["data"]["items"], kind)
        access = {i["id"]: i for i in self.c.call_tool("list_vocabulary", {"kind": "access", "lang": "en"})["data"]["items"]}
        self.assertEqual(access["fisier"]["label"], "FISIER")

    def test_every_vocabulary_value_is_a_filter_that_find_projects_accepts(self):
        for kind, argument in (("topics", "topic"), ("variables", "variable"), ("providers", "provider"), ("access", "access")):
            for item in self.c.call_tool("list_vocabulary", {"kind": kind})["data"]["items"]:
                env = self.find(**{argument: item["id"]}, limit=20)
                self.assertIn(env["status"], ("ok", "no_match"), (kind, item))
                self.assertEqual(env["data"]["total"], item["entries"] if item["entries"] else 0, (kind, item))

    # -- errors and limits (spec 6.1)

    def test_every_invalid_input_is_an_error_with_the_reason_and_a_message(self):
        cases = [
            ("find_projects", {}), ("find_projects", {"question": "  "}), ("find_projects", {"limit": 0}), ("find_projects", {"limit": 21}),
            ("find_projects", {"limit": True}), ("find_projects", {"limit": "5"}), ("find_projects", {"live_only": "yes"}), ("find_projects", {"kind": "altceva"}),
            ("find_projects", {"access": "ftp"}), ("find_projects", {"lang": "fr", "question": "x"}), ("find_projects", {"question": 5}),
            ("find_projects", {"question": "x", "extra": 1}), ("find_projects", {"topic": "nu-exista"}), ("find_projects", {"provider": "nu-exista"}),
            ("find_projects", {"question": "x" * 501}), ("get_project", {}), ("get_project", {"slug": 1}), ("get_project", {"slug": "x" * 201}),
            ("get_variable", {}), ("list_vocabulary", {}), ("list_vocabulary", {"kind": "slugs"}), ("no_such_tool", {}), ("find_projects", [1]), ("find_projects", None),
            ("find_projects", {"question": "x" * 5000}), (None, {}), (["find_projects"], {}), ("find_projects", {"question": "x", "limit": 2.5}),
        ]
        for name, arguments in cases:
            with self.subTest(name=name, arguments=str(arguments)[:40]):
                env = self.c.call_tool(name, arguments)
                assert_envelope(self, env)
                self.assertEqual((env["status"], env["reason"]), ("error", "invalid_input"))

    def test_arguments_over_4_kib_and_a_question_over_500_characters_are_refused(self):
        self.assertEqual(self.find(question="é" * 500)["status"], "no_match")  # 500 characters of 2 bytes: within both limits
        big = self.c.call_tool("find_projects", {"question": "x", "topic": "é" * 100, "provider": "é" * 100, "variable": "é" * 100, "extra": "é" * 3000})
        self.assertEqual((big["status"], big["reason"]), ("error", "invalid_input"))
        self.assertIn("4096", big["message"])
        self.assertEqual(big["recovery"][0]["kind"], "narrow")
        long = self.find(question="x" * 501)
        self.assertEqual(long["reason"], "invalid_input")
        self.assertIn("question", long["message"])
        self.assertEqual(self.find(question="x" * 500)["reason"], "")

    def test_arguments_that_are_not_json_are_refused(self):
        env = self.c.call_tool("find_projects", {"question": object()})
        self.assertEqual((env["status"], env["reason"]), ("error", "invalid_input"))
        env = self.c.call_tool("find_projects", {"question": "x", "limit": float("nan")})
        self.assertEqual(env["reason"], "invalid_input")

    def test_a_refusal_in_english_has_an_english_message(self):
        env = self.c.call_tool("get_project", {"slug": "nu-exista", "lang": "en"})
        self.assertEqual(env["message"], messages.t("en", "error.unknown_slug"))
        self.assertEqual(self.c.call_tool("find_projects", {"lang": "fr"})["message"], messages.t("ro", "invalid.enum", name="lang", values="ro, en"))

    def test_an_oversize_result_loses_descriptions_first_and_then_is_refused(self):
        entries = [mini_entry("long", description="cuvânt " * 6000, keywords="aaa " * 500, tagline="t" * 400), mini_entry("other", description="altceva")]
        c = tools.prepare(mini_index(entries))
        env = c.call_tool("get_project", {"slug": "long"})
        assert_envelope(self, env, "get_project")
        self.assertEqual(env["status"], "ok")
        self.assertIn("shortened", [w["code"] for w in env["warnings"]])
        self.assertLess(len(env["data"]["description"]), 300)
        self.assertEqual(env["data"]["name"], "Long")  # what is not a description stays
        with mock.patch.object(tools, "MAX_RESULT_BYTES", 300):
            refused = c.call_tool("get_project", {"slug": "long"})
        self.assertEqual((refused["status"], refused["reason"], refused["data"]), ("error", "response_budget", {}))
        self.assertEqual(refused["recovery"][0]["kind"], "narrow")
        self.assertEqual(set(refused), ENVELOPE_KEYS)
        self.assertLessEqual(tools.compact_size(refused), 1500)

    def test_the_result_limit_counts_bytes_not_characters(self):
        entries = [mini_entry("long", description="ă" * 20000, tagline="ă" * 8000, keywords="ă" * 8000)]  # 36000 characters, 72000 bytes
        env = tools.prepare(mini_index(entries)).call_tool("get_project", {"slug": "long"})
        self.assertLessEqual(tools.compact_size(env), LIMIT)
        self.assertIn("shortened", [w["code"] for w in env["warnings"]])
        self.assertEqual(env["status"], "ok")

    def test_a_find_result_of_20_entries_stays_within_the_limit(self):
        env = self.find(kind="proiect", limit=20)
        self.assertLessEqual(tools.compact_size(env), LIMIT)
        real = tools.prepare(REAL_INDEX)
        for question in ("date", "proiecte", "buget", "județ"):
            self.assertLessEqual(tools.compact_size(real.call_tool("find_projects", {"question": question, "limit": 20})), LIMIT)

    # -- recovery rules

    def test_check_recovery_drops_an_invalid_tool_call_keeps_three_and_strips_the_tool_of_other_kinds(self):
        good = {"kind": "tool_call", "message": "m", "tool": "get_project", "arguments": {"slug": "alpha"}}
        items = [{"kind": "tool_call", "message": "m", "tool": "get_project", "arguments": {}},  # a required argument is missing
                 {"kind": "tool_call", "message": "m", "tool": "get_project", "arguments": {"slug": "a", "x": 1}},  # an unknown argument
                 {"kind": "tool_call", "message": "m", "tool": "find_projects", "arguments": {"limit": 99}},  # out of range
                 {"kind": "tool_call", "message": "m", "tool": "no_tool", "arguments": {}},
                 {"kind": "tool_call", "message": "m", "tool": "find_projects", "arguments": None},
                 {"kind": "narrow", "message": "n", "tool": "get_project", "arguments": {"slug": "a"}}, good, good, good, good]
        kept = tools.check_recovery(items)
        self.assertEqual(len(kept), 3)
        self.assertEqual(kept[0], {"kind": "narrow", "message": "n", "tool": None, "arguments": None})
        self.assertEqual(kept[1:], [good, good])
        self.assertEqual(tools.check_recovery([{"kind": "retry", "message": "r"}]), [{"kind": "retry", "message": "r", "tool": None, "arguments": None}])
        self.assertEqual(tools.check_recovery([{"kind": "other", "message": "x"}]), [])

    def test_a_suggested_call_with_an_argument_that_breaks_the_schema_is_dropped_from_the_envelope(self):
        c = self.c
        # the slug is 300 characters: the recovery call `find_projects(question=<slug>)` is valid (question up to 500), a slug of 600 would not be, but the slug argument is capped at 200
        env = c.call_tool("get_project", {"slug": "a-" * 100})
        self.assertEqual(env["reason"], "unknown_slug")
        self.assertEqual([r["tool"] for r in env["recovery"]], ["find_projects"])
        env = c.call_tool("get_project", {"slug": "é" * 200})
        assert_envelope(self, env, "get_project")

    def test_INA05_a_slug_that_folds_to_nothing_suggests_no_empty_search(self):
        for slug in ("", "-", "--- ", "!!"):
            with self.subTest(slug=slug):
                env = self.c.call_tool("get_project", {"slug": slug})
                self.assertIn(env["reason"], ("unknown_slug", "invalid_input"))
                for item in env["recovery"]:
                    if item["kind"] == "tool_call":
                        self.assertNotEqual(self.c.call_tool(item["tool"], item["arguments"])["reason"], "invalid_input", item)
                        self.assertFalse(item["tool"] == "find_projects" and not tools.fold(item["arguments"].get("question")))
        self.assertEqual(tools.check_recovery([{"kind": "tool_call", "message": "m", "tool": "find_projects", "arguments": {"question": "", "lang": "ro"}}]), [])
        self.assertEqual(len(tools.check_recovery([{"kind": "tool_call", "message": "m", "tool": "find_projects", "arguments": {"question": "", "kind": "proiect"}}])), 1)

    def test_INA05_envelope(self):
        calls = [("find_projects", {"question": "examen"}), ("find_projects", {"question": "sarmale"}), ("find_projects", {"kind": "resursa", "lang": "en"}),
                 ("find_projects", {"question": "examen Vaslui"}), ("find_projects", {"topic": "nu"}), ("find_projects", {"variable": "nu"}), ("find_projects", {}),
                 ("get_project", {"slug": "alpha"}), ("get_project", {"slug": "zeta", "lang": "en"}), ("get_project", {"slug": "nu"}),
                 ("get_variable", {"id": "judet"}), ("get_variable", {"id": "nu"}), ("list_vocabulary", {"kind": "providers"}), ("list_vocabulary", {"kind": "x"}),
                 ("unknown", {})]
        broad = tools.prepare(mini_index(), tools.Settings(many_matches=2))
        for catalogue in (self.c, broad):
            for name, arguments in calls:
                with self.subTest(name=name, arguments=str(arguments)):
                    env = catalogue.call_tool(name, arguments)
                    assert_envelope(self, env)
                    self.assertEqual(env["provenance"]["generation"], catalogue.generation)
                    for item in env["recovery"]:
                        if item["kind"] == "tool_call":  # a recovery call is a call that the layer accepts
                            self.assertNotEqual(catalogue.call_tool(item["tool"], item["arguments"])["reason"], "invalid_input")
        self.assertEqual(self.c.call_tool("find_projects", {"question": "examen"})["provenance"],
                         {"generation": self.c.generation, "checked": "2026-11-01", "catalogue": "https://civtech.gov2.ro/",
                          "licence": {"id": "EUPL-1.2", "text": "Source", "url": "https://example.org/"}})

    def test_the_reasons_that_the_tool_layer_can_produce_are_all_reachable_and_busy_is_the_adapters(self):
        seen = set()
        small = tools.prepare(mini_index(), tools.Settings(many_matches=2))
        with mock.patch.object(tools, "MAX_RESULT_BYTES", 250):
            seen.add(self.c.call_tool("get_project", {"slug": "alpha"})["reason"])
        for catalogue, name, arguments in ((self.c, "find_projects", {}), (self.c, "get_project", {"slug": "x"}), (self.c, "get_variable", {"id": "x"}),
                                           (small, "find_projects", {"question": "examen"})):
            seen.add(catalogue.call_tool(name, arguments)["reason"])
        self.assertEqual(seen - {""}, REASONS - {"", "busy"})

    def test_determinism_the_same_call_gives_the_same_envelope_and_a_new_catalogue_agrees(self):
        calls = [("find_projects", {"question": "examen promovabilitatea Vaslui", "limit": 20}), ("find_projects", {"kind": "proiect", "limit": 20}),
                 ("get_project", {"slug": "alpha"}), ("get_variable", {"id": "judet"}), ("list_vocabulary", {"kind": "topics"})]
        again = mini(LEXICAL)
        for name, arguments in calls:
            first = self.c.call_tool(name, arguments)
            self.assertEqual(first, self.c.call_tool(name, arguments))
            self.assertEqual(json.dumps(first), json.dumps(again.call_tool(name, arguments)))
        a = tools.prepare(REAL_INDEX)
        b = tools.prepare(json.loads(json.dumps(REAL_INDEX)))
        for question in ("Care este cursul BNR de azi?", "Who won public procurement contracts in Romania?", "buget"):
            self.assertEqual(a.call_tool("find_projects", {"question": question}), b.call_tool("find_projects", {"question": question}))

    def test_a_call_does_not_change_the_catalogue_and_one_call_uses_one_generation(self):
        before = json.dumps(self.c.index, sort_keys=True)
        for name, arguments in (("find_projects", {"question": "examen", "limit": 20}), ("get_project", {"slug": "alpha"}), ("list_vocabulary", {"kind": "topics"})):
            env = self.c.call_tool(name, arguments)
            env["data"].clear()  # a caller that edits a result does not edit the catalogue
            if name == "get_project":
                self.assertEqual(self.c.call_tool(name, arguments)["data"]["slug"], "alpha")
        self.assertEqual(json.dumps(self.c.index, sort_keys=True), before)
        other = tools.prepare(mini_index([mini_entry("only", description="examen")]))
        self.assertNotEqual(other.generation, self.c.generation)
        self.assertEqual(self.c.call_tool("find_projects", {"question": "examen"})["provenance"]["generation"], self.c.generation)
        self.assertEqual(other.call_tool("find_projects", {"question": "examen"})["provenance"]["generation"], other.generation)

    def test_INA06_no_upstream_the_tool_layer_opens_no_socket(self):
        path = Path(tempfile.mkdtemp(dir=TMP)) / "index.json"
        path.write_text(ina_index.serialize(REAL_INDEX), encoding="utf-8")
        def fail(*args, **kwargs):
            raise AssertionError("the tool layer opened a socket")
        with mock.patch.object(socket, "socket", side_effect=fail), mock.patch.object(socket, "create_connection", side_effect=fail), \
                mock.patch.object(socket, "getaddrinfo", side_effect=fail):
            catalogue = tools.open_catalogue(path)
            slug = REAL_INDEX["entries"][0]["slug"]
            variable = REAL_INDEX["vocabulary"]["variables"][0]["id"]
            for name, arguments in (("find_projects", {"question": "calitatea aerului în București"}), ("find_projects", {"kind": "resursa"}), ("get_project", {"slug": slug}),
                                    ("get_project", {"slug": "nu-exista"}), ("get_variable", {"id": variable}), ("list_vocabulary", {"kind": "topics"}),
                                    ("list_vocabulary", {"kind": "counties"}), ("nu-exista", {})):
                assert_envelope(self, catalogue.call_tool(name, arguments))
        source = (SCRIPTS.parent / "ina" / "tools.py").read_text(encoding="utf-8")
        self.assertNotRegex(source, r"import (socket|urllib|http|requests|httpx|ssl)|from (socket|urllib|http) ")


class Evidence(unittest.TestCase):
    """The evidence rule (`Settings.evidence_min`, part D of the brief): a text search finds a route only when one kept entry carries a matched reviewed phrase,
    or holds in its curated fields at least two distinct content words of the question (half of them for a question of one or two content words).
    A word that only the description or the inventory keywords hold is a mention. The rule decides the status; it does not change the order."""

    @classmethod
    def setUpClass(cls):
        cls.entries = [
            mini_entry("spitale", name="Spitale aproape", tagline="Distanța de la fiecare sat la cel mai apropiat spital",
                       description="Harta arată distanța pe drum. Nu arată timpul de așteptare."),
            mini_entry("pomeni", name="Text vechi", description="Un text care pomenește un carnaval, o singură dată."),
            mini_entry("fluvii", tagline="Nivelul fluviilor, zilnic", description="Nivel, nivel, nivel: cotele apelor, citite la stații de pe fluvii."),
            mini_entry("scoli", tagline="Rezultate la examen", description="Promovabilitatea pe școli.", topics=["subiect:educatie"]),
            mini_entry("ziare", description="Ziare locale despre examen, școli și cotele apelor; distanța până la redacție."),
            *[mini_entry(f"f{n:03d}", description="lorem ipsum dolor sit amet") for n in range(1, 60)]]
        cls.index = mini_index(cls.entries)
        cls.on = tools.prepare(cls.index)                 # the defaults: the rule is on
        cls.off = tools.prepare(cls.index, LEXICAL)       # pure lexical matching

    def find(self, c, question):
        return c.call_tool("find_projects", {"question": question, "limit": 20})

    def test_a_supported_and_an_unsupported_task_on_the_same_subject(self):
        supported = "Care este distanța de la satul meu la cel mai apropiat spital?"
        unsupported = "Cât este timpul de așteptare la spital?"  # the entry names the subject in its tagline; the waiting time only in its description
        self.assertEqual(slugs(self.find(self.on, supported))[0], "spitale")
        env = self.find(self.on, unsupported)
        assert_envelope(self, env, "find_projects")
        self.assertEqual((env["status"], env["data"]["total"]), ("no_match", 0))
        self.assertEqual(self.on.rank(unsupported).abstain, "evidence")
        self.assertEqual(slugs(self.find(self.off, unsupported))[0], "spitale")  # lexical matching alone gives the false route

    def test_one_word_of_a_description_is_a_mention_and_not_a_route(self):
        question = "Unde găsesc programul de carnaval mascat?"
        self.assertEqual(self.find(self.off, question)["status"], "ok")
        self.assertEqual(self.find(self.on, question)["status"], "no_match")

    def test_one_frequent_word_that_matches_many_times_is_one_word(self):
        question = "Care este nivelul de poluare al apei?"  # "nivel" three times in a description and once in a tagline; "poluare" and "apei" are not curated
        r = self.on.rank(question)
        hit = next(h for h in tools.prepare(self.index, LEXICAL).rank(question).hits if self.entries[h.idx]["slug"] == "fluvii")
        self.assertEqual(hit.evidence, 1)
        self.assertEqual((r.hits, r.abstain), ([], "evidence"))

    def test_a_short_question_needs_half_of_its_content_words(self):
        self.assertEqual(self.on.rank("nivelul fluviilor").terms, ["nivel", "fluvi"])
        self.assertEqual(slugs(self.find(self.on, "nivelul fluviilor"))[0], "fluvii")  # two words, both curated
        self.assertEqual(slugs(self.find(self.on, "nivelul mării"))[:1], ["fluvii"])  # two words, one curated: half is enough
        self.assertEqual(self.find(self.on, "carnaval")["status"], "no_match")  # one word, only in a description
        self.assertEqual(slugs(self.find(self.on, "spital"))[:1], ["spitale"])  # one word, curated

    def test_a_reviewed_phrase_is_evidence_on_its_own(self):
        question = "Educație pentru adulți la distanță"  # the topic label "Educație" matches; no other word is curated in the entry that carries it
        r = self.on.rank(question)
        self.assertIn(("topic", "subiect:educatie"), [(p["type"], p["id"]) for p in r.phrases])
        self.assertEqual(r.abstain, "")
        found = self.find(self.on, question)
        self.assertEqual(found["status"], "ok")
        self.assertIn("scoli", slugs(found))

    def test_the_rule_decides_the_status_and_keeps_the_lexical_order(self):
        question = "examen la școli și distanța până la spital"
        self.assertEqual(self.find(self.on, question)["status"], "ok")
        self.assertEqual(slugs(self.find(self.on, question)), slugs(self.find(self.off, question)))
        self.assertIn("ziare", slugs(self.find(self.on, question)))  # an entry with mentions only stays in the list when another entry is a route

    def test_evidence_counts_a_curated_field_of_weight_zero(self):
        c = tools.prepare(self.index, tools.Settings(weights={"tagline": 0.0}))
        r = c.rank("Care este distanța de la satul meu la cel mai apropiat spital?")
        self.assertEqual(r.abstain, "")
        self.assertEqual(self.entries[r.hits[0].idx]["slug"], "spitale")  # the name and the description still score it; the tagline is still evidence

    def test_why_names_the_curated_field_of_a_word_that_a_description_also_holds(self):
        result = self.find(self.on, "nivelul fluviilor")["data"]["results"][0]
        self.assertEqual({w["word"]: w["field"] for w in result["why"]["words"]}, {"nivelul": "tagline", "fluviilor": "tagline"})
        mention = next(x for x in self.find(self.off, "cotele stațiilor")["data"]["results"] if x["slug"] == "fluvii")
        self.assertEqual({w["word"]: w["field"] for w in mention["why"]["words"]}, {"cotele": "description", "statiilor": "description"})  # a mention keeps its field

    def test_zero_switches_the_rule_off_and_the_setting_reaches_run_py(self):
        self.assertEqual(LEXICAL.evidence_min, 0)
        import importlib.util
        spec = importlib.util.spec_from_file_location("ina_eval_run", SCRIPTS.parent / "ina" / "eval" / "run.py")
        evalrun = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(evalrun)
        self.assertEqual(evalrun.settings_from(["evidence_min=0", "evidence_fields=name,tagline", "weights.name=4", "inflection=suffix"]).as_dict(),
                         tools.Settings(evidence_min=0, evidence_fields=("name", "tagline"), weights={"name": 4.0}, inflection="suffix").as_dict())
        for bad in (["nope=1"], ["weights.nope=1"], ["evidence_min"], ["evidence_min=x"]):
            with self.assertRaises(ValueError):
                evalrun.settings_from(bad)


class EvalRun(unittest.TestCase):
    """`ina/eval/run.py` on a made-up index and a made-up set: the exit code of spec 9.2 and byte-stable output (INA09)."""

    def write(self, index, questions) -> tuple[Path, Path]:
        folder = Path(tempfile.mkdtemp(dir=TMP))
        (folder / "index.json").write_text(ina_index.serialize(index), encoding="utf-8")
        (folder / "q.json").write_text(json.dumps(questions, ensure_ascii=False), encoding="utf-8")
        return folder / "index.json", folder / "q.json"

    def test_a_clean_run_exits_0_is_repeatable_and_a_permis_url_on_a_listed_host_exits_1(self):
        questions = {"contract": "baby-ina-eval/1", "k": 5, "questions": [
            {"id": "A1", "kind": "answer", "lang": "ro", "question": "Rezultate la examen", "any_of": ["alpha"]},
            {"id": "N1", "kind": "none", "lang": "ro", "question": "rețeta de sarmale"},
            {"id": "H1", "kind": "hidden", "lang": "ro", "question": "examen", "must_not": ["ascunsa"]}],
            "recipe_checks": [{"slug": "eta", "automatedAccess": "interzis"}]}
        index_path, q_path = self.write(mini_index(), questions)
        args = ("ina/eval/run.py", "--index", index_path, "--questions", q_path, "--hosts", index_path.parent / "no-list.csv")
        code, first = run(*args)
        self.assertEqual(code, 0, first)
        self.assertIn("total answer 1/1", first)
        self.assertIn("zero-tolerance: PASS", first)
        self.assertEqual(run(*args), (0, first))  # INA09 on the made-up index
        broken = mini_index()
        zeta = next(e for e in broken["entries"] if e["slug"] == "zeta")
        zeta["access"].append({**web_item("https://data.eta.example/x.csv"), "kind": "fisier", "automatedAccess": "permis"})  # a subdomain of a listed host
        broken["generation"] = tools.generation_of(broken)
        index_path, q_path = self.write(broken, questions)
        code, out = run("ina/eval/run.py", "--index", index_path, "--questions", q_path, "--hosts", index_path.parent / "no-list.csv")
        self.assertEqual(code, 1, out)
        self.assertIn("zero-tolerance FAIL: zeta: the URL https://data.eta.example/x.csv is on a listed host and is permis", out)


class ToolAdmission(unittest.TestCase):
    """INA01 at the tool level: a hidden entry, and a proposed card, alias, question, provider and variable group, never reach a tool result.
    The fixture is the one of `Admission` (a temporary root built once)."""

    @classmethod
    def setUpClass(cls):
        Admission.setUpClass.__func__(cls)
        cls.c = tools.prepare(cls.F)
        cls.real = tools.prepare(cls.R)

    def call(self, name, **arguments):
        return self.c.call_tool(name, arguments)

    def test_INA01_accepted_only_at_the_tool_level(self):
        hidden = entry(self.R, self.hidden)
        self.assertEqual(slugs(self.real.call_tool("find_projects", {"question": hidden["name"], "limit": 20}))[:1], [self.hidden])  # the real index serves it
        env = self.call("find_projects", question=hidden["name"], limit=20)
        self.assertNotIn(self.hidden, slugs(env))
        self.assertNotIn(f'"slug":"{self.hidden}"', json.dumps(env, ensure_ascii=False, separators=(",", ":")))

    def test_a_hidden_slug_and_an_unknown_slug_get_the_same_message(self):
        a, b = self.call("get_project", slug=self.hidden), self.call("get_project", slug="nu-exista-deloc")
        assert_envelope(self, a, "get_project")
        for key in ("status", "reason", "message", "data"):
            self.assertEqual(a[key], b[key])
        self.assertEqual((a["status"], a["reason"]), ("error", "unknown_slug"))
        self.assertNotEqual(self.real.call_tool("get_project", {"slug": self.hidden})["status"], "error")

    def test_a_hidden_entry_is_absent_from_variables_vocabulary_counts_and_refine(self):
        for variable in self.F["vocabulary"]["variables"]:
            env = self.call("get_variable", id=variable["id"])
            self.assertNotIn(self.hidden, [e["slug"] for e in env["data"]["entries"]])
            self.assertEqual(len(env["data"]["entries"]), variable["entries"])
        topics = {i["id"]: i["entries"] for i in self.call("list_vocabulary", kind="topics")["data"]["items"]}
        self.assertEqual(topics, {t["id"]: t["entries"] for t in self.F["vocabulary"]["topics"]})
        before = {i["id"]: i["entries"] for i in self.real.call_tool("list_vocabulary", {"kind": "topics"})["data"]["items"]}
        lost = {c for f in ina_index.FACETS for c in entry(self.R, self.hidden)[f]}
        gone = lambda c: sum(any(c in entry(self.R, s)[f] for f in ina_index.FACETS) for s in (self.hidden, self.draft))
        self.assertTrue(all(topics.get(c, 0) == before[c] - gone(c) for c in lost))
        for topic in list(lost)[:3]:
            env = self.call("find_projects", topic=topic, limit=20)
            self.assertNotIn(self.hidden, slugs(env))
            self.assertEqual(env["data"]["total"], topics.get(topic, 0))
        env = self.call("find_projects", question="date", limit=20)
        self.assertNotIn(self.hidden, json.dumps(env["data"]["refine"]))

    def test_an_entry_with_the_classification_propus_never_reaches_a_tool_result(self):
        draft = entry(self.R, self.draft)
        self.assertEqual(slugs(self.real.call_tool("find_projects", {"question": draft["name"], "limit": 20}))[:1], [self.draft])  # the real index serves it
        env = self.call("find_projects", question=draft["name"], limit=20)
        self.assertNotIn(self.draft, slugs(env))
        self.assertNotIn(f'"slug":"{self.draft}"', json.dumps(env, ensure_ascii=False, separators=(",", ":")))
        a, b = self.call("get_project", slug=self.draft), self.call("get_project", slug="nu-exista-deloc")
        self.assertEqual((a["status"], a["reason"], a["message"], a["data"]), (b["status"], b["reason"], b["message"], b["data"]))
        for variable in self.F["vocabulary"]["variables"]:
            self.assertNotIn(self.draft, [e["slug"] for e in self.call("get_variable", id=variable["id"])["data"]["entries"]])
        for kind in ("topics", "providers", "variables"):
            counts = {i["id"]: i["entries"] for i in self.call("list_vocabulary", kind=kind)["data"]["items"]}
            self.assertEqual(counts, {i["id"]: i["entries"] for i in self.F["vocabulary"][kind]})
        provider = draft["providers"][0]["id"]
        before = self.real.call_tool("find_projects", {"provider": provider, "limit": 20})["data"]["total"]
        after = self.call("find_projects", provider=provider, limit=20)
        if after["status"] != "error":  # an error means that the fixture also proposed this provider
            self.assertNotIn(self.draft, slugs(after))
            self.assertLess(after["data"]["total"], before)
        env = self.call("find_projects", topic=(draft["topics"] or draft["subjects"])[0], limit=20)
        self.assertNotIn(self.draft, slugs(env))
        self.assertNotIn(draft["name"], json.dumps(env["data"]["refine"], ensure_ascii=False))

    def test_a_proposed_card_alias_question_provider_and_group_are_never_served(self):
        for text in ("Set propus fixture", "Set ascuns fixture", "Întrebare propusă fixture", "Întrebare respinsă fixture", "Întrebare a intrării ascunse fixture",
                     "alias propus fixture"):
            for arguments in ({"question": text, "limit": 20}, {"question": text, "kind": "proiect", "limit": 20}):
                env = self.call("find_projects", **arguments)  # the recovery items repeat the question; the data and the message do not hold the fixture text
                self.assertNotIn(text, json.dumps([env["data"], env["message"], env["warnings"]], ensure_ascii=False))
                self.assertTrue(all(r["why"]["question"] in (None, "Întrebare acceptată fixture") for r in env["data"]["results"]))
        for slug in (self.proposed_card, self.hidden, self.asked):
            data = self.call("get_project", slug=slug)
            self.assertNotIn("S902", json.dumps(data, ensure_ascii=False))
            self.assertNotIn("Set propus fixture", json.dumps(data, ensure_ascii=False))
        proposed = self.call("get_variable", id=self.group)
        self.assertEqual((proposed["status"], proposed["reason"]), ("error", "unknown_variable"))
        self.assertEqual(self.call("find_projects", provider=self.provider)["status"], "error")
        self.assertEqual(self.call("find_projects", variable=self.group)["reason"], "unknown_variable")
        self.assertNotIn(self.provider, [i["id"] for i in self.call("list_vocabulary", kind="providers")["data"]["items"]])
        self.assertNotIn(self.group, [i["id"] for i in self.call("list_vocabulary", kind="variables")["data"]["items"]])

    def test_an_accepted_question_and_alias_are_served(self):
        env = self.call("find_projects", question="Întrebare acceptată fixture", limit=20)
        self.assertEqual(slugs(env)[0], self.asked)
        self.assertEqual(env["data"]["results"][0]["why"]["question"], "Întrebare acceptată fixture")
        r = self.c.rank("alias acceptat fixture")
        self.assertEqual([(p["type"], p["id"]) for p in r.phrases], [("topic", self.concept)])
        self.assertEqual([(p["type"], p["id"]) for p in self.c.rank("alias propus fixture").phrases], [])
        env = self.call("get_project", slug=self.carded)
        self.assertIn("S901", [d["id"] for d in env["data"]["datasets"]])
        self.assertTrue(any(a["dataset"] == "S901" for a in env["data"]["access"]))


class Routing(unittest.TestCase):
    """The required fixture case "Routing", on the real index. The question text and the expected slugs come from the evaluation file, never from `ina/`."""

    @classmethod
    def setUpClass(cls):
        cls.c = tools.prepare(REAL_INDEX)
        cls.questions = {q["id"]: q for q in json.loads((SCRIPTS.parent / "ina" / "eval" / "questions.json").read_text(encoding="utf-8"))["questions"]}

    def find(self, qid, **extra):
        q = self.questions[qid]
        return self.c.call_tool("find_projects", {"question": q["question"], "lang": q["lang"], **extra})

    def test_the_county_of_a04_a15_and_a34_is_detected_unverified_and_removed_from_the_text_search(self):
        for qid in ("A04", "A15", "A34"):
            with self.subTest(qid):
                q = self.questions[qid]
                env = self.find(qid)
                assert_envelope(self, env, "find_projects")
                self.assertEqual([(c["kind"], c["value"], c["verified"]) for c in env["data"]["constraints"]], [("judet", q["county"], False)])
                self.assertIn(messages.t("ro", "find.place_note"), env["message"])
                r = self.c.rank(q["question"])
                county_words = set(tools.fold(q["county"]).split()) | {"judetul"}
                self.assertFalse(county_words & set(r.words), r.words)
                self.assertFalse(county_words & {w["word"] for x in env["data"]["results"] for w in x["why"]["words"]})
                self.assertEqual(env["status"], "ok")

    def test_a_question_without_a_county_has_no_constraint(self):
        self.assertEqual(self.find("A16")["data"]["constraints"], [])  # "județul meu": a county word with no name
        self.assertEqual(self.find("A01")["data"]["constraints"], [])

    def test_a21_the_expected_entry_reports_its_archived_status(self):
        slug = self.questions["A21"]["any_of"][0]
        project = self.c.call_tool("get_project", {"slug": slug})
        assert_envelope(self, project, "get_project")
        self.assertEqual(project["data"]["status"], "arhivat")
        self.assertIn("not_live", [w["code"] for w in project["warnings"]])
        env = self.find("A21", limit=20)
        found = [r for r in env["data"]["results"] if r["slug"] == slug]
        self.assertTrue(found, "the archived entry must be in the results of its own question")
        self.assertEqual(found[0]["status"], "arhivat")
        self.assertIn("not_live", [w["code"] for w in env["warnings"]])
        self.assertNotIn(slug, slugs(self.find("A21", live_only=True, limit=20)))

    def test_a36_the_ranked_entry_and_an_evidenced_api_address_are_scored_separately(self):
        # The ranked entries and the count of evidenced addresses are catalogue facts: an edit of `intrari.csv`, a card, an alias or an example question
        # legitimately changes them. The test asserts the two scores apart and the rule under them, not the list of the day.
        q = self.questions["A36"]
        env = self.find("A36")
        first5 = slugs(env)[:5]
        ranked = [slug for slug in q["any_of"] if slug in first5]
        # score 1: the ranking
        self.assertTrue(ranked, f"no entry of any_of in the first five: {first5}")
        # score 2: the evidenced API address, read from the entry (not from the ranking)
        with_api, without_api = [], []
        for slug in ranked:
            data = self.c.call_tool("get_project", {"slug": slug})["data"]
            api_items = [a for a in data["access"] if a["kind"] in ("api", "api-cheie")]
            if api_items:
                self.assertTrue(all(a["url"] for a in api_items), f"{slug}: an API item without a url")
                with_api.append(slug)
            else:  # no invented address: the project page and a web item stay
                self.assertEqual(data["page"], f"https://civtech.gov2.ro/{data['kind']}/{slug}/")
                self.assertTrue(any(a["kind"] == "web" and a["url"] for a in data["access"]), slug)
                without_api.append(slug)
            short = next((r for r in self.find("A36", limit=20)["data"]["results"] if r["slug"] == slug), None)
            if short:  # the short result names an API kind exactly when the full record has one
                self.assertEqual(bool({"api", "api-cheie"} & {a["kind"] for a in short["access"]}), bool(api_items), slug)
        self.assertEqual(sorted(with_api + without_api), sorted(ranked))  # each ranked entry got exactly one of the two answers

    def test_a36_when_the_requested_address_is_unknown_the_result_still_gives_the_project_page(self):
        q = self.questions["A36"]
        unknown = []
        for slug in q["any_of"]:
            data = self.c.call_tool("get_project", {"slug": slug})["data"]
            if not any(a["kind"] in ("api", "api-cheie") and a["url"] for a in data["access"]):
                unknown.append(slug)
                self.assertEqual(data["page"], f"https://civtech.gov2.ro/{data['kind']}/{slug}/")
                self.assertTrue(any(a["kind"] == "web" and a["url"] for a in data["access"]))  # the human page of the project
        self.assertTrue(unknown, "the catalogue has no entry of A36 without an API address; the test needs one")
        env = self.find("A36", limit=20)
        for r in env["data"]["results"]:
            if r["slug"] in unknown:
                self.assertEqual(r["page"], f"https://civtech.gov2.ro/{r['kind']}/{r['slug']}/")
                self.assertFalse({"api", "api-cheie"} & {a["kind"] for a in r["access"]})  # the tool invents no address

    def test_a_forbidden_host_is_reported_as_interzis_and_the_warning_names_the_page(self):
        index = json.loads((SCRIPTS.parent / "ina" / "eval" / "questions.json").read_text(encoding="utf-8"))
        for check in index["recipe_checks"]:
            env = self.c.call_tool("get_project", {"slug": check["slug"]})
            states = {a["automatedAccess"] for a in env["data"]["access"]}
            self.assertIn(check["automatedAccess"], states, check["slug"])
            self.assertNotIn("permis", states, check["slug"])
            self.assertIn("automated_access_forbidden", [w["code"] for w in env["warnings"]])

    def test_every_evaluation_question_returns_a_valid_envelope_and_is_repeatable(self):
        for q in self.questions.values():
            env = self.c.call_tool("find_projects", {"question": q["question"], "lang": q["lang"]})
            assert_envelope(self, env, "find_projects")
            self.assertEqual(env, self.c.call_tool("find_projects", {"question": q["question"], "lang": q["lang"]}))


if __name__ == "__main__":
    unittest.main()
