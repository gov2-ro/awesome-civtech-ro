"""Temporary data roots and built indexes for the tests of Baby INA (docs/briefs/baby-ina-build.md).

`make_root` builds a temporary package under a folder: symbolic links to the real files, except `integrare/` (a copy) and the files that a fixture edits
(copies). No test writes into the real data root; the test module proves it. `build_index` runs the same steps as `build.py --with-ina` on such a root and
returns the index, so a test of the tool layer can use it too:

    root = make_root(tmp, cards=[...], questions=[...], aliases=[...], edit_intrari=fn)
    index = build_index(root, tmp / "site", date(2026, 12, 4))
"""
import csv
import json
import shutil
from datetime import date
from pathlib import Path

import build
import common
import ina_index
import inventory_site
from common import ALIAS_COLS, CARD_OWN_PROVIDER, CARD_COLS, PROFIL_COLS, QUESTION_COLS, write_csv

REAL = common.PUBLIC_ROOT.parent
REFERENCE = date(2026, 12, 4)
PROFILE = "observatii/profil.csv"
# The real files that the tests of Baby INA must leave unchanged.
GUARDED = [REAL / "integrare" / n for n in ("intrari.csv", "intrebari.csv", "fise-date.csv", "pachet.json", "relatii.csv")] + [
    REAL / n for n in ("ina-alias.csv", "judete.csv", "furnizori.csv", "inventar-concepte.json", "colectare-interzisa.csv", "concepte.csv")]


def question(**values) -> dict:
    """One row of `intrebari.csv`; a column that the caller leaves out is empty."""
    return {c: values.get(c, "") for c in QUESTION_COLS}


def alias(**values) -> dict:
    """One row of `ina-alias.csv`; a column that the caller leaves out is empty."""
    return {c: values.get(c, "") for c in ALIAS_COLS}


def card(**values) -> dict:
    """One row of `fise-date.csv`; an accepted card gets the columns that the check needs, unless the caller sets them."""
    row = {c: values.get(c, "") for c in CARD_COLS}
    if row["stare"] == "acceptat":
        row.update({k: v for k, v in {"inregistrare": "o înregistrare", "dovada": "https://example.org/dovada", "verificat_la": "2026-11-20"}.items() if not row[k]})
    return row


def read_rows(path: Path) -> tuple[list[str], list[dict]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def edit_csv(path: Path, change):
    """Apply `change(rows)` to the rows of a CSV file (it may change them in place or return a new list) and write the file back."""
    header, rows = read_rows(path)
    rows = change(rows) or rows
    write_csv(path, header, rows)


def detach(path: Path) -> Path:
    """Replace a symbolic link of the temporary package by a copy of its target, so that the fixture can edit it. A real file stays as it is."""
    if path.is_symlink():
        target = path.resolve()
        path.unlink()
        if target.is_dir():
            shutil.copytree(target, path)
        else:
            shutil.copy2(target, path)
    return path


def make_root(tmp: Path, cards=None, questions=None, aliases=None, edit_intrari=None, edit_providers=None, edit_groups=None, edit_profile=None, forbidden=None, edit_valori=None, edit_relations=None, edit_concepts=None) -> Path:
    """The integration root of a temporary package under `tmp`.
    `cards`, `questions`, `aliases`: rows for `fise-date.csv`, `intrebari.csv` and `ina-alias.csv` (default: none; the real files have a header only, or the real rows).
    `edit_intrari(rows)`, `edit_providers(rows)`, `edit_profile(rows)`: change the rows of `intrari.csv`, `furnizori.csv` and `observatii/profil.csv`.
    `forbidden`: rows for the root's own `colectare-interzisa.csv` (a copy; the default is a link to the real list). `edit_valori(rows)`: change the rows of `valori.csv`; `edit_relations(rows)`: change the rows of `integrare/relatii.csv`; `edit_concepts(rows)`: change the rows of `concepte.csv`.
    `edit_groups(document)`: change the parsed `inventar-concepte.json`. A file that is not edited stays a link to the real file."""
    package = Path(tmp) / "taxonomy-v2"
    package.mkdir(parents=True)
    for source in REAL.iterdir():
        if source.name == "integrare":
            shutil.copytree(source, package / "integrare")
        else:
            (package / source.name).symlink_to(source.resolve())
    root = package / "integrare"
    write_csv(root / common.CARDS_FILE, CARD_COLS, cards or [])
    write_csv(root / common.QUESTIONS_FILE, QUESTION_COLS, questions or [])
    detach(package / common.ALIAS_FILE)
    write_csv(package / common.ALIAS_FILE, ALIAS_COLS, aliases or [])
    if edit_intrari:
        edit_csv(root / "intrari.csv", edit_intrari)
    if edit_providers:
        edit_csv(detach(package / common.PROVIDERS_FILE), edit_providers)
    if forbidden is not None:
        write_csv(detach(package / common.FORBIDDEN_PATH.name), common.FORBIDDEN_COLS, forbidden)
    if edit_relations:
        edit_csv(root / "relatii.csv", edit_relations)
    if edit_concepts:
        edit_csv(detach(package / "concepte.csv"), edit_concepts)
    if edit_valori:
        edit_csv(detach(package / "valori.csv"), edit_valori)
    if edit_groups:
        path = detach(package / "inventar-concepte.json")
        document = json.loads(path.read_text(encoding="utf-8"))
        edit_groups(document)
        path.write_text(json.dumps(document, ensure_ascii=False, indent=1), encoding="utf-8")
    if edit_profile:
        observations = package / "observatii"
        if observations.is_symlink():  # a folder of links to the real folder's files, except the profile, which is a copy
            real = observations.resolve()
            observations.unlink()
            observations.mkdir()
            for source in real.iterdir():
                (observations / source.name).symlink_to(source)
        profile = detach(observations / "profil.csv")
        header, rows = read_rows(profile)
        write_csv(profile, PROFIL_COLS, edit_profile(rows) or rows)
    return root


def build_index(root: Path, site: Path, reference: date = REFERENCE, generated: str | None = None) -> dict:
    """The index of a root, built as `build.py --with-inventory --with-ina` builds it, for the reference date. `generated` is the day of the build (default: the
    reference date). The site folder only receives the inventory files."""
    site.mkdir(parents=True, exist_ok=True)
    common.set_reference_date(reference)
    try:
        items, _ = build.items_v2(root, site)
        projections = inventory_site.publish_preview(items, root, site)
        return ina_index.build_index(items, root, projections, generated or reference.isoformat())
    finally:
        common.set_reference_date(None)


def references(index: dict) -> list[str]:
    """The ids of the index that do not resolve in its vocabulary: an empty list means every id resolves."""
    v = index["vocabulary"]
    known = {"topics": {t["id"] for t in v["topics"]}, "variables": {x["id"] for x in v["variables"]}, "providers": {p["id"] for p in v["providers"]},
             "areas": {a["id"] for a in v["areas"]}, "kinds": {k["code"] for k in v["accessKinds"]}}
    missing = []
    for t in v["topics"]:
        missing += [f"broader {b} of {t['id']}" for b in t["broader"] if b not in known["topics"]]
    for a in v["areas"]:
        missing += [f"parent {p} of {a['id']}" for p in a["parent"].split("|") if p and p not in known["areas"]]
    for e in index["entries"]:
        for facet in ina_index.FACETS:
            missing += [f"{facet} {c} of {e['slug']}" for c in e[facet] if c not in known["topics"]]
        missing += [f"area {a} of {e['slug']}" for a in e["areas"] if a not in known["areas"]]
        missing += [f"variable {x['id']} of {e['slug']}" for x in e["variables"] if x["id"] not in known["variables"]]
        missing += [f"provider {p['id']} of {e['slug']}" for p in e["providers"] if p["id"] not in known["providers"]]
        missing += [f"access kind {a['kind']} of {e['slug']}" for a in e["access"] if a["kind"] not in known["kinds"]]
        for d in e["datasets"]:  # a card names key variables and a provider; each id resolves too (the own provider of a card is not a listed provider)
            missing += [f"card {d['id']} key variable {k['id']} of {e['slug']}" for k in d["keyVariables"] if "id" in k and k["id"] not in known["variables"]]
            if d["provider"]["id"] != CARD_OWN_PROVIDER and d["provider"]["id"] not in known["providers"]:
                missing.append(f"card {d['id']} provider {d['provider']['id']} of {e['slug']}")
    return missing
