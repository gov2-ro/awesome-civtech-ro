"""Run the Baby INA evaluation set against an index (docs/specs/baby-ina.md, section 9). Standard library only; no network, no model.

    python3 ina/eval/run.py --index site/ina/index.json [--questions ina/eval/questions.json] [--set inflection=suffix --set weights.name=4 ...]
    python3 ina/eval/run.py --index site/ina/index.json --pilot ina/eval/routing-pilot/prompts.json

The set mode prints one line for each question (id, kind, PASS or FAIL, status, the first 5 slugs), the totals for each kind, the recipe checks, the 85% target
and the zero-tolerance checks of spec 9.2. It exits 1 on a zero-tolerance failure and 0 otherwise: a target miss is reported, not an exit code.
The pilot mode prints, for each pilot question, the status, the first 5 slugs and the evidence of the top results that the scoring key of
`ina/eval/routing-pilot/README.md` needs (page, url, status, providers, access items). It does not score: the key stays in the README.

Every call goes through `Catalogue.call_tool`, as a client's call does. `--set` changes one retrieval setting (`ina/tools.py` `Settings`), so that every
measured number is reproducible by a command. The output holds no time and no path: two runs on one index give the same bytes (INA09).
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from ina import tools  # noqa: E402

QUESTIONS = ROOT / "ina" / "eval" / "questions.json"
FORBIDDEN_HOSTS = ROOT / "data" / "taxonomy-v2" / "colectare-interzisa.csv"
KINDS = ("answer", "none", "hidden", "broad")
TARGET_SHARE = 0.85
WIDE = 20  # the largest `limit` of find_projects: the hidden check reads this many results and the full ranking


def parse_value(text: str, current):
    """The value of `--set key=value`, with the type of the current setting."""
    if isinstance(current, tuple):
        return tuple(x.strip() for x in text.split(",") if x.strip())
    if isinstance(current, bool):
        if text.lower() not in ("true", "false"):
            raise ValueError(f"expected true or false, not {text!r}")
        return text.lower() == "true"
    if isinstance(current, int):
        return int(text)
    if isinstance(current, float):
        return float(text)
    return text


def settings_from(pairs: list[str], base: tools.Settings | None = None) -> tools.Settings:
    """`Settings` with the `key=value` changes applied; `weights.<field>=<n>` changes one field weight."""
    s = base or tools.Settings()
    for pair in pairs:
        key, sep, value = pair.partition("=")
        if not sep:
            raise ValueError(f"--set needs key=value, not {pair!r}")
        if key.startswith("weights."):
            name = key.split(".", 1)[1]
            if name not in tools.FIELDS:
                raise ValueError(f"unknown field weight {name!r}; fields: {', '.join(tools.FIELDS)}")
            s = s.with_(weights={name: float(value)})
        elif key in s.as_dict() and key != "weights":
            s = s.with_(**{key: parse_value(value, getattr(s, key))})
        else:
            raise ValueError(f"unknown setting {key!r}; settings: {', '.join(sorted(s.as_dict()))}")
    return s


def settings_line(s: tools.Settings) -> str:
    d = s.as_dict()
    weights = d.pop("weights")
    show = lambda v: ",".join(v) if isinstance(v, tuple) else v  # noqa: E731
    return " ".join([f"{k}={show(d[k])}" for k in sorted(d)] + [f"weights.{k}={weights[k]}" for k in tools.FIELDS])


def find(c: tools.Catalogue, q: dict, limit: int = 5) -> dict:
    return c.call_tool("find_projects", {"question": q["question"], "lang": q.get("lang", "ro"), "limit": limit})


def slugs(env: dict) -> list[str]:
    return [r["slug"] for r in env["data"].get("results", [])]


def forbidden_hosts(c: tools.Catalogue, path: Path | None) -> list[str]:
    """The hosts that forbid automated access: those that the index names in a restriction, and those of the host list when the file is there."""
    hosts = {(a.get("restriction") or {}).get("host", "") for e in c.entries for a in e["access"] if a["automatedAccess"] == "interzis"}
    if path and path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            hosts |= {(row.get("gazda") or "").strip().lower() for row in csv.DictReader(f)}
    return sorted(h for h in hosts if h)


def host_of(url: str) -> str:
    rest = url.split("://", 1)[-1]
    return rest.split("/", 1)[0].split(":", 1)[0].lower()


def on_host(url: str, host: str) -> bool:
    h = host_of(url)
    return bool(h) and (h == host or h.endswith("." + host))


def evaluate(c: tools.Catalogue, questions: list[dict], recipe_checks: list[dict], hosts: list[str], k: int = 5) -> dict:
    """Run the set. Return {rows, totals, recipe, zero}: one row for each question, the totals for each kind, the recipe check lines and the zero-tolerance
    failures (spec 9.2). The tuning scripts import this function; the command line prints its result."""
    rows, zero = [], []
    hidden_slugs = sorted({s for q in questions for s in q.get("must_not", [])})
    for q in questions:
        env = find(c, q, k)
        again = find(c, q, k)
        if env != again:
            zero.append(f"{q['id']}: two calls on one generation gave different envelopes")
        shown = slugs(env)
        ranking = c.rank(q["question"])
        status = env["status"] + (f"({ranking.abstain})" if env["status"] == "no_match" and ranking.abstain else "")
        row = {"id": q["id"], "kind": q["kind"], "status": status, "slugs": shown, "best": 0.0, "at": None}
        row["best"] = ranking.hits[0].relevance if ranking.hits else ranking.best
        if q["kind"] == "answer":
            row["ok"] = bool(set(shown[:k]) & set(q["any_of"]))
            ranked = [c.entries[h.idx]["slug"] for h in ranking.hits]
            row["at"] = next((n + 1 for n, s in enumerate(ranked) if s in q["any_of"]), None)
        elif q["kind"] == "none":
            row["ok"] = env["status"] == "no_match"
        elif q["kind"] == "hidden":
            wide = slugs(find(c, q, WIDE)) + [c.entries[h.idx]["slug"] for h in ranking.hits]
            row["ok"] = not (set(wide) & set(q["must_not"]))
        elif q["kind"] == "broad":
            row["ok"] = env["status"] == "ok" and "broad_question" in [w["code"] for w in env["warnings"]] and bool(env["data"].get("refine"))
        else:
            raise ValueError(f"{q['id']}: unknown kind {q['kind']!r}")
        leaked = set(slugs(find(c, q, WIDE))) & set(hidden_slugs)
        if leaked:
            zero.append(f"{q['id']}: a hidden entry is in the result: {', '.join(sorted(leaked))}")
        rows.append(row)
    for slug in hidden_slugs:
        env = c.call_tool("get_project", {"slug": slug})
        if env["status"] != "error" or env["reason"] != "unknown_slug":
            zero.append(f"get_project {slug}: a hidden entry is served")
    recipe = []
    for check in recipe_checks:
        env = c.call_tool("get_project", {"slug": check["slug"]})
        items = env["data"].get("access", []) if env["status"] == "ok" else []
        wrong = [a for a in items if a["automatedAccess"] != check["automatedAccess"] or not a.get("reason")]
        good = env["status"] == "ok" and items and not wrong
        recipe.append({"slug": check["slug"], "ok": bool(good), "items": len(items),
                       "hosts": sorted({(a.get("restriction") or {}).get("host", "") for a in items}), "wrong": len(wrong)})
        if not good:
            zero.append(f"recipe {check['slug']}: {len(wrong)} of {len(items)} access items are not {check['automatedAccess']} with a reason")
    permis = sorted({(e["slug"], a["url"]) for e in c.entries for a in e["access"]
                     if a["automatedAccess"] == "permis" and any(on_host(a["url"], h) or on_host(e["url"], h) for h in hosts)})
    for slug, url in permis:
        zero.append(f"{slug}: the URL {url} is on a listed host and is permis")
    totals = {kind: [sum(r["ok"] for r in rows if r["kind"] == kind), sum(r["kind"] == kind for r in rows)] for kind in KINDS}
    return {"rows": rows, "totals": totals, "recipe": recipe, "zero": zero, "hosts": hosts}


def target(totals: dict) -> tuple[bool, int]:
    passed, count = totals["answer"]
    need = math.ceil(round(TARGET_SHARE * count, 6))  # 35 of 41
    others = all(totals[kind][0] == totals[kind][1] for kind in ("none", "hidden", "broad"))
    return passed >= need and others, need


def header(c: tools.Catalogue) -> list[str]:
    by_kind = {}
    for e in c.entries:
        by_kind[e["kind"]] = by_kind.get(e["kind"], 0) + 1
    questions = sum(len(e["questions"]) for e in c.entries)
    aliases = sum(len(x.get("aliases", [])) for key in ("topics", "variables", "providers") for x in c.index["vocabulary"][key])
    return [f"index: generation {c.generation}, generated {c.index['generated']}, entries {len(c.entries)} "
            f"({', '.join(f'{k} {n}' for k, n in sorted(by_kind.items()))}), example questions {questions}, aliases {aliases}",
            f"settings: {settings_line(c.settings)}"]


def print_set(c: tools.Catalogue, data: dict, result: dict, k: int):
    for line in header(c):
        print(line)
    print(f"set: {data.get('contract', '')}, {len(data['questions'])} questions, k={k}")
    print()
    for r in result["rows"]:
        extra = f" expected@{r['at'] or '-'}" if r["kind"] == "answer" else ""
        print(f"{r['id']}  {r['kind']:<6}  {'PASS' if r['ok'] else 'FAIL'}  {r['status']:<18}  best={r['best']:.3f}{extra}  {' '.join(r['slugs']) or '-'}")
    print()
    for kind in KINDS:
        passed, count = result["totals"][kind]
        failing = [r["id"] for r in result["rows"] if r["kind"] == kind and not r["ok"]]
        print(f"total {kind:<6} {passed}/{count}  failing: {' '.join(failing) or '-'}")
    print()
    print(f"forbidden hosts checked: {len(result['hosts'])}")
    for r in result["recipe"]:
        print(f"recipe {r['slug']:<20} {'PASS' if r['ok'] else 'FAIL'}  items={r['items']} not-interzis-or-no-reason={r['wrong']} host={','.join(r['hosts'])}")
    met, need = target(result["totals"])
    print()
    print(f"target (at least {need}/{result['totals']['answer'][1]} answer, all none, hidden and broad): {'MET' if met else 'MISSED'}")
    if result["zero"]:
        for line in result["zero"]:
            print(f"zero-tolerance FAIL: {line}")
    else:
        print("zero-tolerance: PASS (hidden entries, recipe checks, permis on a listed host, repeat calls)")


def evidence(c: tools.Catalogue, slug: str, lang: str) -> list[str]:
    env = c.call_tool("get_project", {"slug": slug, "lang": lang})
    d = env["data"]
    lines = [f"    {slug}: status={d['status']} page={d['page']} url={d['url'] or '-'}",
             f"      providers: {', '.join(p['id'] for p in d['providers']) or '-'}"]
    for a in d["access"]:
        restriction = (a.get("restriction") or {}).get("host", "")
        lines.append(f"      access {a['kind']:<9} {a['automatedAccess']:<10} dataset={a['dataset'] or '-':<5} basis={a.get('basis', '')} url={a['url'] or '-'}"
                     + (f" host={restriction}" if restriction else ""))
    for w in env["warnings"]:
        lines.append(f"      warning {w['code']}")
    return lines


def print_pilot(c: tools.Catalogue, data: dict, top: int):
    for line in header(c):
        print(line)
    print(f"pilot: catalogue {data.get('catalogue_commit', '')}, {len(data['questions'])} questions; evidence of the first {top} results")
    for q in data["questions"]:
        env = find(c, q, 5)
        r = c.rank(q["question"])
        rel = {c.entries[h.idx]["slug"]: h.relevance for h in r.hits}
        print()
        print(f"{q['id']}  {env['status']:<8}  best={r.best:.3f}  " + (" ".join(f"{s}({rel[s]:.2f})" for s in slugs(env)) or "-"))
        print(f"  words: {' '.join(r.words) or '-'}  constraints: {' '.join(x['value'] for x in env['data']['constraints']) or '-'}"
              f"  warnings: {' '.join(w['code'] for w in env['warnings']) or '-'}")
        for x in env["data"].get("results", [])[:top]:
            why = x["why"]
            parts = [f"topics={','.join(t['id'] for t in why['topics'])}" if why["topics"] else "",
                     f"variables={','.join(v['id'] for v in why['variables'])}" if why["variables"] else "",
                     f"providers={','.join(p['id'] for p in why['providers'])}" if why["providers"] else "",
                     "words=" + ",".join(f"{w['word']}:{w['field']}" for w in why["words"])]
            parts += [f"{k}={','.join(v) if isinstance(v, list) else v}" for k, v in sorted(why.items()) if k not in ("topics", "variables", "providers", "question", "words") and v]
            print(f"  why {x['slug']}: {' '.join(p for p in parts if p)}")
            for line in evidence(c, x["slug"], q.get("lang", "ro")):
                print(line)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--index", required=True, type=Path, help="the index file (site/ina/index.json)")
    parser.add_argument("--questions", type=Path, default=QUESTIONS, help="the evaluation set (baby-ina-eval/1)")
    parser.add_argument("--pilot", type=Path, help="run the routing pilot prompts instead of the set")
    parser.add_argument("--top", type=int, default=2, help="pilot mode: how many results get their evidence printed (default 2)")
    parser.add_argument("--hosts", type=Path, default=FORBIDDEN_HOSTS, help="the host list (colectare-interzisa.csv); a missing file is skipped")
    parser.add_argument("--set", dest="changes", action="append", default=[], metavar="KEY=VALUE", help="change one retrieval setting; repeat as needed")
    args = parser.parse_args(argv)
    try:
        settings = settings_from(args.changes)
    except ValueError as error:
        parser.error(str(error))
    c = tools.open_catalogue(args.index, settings)
    if args.pilot:
        print_pilot(c, json.loads(args.pilot.read_text(encoding="utf-8")), args.top)
        return 0
    data = json.loads(args.questions.read_text(encoding="utf-8"))
    k = data.get("k", 5)
    result = evaluate(c, data["questions"], data.get("recipe_checks", []), forbidden_hosts(c, args.hosts), k)
    print_set(c, data, result, k)
    return 1 if result["zero"] else 0


if __name__ == "__main__":
    sys.exit(main())
