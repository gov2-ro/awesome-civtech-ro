"""The Baby INA index (docs/specs/baby-ina.md): `site/ina/index.json`, contract `baby-ina-index/1`, and the checks of its two hand-edited files.
Stdlib only.

`build_index` is a pure function of the built items (`build.items_v2`), the data root and the inventory projections. It holds catalogue facts that
are accepted (spec principle 1): public entries, accepted cards, accepted relations, accepted providers, confirmed selectors of reviewed groups,
accepted aliases and accepted example questions. `status`, `score`, `since` and `updated` come from the built items, so the index and the site
use the same functions and the same reference date (`common.today`). The build never calls a model and never makes a request.

`question_problems`, `alias_problems` and `county_problems` are the checks of spec section 8; validate.py reports them.
"""
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import common
from common import (ALIAS_MAX_WORDS, COUNTY_COLUMNS, COUNTY_COUNT, INA_LANGS, INA_STATES, QUESTION_ID, QUESTION_MAX, forbidden, load_aliases,
                    load_counties, load_questions, parse_link, provider_short_name, provider_table, providers_path, public_catalogue, read_providers,
                    split_list)
from inventory_concepts import group_state, selector_state
from inventory_site import group_hits

CONTRACT = "baby-ina-index/1"
CATALOGUE_URL = "https://civtech.gov2.ro/"  # the same address as build.SITE_URL (a test keeps them equal)
LICENCE = {"id": "EUPL-1.2", "text": "Source: CivTech România (civtech.gov2.ro), EUPL-1.2.",
           "url": "https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12"}
INDEX_PATH = "ina/index.json"  # under the site folder
FACETS = ("subjects", "topics", "purposes", "capabilities", "formats", "technologies", "institutions")  # the concept lists of an entry
MCP_LABELS = ("server MCP", "MCP server")
LINK_KINDS = {"api": "api", "mcp": "mcp", "date": "fisier"}  # the typed link roles that the recipe lists, and the kind of each one
OPEN_KINDS = ("api", "fisier")  # an accepted card that states one of these allows automated access to a nonempty address
ENTRY_WEB_LABEL = "Site"
DOCUMENTATION = re.compile(r"(?:^|[/._-])(?:docs?|documentation|documentatie|openapi|swagger|redoc|api-docs|apidocs)(?:[/._?#-]|$)", re.I)
DOCUMENTATION_SUFFIX = ", documentație"
ACCEPTED = "acceptat"  # the one classification state that the index serves
EVAL_FILE = common.ROOT / "ina" / "eval" / "questions.json"


def access_kind_codes(pkg) -> list[str]:
    """The access kinds of the index (spec 6.3): the codes of the list `acces_set` of valori.csv in file order, then `mcp`."""
    return [*pkg.codes.get("acces_set", {}), "mcp"]


def forbidden_list(root: Path) -> list[dict]:
    """The rows of the list of forbidden hosts of a data root (`colectare-interzisa.csv` in its package folder). A root without the file uses the list of the
    repository, so that a host that the repository forbids is never `permis`."""
    path = Path(root).parent / common.FORBIDDEN_PATH.name
    return common.forbidden_rows(path if path.exists() else None)


def fold(text: str) -> str:
    """The text folding of the spec (section 5.4): lower case, no diacritics (NFKD), punctuation as spaces, spaces collapsed."""
    decomposed = unicodedata.normalize("NFKD", (text or "").lower())
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", " ", plain).strip()


# --- The checks of the two hand-edited files and of the county list (spec section 8) ---------------------------------------------------

def header_problem(header: list[str], columns: list[str]) -> str:
    """A message when the header differs from `columns`, else an empty string."""
    missing, extra = [c for c in columns if c not in header], [c for c in header if c not in columns]
    return "; ".join(x for x in (f"lipsesc coloanele: {', '.join(missing)}" if missing else "", f"coloane necunoscute: {', '.join(extra)}" if extra else "") if x)


def eval_questions(path: Path = EVAL_FILE) -> set[str]:
    """The folded questions of the evaluation set. An absent file has none."""
    if not path.exists():
        return set()
    return {fold(q["question"]) for q in json.loads(path.read_text(encoding="utf-8")).get("questions", [])}


def question_problems(rows: list[dict], context: dict) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """([(line, message)] errors, [(line, message)] warnings) of `intrebari.csv`. `rows` start at line 2; the header is checked before.
    `context` has `slugs` (every slug of intrari.csv), `hidden` (the slugs with `clasificare_stare` `ascuns`) and `eval` (the folded questions of the evaluation set).
    Errors: an id that is badly formed or twice; an unknown slug; an empty question or one over 200 characters; `limba` or `stare` outside the list; the same
    folded question twice for one slug.
    Warnings: an accepted question of a hidden entry (the index drops it); an accepted question that folds to a question of the evaluation set."""
    errors: list[tuple[int, str]] = []
    warnings: list[tuple[int, str]] = []
    ids: dict[str, int] = {}
    seen: dict[tuple[str, str], int] = {}
    for line, r in enumerate(rows, 2):
        ident = r["id"] or "?"
        err = lambda msg, line=line, ident=ident: errors.append((line, f"{ident}: {msg}"))
        warn = lambda msg, line=line, ident=ident: warnings.append((line, f"{ident}: {msg}"))
        if not QUESTION_ID.match(r["id"]):
            err("id invalid (Q001, Q002, …)")
        elif r["id"] in ids:
            err(f"id duplicat (și în linia {ids[r['id']]})")
        ids.setdefault(r["id"], line)
        if r["slug"] not in context["slugs"]:
            err(f"slug necunoscut: {r['slug']!r}")
        if not r["intrebare"]:
            err("lipsește intrebare")
        elif len(r["intrebare"]) > QUESTION_MAX:
            err(f"intrebare are {len(r['intrebare'])} caractere; cel mult {QUESTION_MAX}")
        if r["limba"] not in INA_LANGS:
            err(f"limba necunoscută: {r['limba']!r} ({', '.join(INA_LANGS)})")
        if r["stare"] not in INA_STATES:
            err(f"stare necunoscută: {r['stare']!r} ({', '.join(INA_STATES)})")
        folded = fold(r["intrebare"])
        if folded:
            key = (r["slug"], folded)
            if key in seen:
                err(f"aceeași întrebare ca în linia {seen[key]} pentru {r['slug']}")
            seen.setdefault(key, line)
        if r["stare"] == "acceptat":
            if r["slug"] in context["hidden"]:
                warn(f"întrebare acceptată pentru intrarea ascunsă {r['slug']}; indexul o omite")
            if folded and folded in context["eval"]:
                warn("întrebarea se potrivește cu o întrebare din ina/eval/questions.json; evaluarea trebuie să rămână independentă")
    return errors, warnings


def alias_kind(target: str) -> str:
    """The kind of an alias target: `variabila`, `furnizor` or `concept` (a concept id of concepte.csv)."""
    prefix = target.split(":", 1)[0]
    return prefix if prefix in ("variabila", "furnizor") and ":" in target else "concept"


def alias_problems(rows: list[dict], context: dict) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """([(line, message)] errors, [(line, message)] warnings) of `ina-alias.csv`. `rows` start at line 2; the header is checked before.
    `context` has `targets` (the valid values of `tinta`: concept ids, `variabila:<id>`, `furnizor:<id>`) and `labels` (the folded labels that exist).
    Errors: a `tinta` that does not exist; an empty alias or one over six words; `limba` or `stare` outside the list; the same folded alias accepted for two
    targets of the same kind. Warnings: an accepted alias that equals a label that exists."""
    errors: list[tuple[int, str]] = []
    warnings: list[tuple[int, str]] = []
    accepted: dict[tuple[str, str], tuple[str, int]] = {}
    for line, r in enumerate(rows, 2):
        ident = f"{r['tinta'] or '?'} «{r['alias']}»"
        err = lambda msg, line=line, ident=ident: errors.append((line, f"{ident}: {msg}"))
        warn = lambda msg, line=line, ident=ident: warnings.append((line, f"{ident}: {msg}"))
        if r["tinta"] not in context["targets"]:
            err(f"tinta nu există: {r['tinta']!r}")
        words = len(r["alias"].split())
        if not r["alias"]:
            err("lipsește alias")
        elif words > ALIAS_MAX_WORDS:
            err(f"alias are {words} cuvinte; cel mult {ALIAS_MAX_WORDS}")
        if r["limba"] not in INA_LANGS:
            err(f"limba necunoscută: {r['limba']!r} ({', '.join(INA_LANGS)})")
        if r["stare"] not in INA_STATES:
            err(f"stare necunoscută: {r['stare']!r} ({', '.join(INA_STATES)})")
        folded = fold(r["alias"])
        if r["stare"] == "acceptat" and folded:
            key = (alias_kind(r["tinta"]), folded)
            if key in accepted and accepted[key][0] != r["tinta"]:
                err(f"același alias acceptat și pentru {accepted[key][0]} (linia {accepted[key][1]})")
            accepted.setdefault(key, (r["tinta"], line))
            if folded in context["labels"]:
                warn("aliasul este egal cu o etichetă care există deja")
    return errors, warnings


def county_problems(rows: list[dict], header: list[str]) -> list[tuple[int, str]]:
    """[(line, message)] errors of `judete.csv`: a missing column `cod` or `nume`, a row count other than 42, a duplicate `cod` or `nume`."""
    missing = [c for c in COUNTY_COLUMNS if c not in header]
    if missing:
        return [(1, f"lipsesc coloanele: {', '.join(missing)}")]
    errors = []
    if len(rows) != COUNTY_COUNT:
        errors.append((1, f"{len(rows)} rânduri; trebuie {COUNTY_COUNT}"))
    for column in COUNTY_COLUMNS:
        seen: dict[str, int] = {}
        for line, r in enumerate(rows, 2):
            if r[column] in seen:
                errors.append((line, f"{column} duplicat: {r[column]!r} (și în linia {seen[r[column]]})"))
            seen.setdefault(r[column], line)
    return errors


def alias_context(root: Path, package=None) -> dict:
    """What `alias_problems` needs from a root: the valid targets and the folded labels that exist (concept labels and alternatives, group labels, provider names)."""
    import taxonomy_v2
    from data_cards import read_concepts
    pkg = package or taxonomy_v2.load(root)
    groups = read_concepts(root)
    providers = read_providers(providers_path(root))
    targets = set(pkg.concepts) | {f"variabila:{g}" for g in groups} | {f"furnizor:{p['furnizor']}" for p in providers}
    labels = set()
    for c in pkg.concepts.values():
        labels |= {fold(c["eticheta_ro"]), fold(c["eticheta_en"]), *(fold(a) for a in taxonomy_v2.values(c["alternative_ro"]))}
    labels |= {fold(g["label"]) for g in groups.values()}
    for p in providers:
        labels |= {fold(p["nume"]), fold(provider_short_name(p["nume"], p["nume_scurt"]))}
    return {"targets": targets, "labels": labels - {""}}


def question_context(root: Path, package=None, eval_path: Path = EVAL_FILE) -> dict:
    """What `question_problems` needs from a root."""
    import taxonomy_v2
    pkg = package or taxonomy_v2.load(root)
    return {"slugs": set(pkg.entries), "hidden": {s for s, r in pkg.entries.items() if r["clasificare_stare"] == taxonomy_v2.HIDDEN},
            "eval": eval_questions(eval_path)}


# --- The access recipe (spec section 6.3) -------------------------------------------------------------------------------------------

def is_documentation(url: str) -> bool:
    """True when the address looks like documentation (a path or host label such as `docs`, `openapi`, `swagger`), not like a data operation."""
    return bool(url) and bool(DOCUMENTATION.search(url.split("://", 1)[-1]))


def access_item(kind: str, url: str, dataset: str, label: str, basis: str, checked: str, entry_urls: list[str], open_card: bool,
                rows: list[dict] | None = None) -> dict:
    """One item of the recipe, with its `automatedAccess`. `entry_urls` are the addresses of the entry; `open_card` is True when an accepted card states
    `api` or `fisier` for this item. The host check comes first: a listed host of the item, else of the entry (an external file of a listed entry carries the
    entry host), makes the item `interzis`, whatever its kind. Otherwise `permis` needs an open card and a nonempty address; everything else is `necunoscut`."""
    row = forbidden(url, rows) if url else None
    for entry_url in entry_urls:
        if row is not None:
            break
        row = forbidden(entry_url, rows) if entry_url else None
    if row is not None:
        state, reason, restriction = "interzis", row["motiv"], {"host": row["gazda"], "date": row["data"]}
    else:
        state, reason, restriction = ("permis" if open_card and url else "necunoscut"), "", None
    if is_documentation(url) and kind in ("api", "api-cheie"):
        label += DOCUMENTATION_SUFFIX
    return {"kind": kind, "url": url, "dataset": dataset, "label": label, "basis": basis, "automatedAccess": state, "reason": reason,
            "restriction": restriction, "checked": checked}


def access_recipe(item: dict, entry: dict, roles: list[dict], rows: list[dict] | None = None) -> list[dict]:
    """The recipe of one entry. Sources, in this order: (1) each accepted card, one item for each access code (an empty address stays empty);
    (2) each typed link of the roles `api`, `mcp` and `date` (every link; `date` is the kind `fisier`; basis `legatura`); (3) the URL of the entry, as `web`.
    A link or web item (no card) whose kind and nonempty address an earlier item has is dropped; a card item stays, whatever the earlier items, unless the same card
    already has it (kind, address and card id are its key). `item` is the built item, `entry` is the catalogue row (raw `linkuri`)."""
    entry_urls = [u for u in dict.fromkeys([item["url"], entry["url"]]) if u]
    label = {r["key"]: r["label"] for r in roles}
    found: list[dict] = []
    for card in item.get("datasets", []):
        for a in card["access"]:
            found.append(access_item(a["code"], a["url"], card["id"], f"{card['set']}: {a['label']}", card["basis"] or "editorial", card["checked"],
                                     entry_urls, a["code"] in OPEN_KINDS, rows))
    for tok in split_list(entry["linkuri"]):
        role, url = parse_link(tok, roles)
        if role in LINK_KINDS:
            found.append(access_item(LINK_KINDS[role], url, "", label.get(role, role), "legatura", "", entry_urls, False, rows))
    if item["url"]:
        found.append(access_item("web", item["url"], "", ENTRY_WEB_LABEL, "legatura", item["checked"], entry_urls, False, rows))
    seen, seen_card, out = set(), set(), []
    for it in found:
        key = (it["kind"], it["url"])
        if it["url"]:
            if it["dataset"]:  # an accepted card keeps its items and its dataset id, whatever address another card has
                if (*key, it["dataset"]) in seen_card:
                    continue
                seen_card.add((*key, it["dataset"]))
            elif key in seen:
                continue
            seen.add(key)
        out.append(it)
    return out


# --- The index ------------------------------------------------------------------------------------------------------------------------

def reviewed_groups(root: Path) -> list[dict]:
    """The groups of `inventar-concepte.json` that the owner reviewed (`revizuit`), each with its confirmed selectors only. A group with none is left out."""
    from data_cards import read_concepts
    groups = []
    for g in read_concepts(root).values():
        if group_state(g) != "revizuit":
            continue
        confirmed = [s for s in g["selectors"] if selector_state(s) == "confirmat"]
        if confirmed:
            groups.append({**g, "selectors": confirmed})
    return groups


def entry_variables(slug: str, projection: tuple, groups: list[dict]) -> list[dict]:
    """[{id, fields}] of one entry: the reviewed groups that reach its fields, by the one matching rule of the finder (`group_hits`), with the real field names."""
    fields, sources = projection
    out = []
    for group, found in group_hits(slug, fields, sources, groups):
        out.append({"id": group["id"], "fields": sorted({fields[n]["name"] for n, _ in found})})
    return sorted(out, key=lambda v: v["id"])


def aliases_of(rows: list[dict]) -> dict[str, list[dict]]:
    """{tinta: [{text, lang}]} of the accepted alias rows, sorted and without repeats."""
    found: dict[str, set] = {}
    for r in rows:
        found.setdefault(r["tinta"], set()).add((r["alias"], r["limba"]))
    return {t: [{"text": a, "lang": l} for a, l in sorted(s, key=lambda x: (x[1], x[0]))] for t, s in found.items()}


def merge_aliases(*lists: list[dict]) -> list[dict]:
    pairs = {(a["text"], a["lang"]) for lst in lists for a in lst}
    return [{"text": t, "lang": l} for t, l in sorted(pairs, key=lambda x: (x[1], x[0]))]


def build_index(items: list[dict], root: Path, projections: dict, generated: str) -> dict:
    """The index (contract `baby-ina-index/1`) of the public entries `items` of the root, with `generation` set. `projections` is {slug: (fields, sources)} from
    `inventory_site.publish_preview`. `generated` is the day of the build (YYYY-MM-DD). It is the one field that the wall clock sets; `common.today` (the reference date) sets every age-dependent value."""
    import taxonomy_v2
    from common import load_vocabulary
    root = Path(root)
    pkg = load_vocabulary(root)["package"]
    # Only an accepted entry reaches the index, whatever gate ran before: a draft root may hold `propus` entries, and a hidden one is not public.
    catalogue = {e["slug"]: e for e in public_catalogue(root) if e["classification_state"] == ACCEPTED}
    forbidden_rows = forbidden_list(root)
    roles = pkg.link_roles()
    providers = provider_table(read_providers(providers_path(root)))  # accepted rows only
    groups = reviewed_groups(root)
    questions: dict[str, list[dict]] = {}
    for r in sorted(load_questions(root, accepted_only=True), key=lambda r: r["id"]):
        questions.setdefault(r["slug"], []).append({"text": r["intrebare"], "lang": r["limba"]})
    aliases = aliases_of(load_aliases(root, accepted_only=True))

    entries = []
    for item in sorted(items, key=lambda i: i["slug"]):
        slug = item["slug"]
        if slug not in catalogue:
            continue
        entry_providers = {}
        for source in item.get("dataSources", []):
            row = providers.get(source["name"])
            if row:
                entry_providers.setdefault(row["furnizor"], {"id": row["furnizor"], "name": row["nume"]})
        entries.append({
            "slug": slug, "kind": item["kind"], "name": item["name"], "tagline": item["tagline"], "description": item["desc"], "url": item["url"],
            "page": f"{CATALOGUE_URL}{item['kind']}/{slug}/",
            "status": item["status"], "since": item["since"], "updated": item["updated"], "score": item["score"], "checked": item["checked"],
            "descSrc": item["descSrc"],
            **{facet: list(item[facet]) for facet in FACETS},
            "coverageLevel": item["coverageLevel"], "areas": list(item["areas"]), "dataDetail": item["dataDetail"], "dataRelation": item["dataRelation"],
            "providers": [entry_providers[k] for k in sorted(entry_providers)],
            "datasets": item.get("datasets", []),
            "variables": entry_variables(slug, projections.get(slug, ([], [])), groups),
            "access": access_recipe(item, catalogue[slug], roles, forbidden_rows),
            "questions": questions.get(slug, []),
            "keywords": item.get("inventory", {}).get("keywords", ""),
        })

    # --- vocabulary: only what an entry uses (and the broader concepts above it); counts come from the entries above
    concept_count = Counter(c for e in entries for f in FACETS for c in set(e[f]))
    used = set(concept_count)
    for c in list(used):
        used |= pkg.ancestors(c)
    topics = []
    for cid in sorted(used & set(pkg.concepts)):
        c = pkg.concepts[cid]
        topics.append({"id": cid, "scheme": c["schema"], "labelRo": c["eticheta_ro"], "labelEn": c["eticheta_en"],
                       "aliases": merge_aliases([{"text": a, "lang": "ro"} for a in taxonomy_v2.values(c["alternative_ro"])], aliases.get(cid, [])),
                       "broader": taxonomy_v2.values(c["mai_larg"]), "entries": concept_count[cid]})
    topics.sort(key=lambda t: (-t["entries"], t["id"]))

    variable_count = Counter(v["id"] for e in entries for v in e["variables"])
    variables = [{"id": g["id"], "label": g["label"], "definition": g["definition"], "category": g.get("categorie"), "family": g.get("familie"),
                  "ambiguities": list(g.get("ambiguitati", [])), "aliases": aliases.get(f"variabila:{g['id']}", []), "entries": variable_count[g["id"]]}
                 for g in groups if variable_count[g["id"]]]
    variables.sort(key=lambda v: (-v["entries"], v["id"]))

    provider_count = Counter(p["id"] for e in entries for p in e["providers"])
    provider_vocabulary = {}
    for row in providers.values():
        pid = row["furnizor"]
        if pid in provider_count and pid not in provider_vocabulary:
            provider_vocabulary[pid] = {"id": pid, "name": row["nume"], "short": provider_short_name(row["nume"], row["nume_scurt"]), "type": row["tip"],
                                        "aliases": aliases.get(f"furnizor:{pid}", []), "entries": provider_count[pid]}
    provider_list = sorted(provider_vocabulary.values(), key=lambda p: (-p["entries"], p["id"]))

    kind_count = Counter(k for e in entries for k in {a["kind"] for a in e["access"]})
    kind_labels = {c: (r["eticheta_ro"], r["eticheta_en"]) for c, r in pkg.codes.get("acces_set", {}).items()}
    kind_labels.setdefault("mcp", MCP_LABELS)
    access_kinds = [{"code": c, "labelRo": kind_labels[c][0], "labelEn": kind_labels[c][1], "entries": kind_count[c]} for c in access_kind_codes(pkg)]

    area_ids = {a for e in entries for a in e["areas"]}
    todo = list(area_ids)
    while todo:
        for parent in filter(None, pkg.areas[todo.pop()]["parinte"].split("|")):
            if parent not in area_ids:
                area_ids.add(parent)
                todo.append(parent)
    areas = [{"id": a["id"], "label": a["eticheta_ro"], "type": a["tip"], "parent": a["parinte"]} for a in pkg.areas.values() if a["id"] in area_ids]
    counties = sorted(({"code": r["cod"], "name": r["nume"]} for r in load_counties(root)), key=lambda c: c["code"])

    index = {"contract": CONTRACT, "generated": generated, "checked": max((e["checked"] for e in entries), default=""),
             "catalogue": CATALOGUE_URL, "licence": LICENCE, "entries": entries,
             "vocabulary": {"topics": topics, "variables": variables, "providers": provider_list, "accessKinds": access_kinds,
                            "areas": areas, "counties": counties}}
    index["generation"] = generation(index)
    return index


def serialize(index: dict) -> str:
    """The canonical text of an object: sorted keys, compact separators, literal Unicode."""
    return json.dumps(index, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def generation(index: dict) -> str:
    """The first 12 hex digits of the SHA-256 of the index without `generated` and `generation` (spec section 5.1)."""
    body = {k: v for k, v in index.items() if k not in ("generated", "generation")}
    return hashlib.sha256(serialize(body).encode("utf-8")).hexdigest()[:12]


def publish(items: list[dict], root: Path, site: Path, projections: dict, generated: str) -> dict:
    """Write `ina/index.json` under `site` and return the index. `generated` is the day of the build (the wall clock); the reference date is in `common.today`."""
    index = build_index(items, root, projections, generated)
    path = site / INDEX_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(serialize(index), encoding="utf-8")
    return index
