"""Merge proiecte.csv + orgs.csv + profil.csv into site/data.json (the browser's copy), site/feed.xml
(RSS, newest projects first), site/llms.txt (the whole list as Markdown, for language models; llmstxt.org) and
site/proiect/<slug>/index.html (one page per entry, for link previews and
search engines; git ignores them, the Pages workflow builds them). All generated, not edited.
The page's folder is the entry's tab: site/proiect/, site/organizatie/, site/resursa/ or site/publicatie/.

    python3 scripts/build.py
    python3 scripts/build.py --site-dir /tmp/civtech-v1                     # the same site, written elsewhere
    python3 scripts/build.py --data-dir data/taxonomy-v2/integrare --site-dir /tmp/civtech-v2 --allow-draft
    python3 scripts/build.py --with-inventory --with-ina --reference-date 2026-12-04       # also site/ina/index.json (Baby INA), replayed for a fixed date

--data-dir selects the data root (default: the public root, PUBLIC_ROOT in common.py; data/, the v1 layout, until the
cutover). A taxonomy v2 root builds the v2 payload (schemaVersion 2). --site-dir writes every output, page deletion,
asset stamp and image there: it first copies the template, assets and images of site/, so a preview never touches site/.
--reference-date fixes the date that status, score and age use, for the site and for the Baby INA index (default: today).
Only the public root may write site/ (the default --site-dir). A v2 public root always passes the publication gate:
it needs accepted classifications and no open high-priority review item. Any other v2 root needs a separate --site-dir
and --allow-draft; the preview then says that its classifications are proposals. --allow-draft never writes site/.
"""
import argparse
import hashlib
import html
import json
import math
import re
import shutil
import sys
from collections import Counter
from email.utils import format_datetime
from xml.sax.saxutils import escape
from datetime import date, datetime, timezone

from pathlib import Path
from urllib.parse import quote

import common
import entry_page
from data_cards import cards_by_entry
from common import (BOILERPLATE, DATA, DATA_GROUPS, NETWORK_ROLES, PUBLIC_ROOT, ROOT, SITE, coverage_line, data_schema, domain_of, kept_by_slug, label_coverage,
                    link_host, load_catalogue, load_entries, load_mentions, load_profile, load_vocabulary, observation_paths,
                    parse_link, public_catalogue, read_csv, split_list, split_tip, status_of, years_since)

CODE_ROLES = ("github", "gitlab", "cod")
SITE_URL = "https://civtech.gov2.ro/"
FEED_SIZE = 40
REPO_URL = "https://github.com/gov2-ro/awesome-civtech-ro"
INA_MCP_URL = "https://api-civtech.gov2.ro/mcp"  # Baby INA, the MCP server of the catalogue (docs/baby-ina/)
PAGE_KINDS = ("proiect", "organizatie", "resursa", "publicatie")  # the folders under site/ that entry_pages() owns
# The public entries that changed section, mapped to their old section. Each one keeps a stub page at its old address
# (see redirect_stubs), and an entry that left `proiect` keeps its old feed GUID (see feed). Add a slug here only when
# its old address was public.
MOVED = {**dict.fromkeys(("statul-digital", "complet-online", "prima-cifra", "pe-datorie", "ultima-noapte-pib", "constru-pentru-cine",
                          "orasul-care-se-intinde", "trei-din-patru", "unde-se-termina-asfaltul", "de-unde-vine-apa", "recontorizarea",
                          "pensie-din-bursa", "piratii-digitali-ai-kremlinului"), "resursa"),  # 2026-11-18
         **dict.fromkeys(("harta-digitalizarii-primariilor", "interoperabilitate", "comasarea-comunelor", "mortalitate-evitabila",
                          "calendar-strategic", "orase-vii", "pacienti-medic", "cat-costa-un-vot", "cate-voturi-aduce-un-primar",
                          "generatiile-romaniei", "unul-din-100", "ce-face-statul-cu-1000-de-lei"), "proiect")}  # 2026-11-18
DEFAULT_SHARE = {"src": "img/share.png", "w": 1106, "h": 558}
GENERATED = ("data.json", "summary.json", "feed.xml", "llms.txt", "sitemap.xml", "indexnow.json", "inventar", "date", "entitati", "ina", *PAGE_KINDS)  # what a build writes; never copied from site/


def pick_desc(desc: str, prof: dict) -> tuple[str, str]:
    """The curated description unless empty or boilerplate; then the site's own meta description."""
    if desc and not BOILERPLATE.match(desc):
        return desc, "catalog"
    d = prof.get("description", "")
    if len(d) >= 40 and prof.get("status") in ("activ", "mutat"):
        return d, "site"
    return "", ""


def next_row(rows: dict[str, int], tab: str) -> int:
    """The next row number of a tab of the Sheet (the tab has the CSV's rows, in order, under a header)."""
    rows[tab] += 1
    return rows[tab]


def authors(cell: str, orgs: dict[str, dict]) -> list[dict]:
    """The `autor` cell as a list of {name, org}. A name that is the slug of a row in orgs.csv becomes that
    organisation (its own name, and `org` = its slug); any other name stays as written."""
    out = {}
    for name in re.split(r"\s+[/&]\s+|,\s*", cell or ""):
        name = name.strip()
        if len(name) <= 2:
            continue
        a = {"name": orgs[name]["nume"], "org": name} if name in orgs else {"name": name, "org": ""}
        out.setdefault(a["org"] or a["name"], a)
    return list(out.values())


def keywords(cell: str, rules: dict) -> list[str]:
    out = []
    for k in cell.split(","):
        k = re.sub(r"\s+", "-", k.strip().lower())
        if not k or re.match(r"^loca?l?:", k) or k in rules["ignora"]:
            continue
        k = rules["alias"].get(k, k)
        if k not in out:
            out.append(k)
    return out


def links(cell: str, social: dict, roles: list[dict], site: Path = SITE) -> list[dict]:
    """The 'linkuri' cell ("rol:URL" or bare URL), then social links the profiler found on the homepage."""
    label = {r["key"]: r["label"] for r in roles}
    out = {}
    for tok in split_list(cell):
        role, url = parse_link(tok, roles)
        out.setdefault(role if role not in ("web", *CODE_ROLES) else url,
                       {"role": role, "label": label[role], "url": url, "src": "manual"})
    for role, url in social.items():
        if re.search(r"/(events|groups)/", url):
            continue
        out.setdefault(role, {"role": role, "label": label.get(role, role), "url": url, "src": "site"})
    # A link that shows no network logo shows the favicon of its host, when the profiler stored one.
    for l in out.values():
        host = link_host(l["url"])
        if l["role"] not in NETWORK_ROLES and (site / "img" / "linkicon" / f"{host}.webp").exists():
            l["icon"] = f"img/linkicon/{host}.webp"
    order = list(label)
    return sorted(out.values(), key=lambda l: order.index(l["role"]))


def repo_stats(p: dict) -> dict:
    """GitHub facts of the entry's repository for the drawer; only the values the profiler found."""
    if not p.get("repo"):
        return {}
    out = {"name": p["repo"], "url": f"https://github.com/{p['repo']}", "archived": bool(p.get("repo_archived"))}
    for col, key in (("stars", "stars"), ("forks", "forks"), ("open_issues", "issues"), ("commits", "commits"),
                     ("contributors", "contributors")):
        if p.get(col) not in (None, ""):
            out[key] = num(p[col])
    for col, key in (("last_commit", "last"), ("license", "license"), ("language", "language")):
        if p.get(col):
            out[key] = p[col]
    return out


def num(v) -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def last_activity(p: dict, today: date | None = None) -> str:
    """Newest sign of life: a dated update wins. Only without one, the copyright year in the footer stands in, as
    <year>-01-01 and never after today (many footers print the current year by script, so it is weak evidence)."""
    if p.get("updated"):
        return p["updated"]
    cy = num(p.get("copyright_year"))
    fallback = f"{cy:04d}-01-01" if cy else ""
    return fallback if fallback and fallback <= (today or common.today()).isoformat() else ""


def since(p: dict) -> tuple[str, str]:
    """Earliest trace: first Wayback capture or repo creation; the first TLS certificate only when
    neither exists, since a domain can be older than the project now living on it."""
    seen = min(((d, s) for d, s in ((p.get("first_seen", ""), "arhiva"), (p.get("repo_created", ""), "cod")) if d),
               default=("", ""))
    return seen if seen[0] else ((p["cert_first"], "certificat") if p.get("cert_first") else ("", ""))


# Entries whose early Wayback captures show an earlier use of the domain, not the project. `since` skips those
# captures and takes the repository date, or the first certificate. Value: what the captures show.
EARLIER_DOMAIN_USE = {
    "lista-firme": "the 2011 captures are a GoDaddy parking page; the certificate (2024-04-18) and the repo (2024-05-04) date the project",
}


def site_profile(path: Path) -> dict:
    """load_profile, without the first-capture date of the entries in EARLIER_DOMAIN_USE."""
    profile = load_profile(path)
    for slug in EARLIER_DOMAIN_USE.keys() & profile.keys():
        profile[slug] = {**profile[slug], "first_seen": ""}
    return profile


def reach_features(mentions: list[dict], labels: list[dict]) -> dict[str, dict]:
    """Per slug, from the kept search results: how many distinct hosts give independent attention (the page is about
    the entry, and the page is not the entry's own channel, as labelled by review.py), split by kind of source, and
    the date of the newest such page. A label counts for the kept row of the same slug and URL; a label for a URL that
    is no longer kept counts for nothing. Three cases:
    - every kept row is labelled: `indep` counts the labelled independent hosts only;
    - some are: `indep` also counts the hosts of the unlabelled kept rows, and the entry carries `provisional: true`
      (the other counts and `ultima` come from the labels, so they are lower bounds);
    - none is (no review yet, or every label is stale): the kept hosts stand in for `indep` and the rest is 0."""
    kept = kept_by_slug(mentions)
    label = {(l["slug"], l["url"]): l for l in labels}
    hosts = lambda rows: len({r["host"] for r in rows})
    out = {}
    for slug in kept.keys() | {l["slug"] for l in labels}:
        rows = kept.get(slug, [])
        done = [r for r in rows if (slug, r["url"]) in label]
        if rows and not done:
            out[slug] = {"indep": hosts(rows), "stiri": 0, "cercetare": 0, "guvern": 0, "ultima": ""}
            continue
        good = [r for r in done if label[(slug, r["url"])]["despre_proiect"] == "1" and label[(slug, r["url"])]["independent"] == "1"]
        open_rows = [r for r in rows if (slug, r["url"]) not in label]
        of = lambda kind: [r for r in good if label[(slug, r["url"])]["tip_sursa"] == kind]
        out[slug] = {"indep": hosts(good + open_rows), "stiri": hosts(of("stire")), "cercetare": hosts(of("cercetare")),
                     "guvern": hosts(of("guvern")), "ultima": max((r["date"] for r in good), default=""),
                     **({"provisional": True} if open_rows else {})}
    return out


NO_REACH = {"indep": 0, "stiri": 0, "cercetare": 0, "guvern": 0, "ultima": ""}


def score(e: dict, p: dict, alive: bool, desc: str, img, reach: dict, classified: bool) -> int:
    """0–100 relevance estimate: recent activity, reach, volume, longevity and how well it is documented.
    A heuristic for ordering, not a verdict; the weights are meant to be tuned. `classified` is one yes/no signal
    (v1: keywords exist; v2: a primary subject exists), so more assigned concepts never raise the score."""
    lg = lambda v, top: min(1.0, math.log1p(num(v)) / math.log1p(top))
    act = years_since(last_activity(p))
    activity = 0.3 if act is None else 1 if act < .25 else .75 if act < 1 else .45 if act < 2 else .2 if act < 4 else 0
    opr = float(p.get("opr") or 0)
    # Weights sum to 1; every term is log-scaled except Open PageRank.
    r = (.30 * lg(p.get("archive_months"), 120) + .20 * lg(reach["indep"], 15) + .10 * lg(reach["stiri"], 10)
         + .05 * lg(reach["cercetare"] + reach["guvern"], 5) + .15 * min(1.0, opr / 6)
         + .10 * lg(p.get("wiki_refs"), 20) + .10 * lg(p.get("stars"), 200))
    volume = lg(p.get("sitemap_urls"), 5000)
    age = years_since(since(p)[0])
    longevity = min(1.0, (age or 0) / 8)
    docs = sum([bool(e["descriere_scurta"]), bool(desc), classified, bool(img)]) / 4
    total = 30 * activity + 25 * r + 15 * volume + 15 * longevity + 15 * docs
    return round(total * (1 if alive else .4))


# The catalogue files whose git history dates each entry: v1 first, then the v2 table that replaced them.
CATALOGUE_HISTORY = ("data/proiecte.csv", "data/orgs.csv", "data/taxonomy-v2/integrare/intrari.csv")


def added_dates() -> dict[str, str]:
    """slug -> the date of the first commit that wrote a public row with that slug to a catalogue file: a row
    added hidden (`clasificare_stare` `ascuns`) dates from the commit that shows it. Empty when git or the full
    history is missing (a shallow clone dates every row to its tip commit)."""
    import csv
    import subprocess
    from taxonomy_v2 import HIDDEN
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
    shallow = git("rev-parse", "--is-shallow-repository")
    if shallow.returncode or shallow.stdout.strip() != "false":
        print("feed: no full git history; the feed dates entries by `since`", file=sys.stderr)
        return {}
    log = git("log", "--reverse", "--format=@@%as", "-p", "--unified=0", "--no-renames", "--", *CATALOGUE_HISTORY)
    out, day = {}, ""
    for line in log.stdout.splitlines():
        if line.startswith("@@") and not line.startswith("@@ "):
            day = line[2:]
        elif (line.startswith("+") and not line.startswith("+++") and (m := re.match(r"\+([a-z0-9][a-z0-9-]*),", line))
              and HIDDEN not in next(csv.reader([line[1:]]))):
            out.setdefault(m[1], day)
    return out


def feed(items: list[dict], generated: datetime, vocabulary: dict | None = None, added: dict[str, str] | None = None) -> str:
    """RSS 2.0 of the live entries of every section, newest first by the date added to the catalogue (git history), else by `since`
    (first trace on the web). Each item carries the subjects and topics as categories, the description and the original URL."""
    added = added_dates() if added is None else added
    label = {c["id"]: c["label"] for c in (vocabulary or {}).get("concepts", [])}
    live = [i for i in items if (added.get(i["slug"]) or i["since"]) and i["status"] not in ("offline", "arhivat")]
    when = lambda i: added.get(i["slug"]) or i["since"]
    out = []
    for i in sorted(live, key=lambda i: (when(i), i["since"]), reverse=True)[:FEED_SIZE]:
        link = f"{SITE_URL}{i['kind']}/{i['slug']}/"
        # Until 2026-11-18 the feed held only projects: an entry that left `proiect` keeps that GUID, so readers do not show it again.
        guid = f"{SITE_URL}proiect/{i['slug']}/" if MOVED.get(i["slug"]) == "proiect" and i["kind"] != "proiect" else link
        cats = [label[c] for c in dict.fromkeys([i["primarySubject"], *i["subjects"], *i["topics"]] if "subjects" in i else []) if c in label]
        body = [f"<p><strong>{html.escape(i['tagline'])}</strong></p>" if i["tagline"] else "",
                f"<p>{html.escape(i['desc'])}</p>" if i["desc"] and i["desc"] != i["tagline"] else "",
                f'<p>Site: <a href="{html.escape(i["url"])}">{html.escape(i["domain"] or i["url"])}</a></p>' if i["url"] else "",
                f"<p>Pe web din: {i['since']}</p>" if i["since"] else "",
                f"<p>Subiecte: {html.escape(', '.join(cats))}</p>" if cats else ""]
        out.append(f"""<item><title>{escape(i['name'])}</title><link>{escape(link)}</link><guid isPermaLink="true">{escape(guid)}</guid>
{''.join(f'<category>{escape(c)}</category>' for c in cats)}<description>{escape(''.join(body))}</description><pubDate>{format_datetime(datetime.fromisoformat(when(i)).replace(tzinfo=timezone.utc))}</pubDate></item>""")
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>CivTech România — intrări noi</title><link>{SITE_URL}</link>
<atom:link href="{SITE_URL}feed.xml" rel="self" type="application/rss+xml"/>
<description>Cele mai noi proiecte, organizații, resurse și analize din colecția CivTech România.</description><language>ro</language>
<lastBuildDate>{format_datetime(generated)}</lastBuildDate>
{chr(10).join(out)}
</channel></rss>
"""


STATUS_LABELS = {"activ": "Activ", "offline": "Offline", "arhivat": "Arhivat", "necunoscut": "Neconfirmat", "neverificat": "Neverificat"}  # as STATUS in site/app.js


def summary(items: list[dict], vocabulary: dict, added: dict[str, str], generated: datetime | None = None, checked: str = "",
            providers: list[dict] = ()) -> dict:
    """site/summary.json (schema 1): the counts and the newest entries that another site (gov2.ro) shows. Only counts and text as the
    catalogue gives it. The filter addresses use the values that app.js reads (`?subj=subiect%3A<id>`). `added` is the result of added_dates();
    an entry it does not date falls back to `since`, as in the feed. `providers` are the rows of furnizori.csv (an accepted row maps a source name)."""
    concepts = {c["id"]: c for c in vocabulary.get("concepts", []) if c["scheme"] == "subiect"}
    roots = list(vocabulary["subjectOrder"])
    up = lambda i: [a for t in concepts.get(i, {}).get("broader", []) for a in (t, *up(t))]  # all broader concepts
    subj, topic = Counter(), Counter()
    for i in items:  # the same sets as `_f.subj` and `_f.topic` in app.js
        t = set(i["topics"]) | {a for x in i["topics"] for a in up(x) if concepts.get(a, {}).get("broader")}
        s = set(i["subjects"]) | {a for x in i["topics"] for a in up(x) if not concepts.get(a, {}).get("broader")} | t
        subj.update(s & set(roots))
        topic.update(x for x in t if concepts.get(x, {}).get("broader"))
    label = lambda c: concepts[c]["label"]
    short = lambda c: c.split(":", 1)[1]
    ranked = lambda cnt, keys: sorted(keys, key=lambda c: (-cnt[c], label(c)))
    mapped = {r["nume_sursa"]: r for r in providers if r["stare"] == "acceptat"}
    prov, prov_label = Counter(), {}
    for i in items:
        names = {(r["furnizor"], common.provider_short_name(r["nume"], r["nume_scurt"])) if (r := mapped.get(d["name"]))
                 else (re.sub(r"[^a-z0-9]+", "-", d["name"].lower()).strip("-"), common.provider_short_name(d["name"])) for d in i["dataSources"]}
        prov.update(k for k, _ in names)
        prov_label.update(dict(names))
    link = lambda i, role: any(l["role"] == role for l in i["links"])
    ref = lambda i: {"slug": i["slug"], "name": i["name"], "url": f"{SITE_URL}{i['kind']}/{i['slug']}/"}
    when = lambda i: added.get(i["slug"]) or i["since"]
    live = sorted((i for i in items if when(i) and i["status"] not in ("offline", "arhivat")), key=lambda i: (when(i), i["since"]), reverse=True)
    card = lambda i: {"slug": i["slug"], "name": i["name"], "tagline": i["tagline"], "added": when(i), "url": ref(i)["url"]}
    return {
        "schema": 1,
        "generated_at": (generated or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "checked": checked,
        "site": SITE_URL,
        "total": len(items),
        "kinds": [{"key": k["key"], "label": k["label"], "n": sum(i["kind"] == k["key"] for i in items), "url": f"{SITE_URL}{k['key']}/"} for k in vocabulary["kinds"]],
        "status": [{"key": k, "label": STATUS_LABELS.get(k, k), "n": n} for k, n in sorted(Counter(i["status"] for i in items).items(), key=lambda kv: (-kv[1], kv[0]))],
        "subjects": [{"key": short(c), "label": label(c), "n": subj[c], "url": f"{SITE_URL}?subj={quote(c, safe='')}"} for c in ranked(subj, roots)],
        "topics": [{"key": short(c), "label": label(c), "n": topic[c], "url": f"{SITE_URL}?topic={quote(c, safe='')}"} for c in ranked(topic, topic)[:12]],
        "providers": [{"key": k, "label": prov_label[k], "n": n} for k, n in sorted(prov.items(), key=lambda kv: (-kv[1], prov_label[kv[0]]))[:10]],
        "api": [ref(i) for i in items if link(i, "api") or "format:api" in i["formats"]],
        "mcp": [ref(i) for i in items if link(i, "mcp") or "tehnologie:mcp" in i["technologies"]],
        "code": {"with_link": sum(bool(i["code"]) for i in items)},
        "newest": [{"slug": i["slug"], "kind": i["kind"], **card(i), "icon": SITE_URL + i["icon"] if i["icon"] else None} for i in live[:8]],
        "analyses": [card(i) for i in live if i["kind"] == "publicatie"][:8],
    }


def data_pages(site: Path) -> list[str]:
    """The pages of the data finder that this build wrote (`--with-inventory`): `date/` and every `date/<name>/`, as
    addresses. Each one gets a canonical link to its own address, so that a filtered view (`?q=...`) of the finder does
    not count as another page. The templates in scripts/templates/ carry no canonical link of their own."""
    urls = []
    for page in sorted((site / "date").rglob("index.html")) if (site / "date").is_dir() else []:
        url = SITE_URL + page.parent.relative_to(site).as_posix() + "/"
        doc = page.read_text(encoding="utf-8")
        if 'rel="canonical"' not in doc:
            page.write_text(swap(doc, r"</head>", f'<link rel="canonical" href="{esc(url)}">\n</head>'), encoding="utf-8")
        urls.append(url)
    return urls


def sitemap(items: list[dict], site: Path) -> str:
    """sitemap.xml: the home page, the archive of each section, one page per entry and the pages of the data finder
    (`data_pages`). site/robots.txt (hand-edited) names it. The stubs at old addresses stay out (they point to the new
    page), and so does /entitati/, whose pages carry `noindex`. No <lastmod>: no date records when a page last changed."""
    urls = [SITE_URL, *(f"{SITE_URL}{k}/" for k in PAGE_KINDS if (site / k / "index.html").exists()),
            *(f"{SITE_URL}{i['kind']}/{i['slug']}/" for i in items), *data_pages(site)]
    body = "\n".join(f"<url><loc>{escape(u)}</loc></url>" for u in urls)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{body}
</urlset>
'''


def clip(text: str, n: int) -> str:
    """`text` cut at a word boundary before `n` characters, with an ellipsis."""
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(" ", 1)[0] if " " in text[:n] else text[:n]
    return cut.rstrip(" ,.;:–-") + "…"


ASSET_LINKS = {"style.css": r'(href="style\.css)(\?v=[0-9a-f]+)?(")', "app.js": r'(src="app\.js)(\?v=[0-9a-f]+)?(")',
               "structure.css": r'(href="structure\.css)(\?v=[0-9a-f]+)?(")'}


def stamp_assets(site: Path = SITE) -> bool:
    """Put a hash of style.css and app.js in their links in site/index.html (?v=<hash>). Cloudflare and browsers keep
    these two files for hours (measured: cache-control max-age=14400, cf-cache-status HIT), while the page itself is not
    cached; a changed file gets a new address, so the new page never meets the old file. Run it before the page writers,
    which copy index.html. Returns True when index.html changed."""
    path = site / "index.html"
    doc = path.read_text(encoding="utf-8")
    for name, rx in ASSET_LINKS.items():
        if not (site / name).exists() and name not in ("style.css", "app.js"):
            continue
        digest = hashlib.sha1((site / name).read_bytes()).hexdigest()[:10]
        doc, n = re.subn(rx, lambda m: f"{m.group(1)}?v={digest}{m.group(3)}", doc)
        if n != 1:
            raise SystemExit(f"{path} must link {name} exactly once (found {n})")
    doc = common.with_pinz(doc)
    changed = doc != path.read_text(encoding="utf-8")
    if changed:
        path.write_text(doc, encoding="utf-8")
    return changed


def esc(v) -> str:
    return html.escape(str(v), quote=True)


def swap(doc: str, pattern: str, repl: str) -> str:
    doc, n = re.subn(pattern, lambda _: repl, doc, count=1, flags=re.S)
    if not n:
        raise SystemExit(f"site/index.html has no {pattern}: the page writers in build.py need it")
    return doc


def page_head(template: str, *, title: str, text: str, url: str, img: dict, alt: str, depth: int) -> str:
    """site/index.html with this page's title, description, canonical address and share image in <head>, and a <base>
    so that the page's relative paths reach the site root from `depth` folders down."""
    doc = swap(template, r"<title>.*?</title>", f"<title>{esc(title)}</title>")
    doc = swap(doc, r'<meta charset="utf-8">', f'<meta charset="utf-8">\n<base href="{"../" * depth}">')
    doc = swap(doc, r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(text)}">')
    doc = swap(doc, r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">')
    for key, value in {"og:url": url, "og:title": title, "og:description": text, "og:image": SITE_URL + img["src"],
                       "og:image:width": img["w"], "og:image:height": img["h"], "og:image:alt": alt,
                       "twitter:title": title, "twitter:description": text, "twitter:image": SITE_URL + img["src"]}.items():
        attr = "name" if key.startswith("twitter:") else "property"
        doc = swap(doc, rf'<meta {attr}="{key}" content="[^"]*">', f'<meta {attr}="{key}" content="{esc(value)}">')
    return doc


def entry_pages(items: list[dict], site: Path = SITE, head: dict | None = None) -> int:
    """One page per entry at site/<kind>/<slug>/index.html: index.html with that entry's own <head> (see page_head), its
    structured data (JSON-LD), and the entry view as static HTML: the left list of the section, the top block, the main
    column and the facts box (scripts/entry_page.py). app.js reads the slug from the path and renders the same view over it.
    A v1 `head` has no vocabulary: those pages keep a short summary in <noscript>."""
    template = (site / "index.html").read_text(encoding="utf-8")
    for kind in {i["kind"] for i in items} | set(PAGE_KINDS):
        shutil.rmtree(site / kind, ignore_errors=True)
    ctx = entry_page.Context(items, head, (site / "app.js").read_text(encoding="utf-8"), today=common.today()) if head and "vocabulary" in head else None
    for i in items:
        slug, name, kind = i["slug"], i["name"], i["kind"]
        text = clip(i["desc"] or i["tagline"] or "", 200) or "Colecție de instrumente civice, date deschise și proiecte de bună guvernare din România."
        img = i["img"] if i["img"] and i["img"]["kind"] != "logo" else DEFAULT_SHARE
        doc = page_head(template, title=f"{name} — CivTech România", text=text, url=f"{SITE_URL}{kind}/{slug}/", img=img, alt=name, depth=2)
        if ctx:
            view = entry_page.entry_view(i, ctx)
            doc = swap(doc, r'<script type="application/ld\+json">.*?</script>', entry_page.json_ld(i, ctx))
            doc = swap(doc, r'<main class="layout wrap" data-slot="list">', '<main class="layout wrap" data-slot="list" hidden>')
            doc = swap(doc, r'<main class="p-layout" data-slot="entry" hidden>.*?</main>',
                       f'<main class="p-layout" data-slot="entry"><aside class="p-toc" data-slot="toc" aria-label="Lista din secțiune">{view["toc"]}</aside>'
                       f'<div class="p-sheet" id="page" data-slot="page">{view["sheet"]}</div></main>')
            doc = swap(doc, r'<nav class="tabs" aria-label="Ce cauți" data-slot="tabs"></nav>', f'<nav class="tabs" aria-label="Ce cauți" data-slot="tabs">{view["tabs"]}</nav>')
            doc = swap(doc, r'<a class="skip" href="#results">Sari la rezultate</a>', '<a class="skip" href="#page">Sari la intrare</a>')
        # With a <base>, a bare "#fragment" would leave the page: point it at this page.
        doc = doc.replace('href="#', f'href="{kind}/{slug}/#')
        if not ctx:
            nojs = (f'<noscript><article class="nojs"><h1>{esc(name)}</h1>'
                    + (f"<p>{esc(i['tagline'])}</p>" if i["tagline"] else "")
                    + (f"<p>{esc(i['desc'])}</p>" if i["desc"] else "")
                    + (f'<p><a href="{esc(i["url"])}">{esc(i["domain"])}</a></p>' if i["url"] else "")
                    + '<p><a href="./">CivTech România</a></p></article></noscript>')
            doc = swap(doc, r'<a class="skip"', nojs + '\n<a class="skip"')
        out = site / kind / slug
        out.mkdir(parents=True)
        (out / "index.html").write_text(doc, encoding="utf-8")
    redirect_stubs(items, site)
    return len(items)


def redirect_stubs(items: list[dict], site: Path) -> int:
    """GitHub Pages has no server redirects. A moved entry keeps its old page at site/<old section>/<slug>/index.html: a
    canonical link and a refresh to the new address, and one visible link. Only the public slugs of MOVED that are no
    longer in their old section get a stub. Call it after the entry pages, which clear the folders."""
    n = 0
    for i in items:
        old = MOVED.get(i["slug"])
        if not old or i["kind"] == old:
            continue
        new = f"{SITE_URL}{i['kind']}/{i['slug']}/"  # the canonical address
        near = f"../../{i['kind']}/{i['slug']}/"  # the refresh and the link stay on the host that serves the stub (a preview too)
        out = site / old / i["slug"]
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(f"""<!doctype html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(i["name"])} — CivTech România</title>
<link rel="canonical" href="{esc(new)}">
<meta http-equiv="refresh" content="0; url={esc(near)}">
</head><body><p>Pagina s-a mutat: <a href="{esc(near)}">{esc(i["name"])}</a>.</p></body></html>
""", encoding="utf-8")
        n += 1
    return n


ARCHIVE_LEAD = {
    "proiect": "{n} proiecte civic tech din România, pe domenii.",
    "organizatie": "{n} organizații care fac civic tech, transparență și participare în România.",
    "resursa": "{n} resurse: liste, articole, ghiduri, campanii și cercetări.",
    "publicatie": "{n} analize, investigații și rapoarte cu conținut propriu.",
}


def archive_pages(items: list[dict], tax: dict, site: Path = SITE) -> int:
    """The v1 archives: projects grouped by domain, the others A-Z (see write_archives)."""
    domains = {d["key"]: d for d in tax["domenii"]}
    tips = {t["key"]: t["label"] for t in tax["tipuri"]}
    fels = {f["key"]: f["label"] for f in tax["fel"]}

    def meta(i: dict) -> str:
        kind_label = fels.get(i["fel"], "") if i["kind"] == "resursa" and i["fel"] != "resursa" else ""
        parts = [kind_label, *(tips.get(t, "") for t in i["tips"]), i["oras"] if i["acoperire"] == "local" else ""]
        return " · ".join(dict.fromkeys(p for p in parts if p))

    def groups(kind: str, mine: list[dict]) -> list[tuple[str, str, list[dict]]]:
        if kind == "proiect":
            return [(d["label"], d["hint"], [i for i in mine if i["domeniu"] == d["key"]]) for d in domains.values()]
        return [("", "", mine)]

    return write_archives(items, {k["key"]: k["label"] for k in tax["kinds"]}, groups, meta, site)


def write_archives(items: list[dict], kinds: dict[str, str], groups, meta, site: Path, leads: dict = ARCHIVE_LEAD, note: str = "") -> int:
    """One list of every entry of a kind at site/<kind>/index.html (/proiect/, /organizatie/, /resursa/, /publicatie/): plain HTML,
    readable without scripts, each entry linking to its own page. `groups(kind, items)` gives (title, hint, items)
    sections and `meta(item)` its small grey line. Call it after entry_pages(), which clears the folders."""
    template = (site / "index.html").read_text(encoding="utf-8")
    counts = {k: sum(1 for i in items if i["kind"] == k) for k in kinds}

    def entry(i: dict) -> str:
        meta_line = meta(i)
        gone = f' <span class="arch-gone">{esc(i["status"])}</span>' if i["status"] in ("arhivat", "offline") else ""
        icon = f'<img class="fav fav-name" src="{esc(i["icon"])}" alt="" width="24" height="24" loading="lazy">' if i["icon"] else ""
        blurb = clip(i["tagline"] or i["desc"], 160)
        return (f'<li class="arch-item"><a class="arch-name" href="{i["kind"]}/{esc(i["slug"])}/">{icon}{esc(i["name"])}</a>{gone}'
                + (f'<span class="arch-meta">{esc(meta_line)}</span>' if meta_line else "")
                + (f'<p class="arch-blurb">{esc(blurb)}</p>' if blurb else "") + "</li>")

    for kind, label in kinds.items():
        mine = [i for i in items if i["kind"] == kind]
        body = "".join((f'<section class="arch-group"><h2>{esc(g)} <span class="n">{len(rows)}</span></h2>' + (f'<p class="arch-hint">{esc(h)}</p>' if h else "") if g else "<section>")
                       + f'<ul class="arch-list">{"".join(entry(i) for i in rows)}</ul></section>' for g, h, rows in groups(kind, mine) if rows)
        lead = leads[kind].format(n=len(mine)) + (f" {note}" if note else "")
        nav = "".join(f'<a href="{k}/"{" aria-current=" + chr(34) + "page" + chr(34) if k == kind else ""}>{esc(name)} <span class="n">{counts[k]}</span></a>'
                      for k, name in kinds.items())
        doc = page_head(template, title=f"{label} — CivTech România", text=lead, url=f"{SITE_URL}{kind}/", img=DEFAULT_SHARE,
                        alt="CivTech România", depth=1)
        head = doc[:doc.index("<body>")]
        page = f"""{head}<body class="archive">
<header class="arch-hdr wrap">
  <a class="arch-brand" href="./">CivTech România</a>
  <nav class="arch-nav" aria-label="Arhive">{nav}</nav>
  <a class="btn btn-outline" href="./?k={kind}">Caută și filtrează</a>
</header>
<main class="wrap arch">
  <h1>{esc(label)}</h1>
  <p class="arch-lead">{esc(lead)} <a href="./?k={kind}">Lista interactivă</a> are căutare și filtre.</p>
  {body}
</main>
<footer class="footer wrap"><p class="mono small muted">actualizat: {esc(max((i["checked"] for i in items), default=""))} · <a href="./">civtech.gov2.ro</a> · <a href="feed.xml">RSS</a></p></footer>
</body>
</html>
"""
        (site / kind / "index.html").write_text(common.with_pinz(page), encoding="utf-8")
    return len(kinds)


def llms_txt(items: list[dict], tax: dict) -> str:
    """site/llms.txt of a v1 build: projects grouped by domain, resources by `fel`, organisations A-Z (see llms_doc)."""
    domains = tax["domenii"]
    fels = {f["key"]: f["label"] for f in tax["fel"] if f["kind"] == "resursa"} | {"resursa": "Liste și colecții"}
    projects = [i for i in items if i["kind"] == "proiect"]
    res = [i for i in items if i["kind"] == "resursa"]
    sections = [(f"Proiecte: {d['label']}", [i for i in projects if i["domeniu"] == d["key"]]) for d in domains]
    sections.append(("Organizații", [i for i in items if i["kind"] == "organizatie"]))
    sections += [(f"Resurse: {label}", [i for i in res if i["fel"] == key]) for key, label in fels.items()]
    sections.append(("Resurse: altele", [i for i in res if i["fel"] not in fels]))
    sources = (f"- [proiecte.csv]({REPO_URL}/blob/main/data/proiecte.csv): sursa editată de om pentru proiecte și resurse\n"
               f"- [orgs.csv]({REPO_URL}/blob/main/data/orgs.csv): sursa editată de om pentru organizații\n")
    return llms_doc(items, sections, sources)


def llms_doc(items: list[dict], sections: list[tuple[str, list[dict]]], sources: str, note: str = "") -> str:
    """site/llms.txt (format: llmstxt.org): what the site is, where the data is, and every entry as a Markdown link to
    its own page, in the given (title, items) sections (`items` is sorted)."""

    def line(i: dict) -> str:
        blurb = clip(i["tagline"] or i["desc"], 200).rstrip(".")
        gone = f" ({i['status']})" if i["status"] in ("arhivat", "offline") else ""
        text = ". ".join(t for t in (blurb, f"Site: {i['url']}" if i["url"] else "") if t)
        return f"- [{i['name']}]({SITE_URL}{i['kind']}/{i['slug']}/){gone}" + (f": {text}" if text else "")

    def section(title: str, rows: list[dict]) -> str:
        return f"## {title}\n\n" + "\n".join(line(i) for i in rows) + "\n" if rows else ""

    projects = [i for i in items if i["kind"] == "proiect"]
    orgs = [i for i in items if i["kind"] == "organizatie"]
    res = [i for i in items if i["kind"] == "resursa"]
    pubs = [i for i in items if i["kind"] == "publicatie"]
    checked = max((i["checked"] for i in items), default="")
    parts = [f"""# CivTech România

> Colecție curatoriată de proiecte civic tech, organizații și resurse din România: instrumente civice, date deschise
> și proiecte de bună guvernare. {len(projects)} proiecte, {len(orgs)} organizații, {len(res)} resurse{f", {len(pubs)} analize și investigații" if pubs else ""}.

Fiecare intrare are o pagină proprie la {SITE_URL}<tip>/<slug>/ (tip: proiect, organizatie, resursa, publicatie). Starea
(activ, offline, arhivat) vine dintr-o verificare automată a site-ului; ultima verificare: {checked}. Textele sunt în
limba română. Datele sunt reutilizabile conform EUPL v1.2.{note}

Agenții pot interoga catalogul prin serverul MCP Baby INA ({INA_MCP_URL}; unelte: find_projects, get_project,
get_variable, list_vocabulary). Explicația: {REPO_URL}/blob/main/docs/baby-ina/explicatie.md

## Date

- [data.json]({SITE_URL}data.json): toate intrările, cu taxonomia, linkurile, starea și scorul de relevanță
{sources}- [DATA-SCHEMA.md]({REPO_URL}/blob/main/docs/DATA-SCHEMA.md): coloanele fiecărui fișier
- [CONTRIBUTING.md]({REPO_URL}/blob/main/CONTRIBUTING.md): cum se propune un proiect
- [feed.xml]({SITE_URL}feed.xml): RSS cu cele mai noi proiecte
"""]
    parts += [section(title, rows) for title, rows in sections]
    return "\n".join(p for p in parts if p)


def observed(e: dict, p: dict, roles: list[dict], site: Path) -> dict:
    """The fields that come from the profile and links rather than from classification, shared by both schemas."""
    # A retired project's live URL shows something else now: ignore what the profiler saw there.
    retired = e["stare"] in ("arhivat", "offline")
    live = {} if retired else p
    desc, desc_src = pick_desc(e["descriere"], live)
    lk = links(e["linkuri"], live.get("social") or {}, roles, site)
    code_link = next((l for l in lk if l["role"] in CODE_ROLES), None)
    moved = live.get("status") == "mutat"
    final = live.get("final_url") or e["url"]
    status = status_of(e["stare"], p)
    act = last_activity(p)
    alive = status in ("activ", "necunoscut")
    return {
        "live": live, "desc": desc, "descSrc": desc_src, "links": [l for l in lk if l is not code_link],
        "url": final if moved else e["url"], "domain": domain_of(final if moved else e["url"]) if e["url"] else "",
        "movedFrom": domain_of(e["url"]) if moved else "",
        "code": code_link["url"] if code_link else (live.get("repos") or [""])[0], "repo": repo_stats(p),
        "status": status, "alive": alive, "img": live.get("image"),
        # Up, but no sign of an edit in three years.
        "stale": act[:4] if alive and act and (years_since(act) > 3 or p.get("repo_archived")) else "",
        "wayback": p.get("wayback") or (f"https://web.archive.org/web/{e['url']}" if e["url"] and status in ("offline", "arhivat") else ""),
    }


def items_v1(data_dir: Path, site: Path) -> tuple[list[dict], dict]:
    """The v1 items and the rest of data.json, from proiecte.csv, orgs.csv and taxonomy.json."""
    tax = json.loads((data_dir / "taxonomy.json").read_text())
    roles = tax["linkuri"]["roluri"]
    obs = observation_paths(data_dir)
    profile = site_profile(obs["profile"])
    features = reach_features(load_mentions(obs["mentions"]), read_csv(obs["labels"]) if obs["labels"].exists() else [])
    items = []
    entries = load_entries(data_dir)
    orgs = {e["slug"]: e for e in entries if e["kind"] == "organizatie"}
    rows = {"proiecte": 1, "orgs": 1}  # the Sheet's row of an entry: row 1 is the header, then the CSV order
    for n, e in enumerate(entries):
        p = profile.get(e["slug"], {})
        o = observed(e, p, roles, site)
        reach = features.get(e["slug"], NO_REACH)
        items.append({
            "id": n + 1,
            "slug": e["slug"],
            "kind": e["kind"],
            "row": next_row(rows, "orgs" if e["kind"] == "organizatie" else "proiecte"),
            "fel": e.get("fel", ""),
            "civictech": e.get("civictech") == "1",
            "name": e["nume"],
            "tagline": e["descriere_scurta"],
            "desc": o["desc"],
            "descSrc": o["descSrc"],
            "domeniu": e["domeniu"],
            "tips": split_tip(e.get("tip", "")),
            "acoperire": e["acoperire"] or "national",  # a missing value means national
            "oras": e["oras"],
            "keywords": keywords(e.get("cuvinte", ""), tax["cuvinte"]),
            "links": o["links"],
            "url": o["url"],
            "domain": o["domain"],
            "movedFrom": o["movedFrom"],
            "authors": authors(e.get("autor", ""), orgs),
            "code": o["code"],
            **({"repo": o["repo"]} if o["repo"] else {}),
            "contact": e.get("contact", ""),
            "status": o["status"],
            "httpStatus": o["live"].get("http_status"),
            "checked": (p.get("fetched_at") or "")[:10],
            "since": since(p)[0],
            "sinceSrc": since(p)[1],
            "updated": p.get("updated", ""),
            "updatedSrc": p.get("updated_src", ""),
            "stale": o["stale"],
            "score": score(e, p, o["alive"], o["desc"], o["img"], reach, bool(e.get("cuvinte"))),
            "reach": reach,
            "img": o["img"],
            "icon": o["live"].get("icon", ""),
            "wayback": o["wayback"],
        })
    items.sort(key=lambda x: re.sub(r"[^a-z0-9]", "", x["name"].lower()))
    head = {
        "taxonomy": {k: v for k, v in tax.items() if k != "cuvinte"},
        "site": {k: v for k, v in json.loads((data_dir / "site.json").read_text(encoding="utf-8")).items() if k != "_doc"},
    }
    return items, head


def subject_groups(pkg) -> list[dict]:
    """The top-level subjects, in the concept table's order."""
    return [c for c in pkg.concepts.values() if c["schema"] == "subiect" and not c["mai_larg"] and c["statut"] != "retras"]


def items_v2(root: Path, site: Path) -> tuple[list[dict], dict]:
    """The v2 items and the rest of data.json, from a taxonomy v2 root. Facets are concept and area IDs; the
    vocabulary block gives their labels. Private columns (notes, source rows, confidence, review) stay out."""
    from taxonomy_v2 import HIDDEN
    vocab = load_vocabulary(root)
    pkg = vocab["package"]
    roles = vocab["roles"]
    legacy_tax = json.loads(pkg.files.path("source/taxonomy.json").read_text(encoding="utf-8"))
    obs = observation_paths(root)
    profile = site_profile(obs["profile"])
    features = reach_features(load_mentions(obs["mentions"]), read_csv(obs["labels"]) if obs["labels"].exists() else [])
    # "Corectează în tabel" opens the entry's row in the Sheet. Until the Sheet has the v2 tab (tabs.intrari is null),
    # it opens the v1 tab, which still holds the entry's texts and links; the v1 row comes from data/, which the Sheet mirrors.
    site_cfg = {k: v for k, v in pkg.settings["site"].items() if k != "_doc"}
    v1_rows = None
    if site_cfg.get("tabs", {}).get("intrari") is None and (DATA / "site.json").exists():
        site_cfg["tabs"] = {**json.loads((DATA / "site.json").read_text(encoding="utf-8")).get("tabs", {}), **site_cfg.get("tabs", {})}
        v1_rows = {e["slug"]: {"tab": "orgs" if e["kind"] == "organizatie" else "proiecte", "row": e["row"]} for e in load_catalogue(DATA)}
    items = []
    catalogue = public_catalogue(root)  # a hidden entry (`clasificare_stare` `ascuns`) stays in the data and never reaches the site
    shown = {e["slug"] for e in catalogue}
    cards = cards_by_entry(root, pkg)  # the accepted data-set cards (docs/specs/data-set-card.md); an entry without one gets []
    for n, e in enumerate(catalogue):
        p = profile.get(e["slug"], {})
        o = observed(e, p, roles, site)
        reach = features.get(e["slug"], NO_REACH)
        legacy = e["legacy"]
        items.append({
            "id": n + 1,
            "slug": e["slug"],
            "kind": e["kind"],
            "entityType": e["entity_type"],
            "row": e["row"],
            "sheet": {"tab": "intrari", "row": e["row"]} if v1_rows is None else v1_rows.get(e["slug"]),
            "civictech": e["civictech"] == "1",
            "name": e["nume"],
            "tagline": e["descriere_scurta"],
            "desc": o["desc"],
            "descSrc": o["descSrc"],
            "primarySubject": e["primary_subject"],
            "subjects": e["subjects"],
            "topics": e["topics"],
            "purposes": e["purposes"],
            "capabilities": e["capabilities"],
            "formats": e["formats"],
            "technologies": e["technologies"],
            "institutions": e["institutions"],
            "organisationTypes": e["organisation_types"],
            "maturity": e["maturity"],
            "coverageLevel": e["coverage_level"],
            "dataDetail": e["data_detail"],
            "dataDetailEvidence": e["data_detail_evidence"],
            "dataRelation": e["data_relation"],
            "areas": e["areas"],
            "dataSources": [{"name": a["name"], "evidence": a["evidence"]} for a in e["data_sources"]],
            "datasets": cards.get(e["slug"], []),
            # Unresolved roles stay neutral: `role` is the predicate, `accepted` says whether an editor confirmed it.
            "attributions": [{"name": a["name"], "org": a["slug"] if a["slug"] in shown else "", "role": a["predicate"],
                              "accepted": a["state"] == "acceptat"} for a in e["attributions"]],
            "links": o["links"],
            "url": o["url"],
            "domain": o["domain"],
            "movedFrom": o["movedFrom"],
            "code": o["code"],
            **({"repo": o["repo"]} if o["repo"] else {}),
            "contact": e["contact"],
            "status": o["status"],
            "httpStatus": o["live"].get("http_status"),
            "checked": (p.get("fetched_at") or "")[:10],
            "since": since(p)[0],
            "sinceSrc": since(p)[1],
            "updated": p.get("updated", ""),
            "updatedSrc": p.get("updated_src", ""),
            "stale": o["stale"],
            "score": score(e, p, o["alive"], o["desc"], o["img"], reach, bool(e["primary_subject"])),
            "reach": reach,
            "img": o["img"],
            "icon": o["live"].get("icon", ""),
            "wayback": o["wayback"],
            # The original v1 classification, only to interpret old bookmarks (?d=, ?t=, ?kw=, ?c=) with their v1 meaning.
            "legacy": {"domeniu": legacy.get("domeniu", ""), "tips": split_tip(legacy.get("tip", "")),
                       "keywords": keywords(legacy.get("cuvinte", ""), legacy_tax["cuvinte"]), "fel": legacy.get("fel", ""),
                       "acoperire": legacy.get("acoperire", "") or "national", "oras": legacy.get("oras", "")} if legacy else {},
        })
    items.sort(key=lambda x: re.sub(r"[^a-z0-9]", "", x["name"].lower()))

    # Only the concepts and areas that some entry uses, plus their broader concepts: unused choices stay hidden.
    used = {c for i in items for f in ("subjects", "topics", "purposes", "capabilities", "formats", "technologies", "institutions",
                                        "organisationTypes") for c in i[f]} | {i["maturity"] for i in items if i["maturity"]}
    used |= {a for c in list(used) for a in pkg.ancestors(c)}
    areas = {a for i in items for a in i["areas"]}
    todo = list(areas)
    while todo:
        parent = pkg.areas[todo.pop()]["parinte"]
        for a in filter(None, parent.split("|")):
            if a not in areas:
                areas.add(a)
                todo.append(a)
    code_list = lambda lst: [{"key": k, "label": r["eticheta_ro"], "labelEn": r["eticheta_en"]}
                             for k, r in pkg.codes.get(lst, {}).items() if r["statut"] != "retras"]
    head = {
        "schemaVersion": pkg.version,
        # Proposed classifications reach the page only in an --allow-draft preview, which says so.
        "draft": any(e["clasificare_stare"] not in ("acceptat", HIDDEN) for e in pkg.entries.values()),
        "vocabulary": {
            "schemes": code_list("concept_schema"),
            "concepts": [{"id": c["id"], "scheme": c["schema"], "label": c["eticheta_ro"], "labelEn": c["eticheta_en"],
                          "alt": [a for a in c["alternative_ro"].split("|") if a], "def": c["definitie_ro"],
                          "broader": [b for b in c["mai_larg"].split("|") if b]} for c in pkg.concepts.values() if c["id"] in used],
            "subjectOrder": [c["id"] for c in subject_groups(pkg)],
            "areas": [{"id": a["id"], "label": a["eticheta_ro"], "type": a["tip"], "parent": a["parinte"]}
                      for a in pkg.areas.values() if a["id"] in areas],
            "kinds": [{"key": s["key"], "label": s["label"]} for s in pkg.sections()],
            "entityTypes": code_list("tip_entitate"),
            "coverage": code_list("nivel_acoperire"),
            "predicates": code_list("relatie_predicat"),
            "dataRelations": code_list("relatie_date"),
            "dataGroups": [{"key": g["key"], "label": g["label"], "codes": list(g["codes"])} for g in DATA_GROUPS],
        },
        "legacyTaxonomy": {k: legacy_tax[k] for k in ("domenii", "tipuri", "fel", "acoperire")},
        "site": site_cfg,
    }
    return items, head


ARCHIVE_LEAD_V2 = {**ARCHIVE_LEAD, "proiect": "{n} proiecte civic tech din România, pe subiecte."}
# The "classifications are proposals" note in the archives and llms.txt; hidden for now. site/app.js has its own switch.
DRAFT_NOTE = False
NO_SUBJECT = ("Fără subiect stabilit", "clasificare incompletă: sursele nu stabilesc subiectul")


def pages_v2(items: list[dict], head: dict, site: Path) -> tuple[str, int]:
    """llms.txt and the archives of a v2 build: projects grouped by primary subject (each entry once), the other
    kinds A-Z; the grey line names the entity type, a format, the local areas and the other subjects."""
    v = head["vocabulary"]
    label = {c["id"]: c["label"] for c in v["concepts"]} | {a["id"]: a["label"] for a in v["areas"]}
    ent = {t["key"]: t["label"] for t in v["entityTypes"]}
    order = v["subjectOrder"]

    def hint(rows: list[dict]) -> str:
        # The group's most frequent topics, in the style of the v1 domain hints ("buget, achiziții, ...").
        top = Counter(t for i in rows for t in i["topics"]).most_common(4)
        return ", ".join(l[0].lower() + l[1:] if l[1:2].islower() else l for l in (label[t] for t, _ in top))
    by_subject = lambda rows: [(label[s], hint([i for i in rows if i["primarySubject"] == s]), [i for i in rows if i["primarySubject"] == s]) for s in order] + [
        (NO_SUBJECT[0], NO_SUBJECT[1], [i for i in rows if not i["primarySubject"]])]

    def meta(i: dict) -> str:
        kind_label = ent[i["entityType"]] if i["entityType"] not in (i["kind"], "organizatie") else ""
        local = [label[a] for a in i["areas"] if a.split(":")[0] in ("localitate", "judet")]
        others = [label[s] for s in i["subjects"] if s != i["primarySubject"]]
        parts = [kind_label, *(label[f] for f in i["formats"][:1]), *local, f"și: {', '.join(others)}" if others else ""]
        return " · ".join(dict.fromkeys(p for p in parts if p))

    def groups(kind: str, mine: list[dict]):
        return [(t, h, rows) for t, h, rows in by_subject(mine)] if kind == "proiect" else [("", "", mine)]

    note = "Previzualizare: clasificările sunt propuneri, încă neacceptate." if head["draft"] and DRAFT_NOTE else ""
    archives = write_archives(items, {k["key"]: k["label"] for k in v["kinds"]}, groups, meta, site, ARCHIVE_LEAD_V2, note)
    projects = [i for i in items if i["kind"] == "proiect"]
    res = [i for i in items if i["kind"] == "resursa"]
    sections = [(f"Proiecte: {t}", rows) for t, _, rows in by_subject(projects)]
    sections.append(("Organizații", [i for i in items if i["kind"] == "organizatie"]))
    sections += [(f"Resurse: {t['label']}", [i for i in res if i["entityType"] == t["key"]]) for t in v["entityTypes"]]
    sections.append((next((k["label"] for k in v["kinds"] if k["key"] == "publicatie"), "Publicații"), [i for i in items if i["kind"] == "publicatie"]))
    sources = f"- [intrari.csv]({REPO_URL}/blob/main/data/taxonomy-v2/intrari.csv): tabelul editat de om (propunere v2)\n"
    return llms_doc(items, sections, sources, f" {note}" if note else ""), archives


def prepare_site(site: Path):
    """Copy the template, assets and images of site/ into a separate output folder,
    so that the build there never changes site/. Refuse a folder that holds something other than a site."""
    if site.exists() and any(site.iterdir()) and not (site / "index.html").exists():
        raise SystemExit(f"{site} is not empty and has no index.html; choose a new or a previous output folder")
    if site.is_relative_to(ROOT):
        raise SystemExit(f"{site}: write a separate build outside the repository")
    site.mkdir(parents=True, exist_ok=True)
    for src in SITE.iterdir():
        if src.name in GENERATED:
            continue
        if src.is_dir():
            shutil.copytree(src, site / src.name, dirs_exist_ok=True)
        else:
            shutil.copy2(src, site / src.name)


def main():
    try:
        _main()
    finally:
        common.set_reference_date(None)  # the reference date belongs to one build


def _main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-dir", type=Path, default=PUBLIC_ROOT, help="data root (default: the public root, PUBLIC_ROOT in common.py)")
    parser.add_argument("--site-dir", type=Path, default=SITE, help="output folder (default: site/, for the public root only)")
    parser.add_argument("--allow-draft", action="store_true", help="v2 preview: allow proposed classifications (never for site/)")
    parser.add_argument("--with-inventory", action="store_true", help="include the data inventories: /date/, /date/lista/ and inventar/*.json (v2 roots only)")
    parser.add_argument("--with-structure", action="store_true", help="include site structure, entity lookup and the data inventory (v2 roots only)")
    parser.add_argument("--with-ina", action="store_true", help="include the Baby INA index, site/ina/index.json (v2 roots only; needs --with-inventory)")
    parser.add_argument("--reference-date", type=date.fromisoformat, help="YYYY-MM-DD: the date that status, score and age use, for the site and the INA index (default: today)")
    parser.add_argument("--structure-store", type=Path, help="read an existing structure store instead of replaying tracked recipes")
    args = parser.parse_args()
    data_dir, site = args.data_dir.resolve(), args.site_dir.resolve()
    schema, public = data_schema(data_dir), PUBLIC_ROOT.resolve()
    v2 = schema == "v2"
    if args.structure_store and not args.with_structure:
        parser.error("--structure-store needs --with-structure")
    if args.with_structure and not v2:
        parser.error("--with-structure needs a v2 root")
    if args.structure_store and site == SITE:
        parser.error("--structure-store needs a separate --site-dir; public builds replay tracked recipes")
    if args.with_structure:
        args.with_inventory = True
    if args.with_inventory and not v2:
        parser.error("--with-inventory needs a v2 root")
    if args.with_ina and not args.with_inventory:
        parser.error("--with-ina needs --with-inventory (the index reads the inventory projections)")
    now = datetime.now(timezone.utc)  # the one clock reading of a build: `generated` of the site and of the INA index, and the default reference date
    common.set_reference_date(args.reference_date or now.date())
    if site == SITE and data_dir != public and "v2" in (schema, data_schema(public)):
        # site/ belongs to the public root's schema: another v2 root, or a v1 root once the public root is v2, never writes it.
        raise SystemExit(f"{data_dir} is not the public root ({public}): a build from it writes to a separate --site-dir, and site/ stays the public site")
    if v2:
        import taxonomy_v2
        if site == SITE and args.allow_draft:
            raise SystemExit("--allow-draft cannot write the public site: site/ takes accepted classifications only (use a separate --site-dir for a preview)")
        errors, _ = taxonomy_v2.check(data_dir, publication=not args.allow_draft)
        if errors:
            print("\n".join(errors[:20]), file=sys.stderr)
            hint = "" if args.allow_draft else " (a preview of proposed classifications needs --allow-draft)"
            raise SystemExit(f"{len(errors)} errors in {data_dir}{hint}")
    elif args.allow_draft:
        parser.error("--allow-draft applies to a v2 data root")
    if site != SITE:
        prepare_site(site)
    items, head = (items_v2 if v2 else items_v1)(data_dir, site)
    projections = {}
    if args.with_inventory:
        from inventory_site import publish_preview, publish_finder
        projections = publish_preview(items, data_dir, site)
        publish_finder(items, data_dir, site, projections, head.get('vocabulary'), entity_lookup=args.with_structure)
        head["inventoryPreview"] = True
    else:
        for name in ("date", "inventar"):
            shutil.rmtree(site / name, ignore_errors=True)
    if args.with_structure:
        from structure_site import publish_preview as publish_structure
        publish_structure(items, site, args.structure_store)
        head["structurePreview"] = True
    else:
        shutil.rmtree(site / "entitati", ignore_errors=True)
    if args.with_ina:
        import ina_index
        ina = ina_index.publish(items, data_dir, site, projections, now.date().isoformat())
    else:
        shutil.rmtree(site / "ina", ignore_errors=True)
    checked = sorted({i["checked"] for i in items if i["checked"]})
    out = {"generated": now.isoformat(timespec="seconds"), "checked": checked[-1] if checked else ""}
    if v2:
        out = {"schemaVersion": head.pop("schemaVersion"), **out}
    out |= {**head, "items": items}
    (site / "data.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    by = {}
    for i in items:
        by[i["status"]] = by.get(i["status"], 0) + 1
    added = added_dates()  # one `git log` for the feed and the summary
    (site / "feed.xml").write_text(feed(items, now, out.get("vocabulary"), added))
    if v2:  # the summary reads the v2 vocabulary
        (site / "summary.json").write_text(json.dumps(summary(items, out["vocabulary"], added, now, out["checked"],
                                                              common.read_providers(common.providers_path(data_dir))), ensure_ascii=False, separators=(",", ":")))
    stamp_assets(site)
    if v2:
        pages = entry_pages(items, site, out)
        llms, archives = pages_v2(items, out, site)
    else:
        llms = llms_txt(items, head["taxonomy"])
        pages = entry_pages(items, site)
        archives = archive_pages(items, head["taxonomy"], site)
    (site / "llms.txt").write_text(llms, encoding="utf-8")
    (site / "sitemap.xml").write_text(sitemap(items, site), encoding="utf-8")
    where = site.relative_to(ROOT) if site.is_relative_to(ROOT) else site
    obs = observation_paths(data_dir)
    coverage = label_coverage(load_mentions(obs["mentions"]), read_csv(obs["labels"]) if obs["labels"].exists() else [])
    print(f"wrote {len(items)} entries to {where}/data.json  {by}; {where}/feed.xml; {where}/llms.txt; {where}/sitemap.xml; {pages} entry pages and "
          f"{archives} archives in {where}/{{{','.join(PAGE_KINDS)}}}/" + (f"  [{out['schemaVersion']}{', draft' if out['draft'] else ''}]" if v2 else "")
          + f"; {coverage_line(coverage)}")
    if args.with_ina:
        print(f"wrote {len(ina['entries'])} entries to {where}/{ina_index.INDEX_PATH}  [generation {ina['generation']}, generated {ina['generated']}]")


if __name__ == "__main__":
    main()
