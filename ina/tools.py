"""The Baby INA tool layer (docs/specs/baby-ina.md, sections 5.4, 5.5, 6.1 and 6.2). Standard library only.

Use:

    index = load_index("site/ina/index.json")          # read and check; raises InvalidIndex
    catalogue = prepare(index, Settings())              # fold text, BM25 statistics, phrase table
    envelope = catalogue.call_tool("find_projects", {"question": "...", "lang": "ro"})

A `Catalogue` never changes after `prepare`: one call uses one generation. The adapter swaps the object on a refresh.
The layer opens no socket and reads no file except the index path that the caller gives to `load_index`.
It names no project: every behaviour comes from the data of the index.

`Settings` holds every tunable of the retrieval with the start values of the spec (or an untuned start value, marked below).
`Catalogue.rank` returns the full ranking (scores, matched phrases, terms) for the evaluation; the tools use the same function.
"""
import hashlib
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from pathlib import Path

try:
    from . import messages as M
except ImportError:  # run as plain modules from the folder `ina/`
    import messages as M

INDEX_CONTRACT = "baby-ina-index/1"
CONTRACT = "baby-ina/1"
MAX_ARGUMENT_BYTES = 4 * 1024
MAX_QUESTION_CHARS = 500
MAX_RESULT_BYTES = 32 * 1024
MAX_RECOVERY = 3
LANGS = ("ro", "en")
KINDS = ("proiect", "organizatie", "resursa", "publicatie")
ACCESS_KINDS = ("web", "fisier", "api", "api-cheie", "la-cerere", "mcp")
VOCABULARY_KINDS = ("topics", "variables", "providers", "access", "counties")
FACETS = ("subjects", "topics", "purposes", "capabilities", "formats", "technologies", "institutions")
SUBJECT_FACETS = ("subjects", "topics")  # the facets that `refine` offers as topic filters and that the field `topics` holds
NOT_LIVE = ("arhivat", "offline")
PLACE_DETAILS = ("judete", "localitati", "judete-localitati")  # `dataDetail` codes: county or locality level
PLACE_VARIABLES = ("judet", "localitate", "uat")  # variable groups of spec 5.5
COUNTY_WORDS = ("judet", "judetul", "judetului", "jud", "county")  # a word before a county name goes with the name
WHY_WORDS = 3
REFINE_LIMITS = {"topic": 5, "provider": 5, "access": 3}

FIELDS = ("name", "tagline", "topics", "questions", "providers", "variables", "datasets", "description", "keywords", "facets")
DEFAULT_WEIGHTS = {  # spec 5.4 for the first nine; `facets` (purposes, capabilities, formats, technologies, institutions) is an untuned start value
    "name": 3.0, "tagline": 2.5, "topics": 2.5, "questions": 2.5, "providers": 2.0, "variables": 2.0, "datasets": 2.0,
    "description": 1.0, "keywords": 0.5, "facets": 1.0}
# The fields that are evidence of what an entry offers: the curated facts (name, tagline, labels of its topics and facets, providers, variable groups and
# their field names, data-set cards, example questions). A word that only the description or the inventory keywords hold is a mention, not evidence.
EVIDENCE_FIELDS = ("name", "tagline", "topics", "questions", "providers", "variables", "datasets", "facets")
INFLECTIONS = ("exact", "prefix5", "suffix")
PHRASE_MATCHES = ("hybrid", "stem", "exact")

STOP_WORDS = frozenset("""
a al ale am ar are as asta au aceasta acest acesta aceste acum ai ati ca cand care cat cate cati ce cei cel cele cine cu cum da de deci din dintre
doar dupa e este esti eu exista fata fi fie fiecare fost gasesc gaseste i ia il imi in intre l la le lui m ma mai mea mei mele meu mi mie n ne ni noi
nu o or ori pe pentru poate poti prin s sa sau se si sub sunt t te tu un una unde unei unor unui va vi voi vor vrea vreau
afla aflu avea fac face faci mine pot putea putem stiu trebuie vad vedea vede
the an of on for to is are was were who what which where when how do does did me my we can there any with and or by from about find get want show
i this that these those in at be been has have could would should need see know some not if
""".split())
SUFFIXES = tuple(sorted(("urilor", "atilor", "ilor", "elor", "ului", "iile", "ile", "ele", "uri", "lor", "ul", "ei", "ii", "ea", "le", "a", "e", "i", "u"),
                        key=len, reverse=True))
MIN_STEM = 4

ENTRY_KEYS = ("slug", "kind", "name", "tagline", "description", "url", "page", "status", "since", "updated", "score", "checked", "descSrc", *FACETS,
              "coverageLevel", "areas", "dataDetail", "dataRelation", "providers", "datasets", "variables", "access", "questions", "keywords")
LIST_KEYS = (*FACETS, "areas", "providers", "datasets", "variables", "access", "questions")
VOCABULARY_KEYS = ("topics", "variables", "providers", "accessKinds", "counties")
RECORD_KEYS = {"topics": ("id", "labelRo", "labelEn", "aliases", "broader", "entries"), "variables": ("id", "label", "aliases", "entries"),
               "providers": ("id", "name", "short", "aliases", "entries"), "accessKinds": ("code", "labelRo", "labelEn", "entries"),
               "counties": ("code", "name")}


class InvalidIndex(ValueError):
    """The index does not follow the contract `baby-ina-index/1`."""


# --- Text -----------------------------------------------------------------------------------------------------------------------------

def fold(text) -> str:
    """The text folding of the spec (5.4): lower case, no diacritics (NFKD), punctuation as spaces, spaces collapsed."""
    decomposed = unicodedata.normalize("NFKD", (text or "").lower())
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", " ", plain).strip()


def serialize(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def generation_of(index: dict) -> str:
    """The first 12 hex digits of the SHA-256 of the index without `generated` and `generation` (spec 5.1)."""
    body = {k: v for k, v in index.items() if k not in ("generated", "generation")}
    return hashlib.sha256(serialize(body).encode("utf-8")).hexdigest()[:12]


def compact_size(obj) -> int:
    """UTF-8 bytes of the compact JSON text of an object: the size that the limits count."""
    return len(json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def stem_exact(token: str) -> str:
    return token


def stem_prefix5(token: str) -> str:
    return token[:5]


def stem_suffix(token: str) -> str:
    """A light Romanian suffix folding: the longest listed ending goes when at least four letters stay."""
    for suffix in SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= MIN_STEM:
            return token[: -len(suffix)]
    return token


STEMMERS = {"exact": stem_exact, "prefix5": stem_prefix5, "suffix": stem_suffix}


# --- Settings -------------------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Settings:
    """Every tunable of the retrieval. Pass it to `prepare`; vary it with `with_(**changes)` (a partial `weights` dict merges).

    Frozen after the measurement of 2026-12-04 (build brief, part D; index generation 02e9234302f4, reference date 2026-12-04; the numbers are in the
    part-D report of the build and reproducible with `python3 ina/eval/run.py --index <index> --set key=value`):
    - `inflection` `prefix5`: the best of the three variants on baseline A (answer 41/41; `suffix` 39/41; `exact` 37/41).
    - `evidence_min` 2 with `evidence_fields` = the curated fields: the only change from the start values. It brings the `none` questions from 1/4 to 4/4
      and the pilot abstentions from 0/2 to 2/2, and loses 2 answer routes (39/41); 0 switches it off (pure lexical matching).
    - The weights, bonuses, floors, `k1` and `b` keep the start values of the spec: every combination of a joint grid around them gives the same counts.
      `bonus_question` 4.0 is not measured (baseline A has no accepted example question). `many_matches` 10 is not measured."""
    inflection: str = "prefix5"
    phrase_match: str = "hybrid"  # reviewed phrases: `hybrid` one word exact, two or more words on stems; `stem` all on stems; `exact` all exact
    weights: dict = field(default_factory=lambda: dict(DEFAULT_WEIGHTS))
    bonus_topic: float = 2.0
    bonus_variable: float = 2.0
    bonus_provider: float = 2.0
    bonus_question: float = 4.0
    bonus_place: float = 1.0
    floor_abs: float = 3.0
    floor_rel: float = 0.3
    k1: float = 1.2
    b: float = 0.75
    many_matches: int = 10
    evidence_min: int = 2
    evidence_fields: tuple = EVIDENCE_FIELDS

    def __post_init__(self):
        if self.inflection not in INFLECTIONS:
            raise ValueError(f"inflection must be one of {INFLECTIONS}")
        if self.phrase_match not in PHRASE_MATCHES:
            raise ValueError(f"phrase_match must be one of {PHRASE_MATCHES}")
        unknown = set(self.weights) - set(FIELDS)
        if unknown:
            raise ValueError(f"unknown field weights: {sorted(unknown)}")
        weights = {**DEFAULT_WEIGHTS, **self.weights}
        object.__setattr__(self, "weights", weights)
        for name in ("bonus_topic", "bonus_variable", "bonus_provider", "bonus_question", "bonus_place", "floor_abs", "floor_rel", "k1"):
            if not isinstance(getattr(self, name), (int, float)) or getattr(self, name) < 0:
                raise ValueError(f"{name} must be a number of at least 0")
        if not 0 <= self.b <= 1:
            raise ValueError("b must be between 0 and 1")
        if any(not isinstance(w, (int, float)) or w < 0 for w in weights.values()):
            raise ValueError("a field weight must be a number of at least 0")
        if not isinstance(self.many_matches, int) or self.many_matches < 1:
            raise ValueError("many_matches must be an integer of at least 1")
        if not isinstance(self.evidence_min, int) or isinstance(self.evidence_min, bool) or self.evidence_min < 0:
            raise ValueError("evidence_min must be an integer of at least 0 (0 switches the evidence rule off)")
        fields = tuple(self.evidence_fields)
        if not fields or set(fields) - set(FIELDS):
            raise ValueError(f"evidence_fields must be a nonempty subset of {FIELDS}")
        object.__setattr__(self, "evidence_fields", fields)

    def with_(self, **changes) -> "Settings":
        if "weights" in changes:
            changes["weights"] = {**self.weights, **changes["weights"]}
        return replace(self, **changes)

    def as_dict(self) -> dict:
        return {**self.__dict__, "weights": dict(self.weights)}


# --- Loading and checking an index ----------------------------------------------------------------------------------------------------

def validate_index(index) -> dict:
    """Return the index when it follows `baby-ina-index/1`; raise `InvalidIndex` with a short reason otherwise.
    It checks the contract name, the required keys and list types of the entries and of the vocabulary, the unique slugs and the `generation`."""
    if not isinstance(index, dict):
        raise InvalidIndex("the index is not a JSON object")
    if index.get("contract") != INDEX_CONTRACT:
        raise InvalidIndex(f"contract is {index.get('contract')!r}; expected {INDEX_CONTRACT!r}")
    for key in ("generation", "generated", "checked", "catalogue", "licence", "entries", "vocabulary"):
        if key not in index:
            raise InvalidIndex(f"missing key {key!r}")
    if not isinstance(index["entries"], list) or not index["entries"]:
        raise InvalidIndex("entries must be a nonempty list")
    if not isinstance(index["licence"], dict) or not isinstance(index["vocabulary"], dict):
        raise InvalidIndex("licence and vocabulary must be objects")
    slugs = set()
    for position, e in enumerate(index["entries"]):
        if not isinstance(e, dict):
            raise InvalidIndex(f"entry {position} is not an object")
        missing = [k for k in ENTRY_KEYS if k not in e]
        if missing:
            raise InvalidIndex(f"entry {e.get('slug', position)!r} lacks {missing}")
        if e["kind"] not in KINDS:
            raise InvalidIndex(f"entry {e['slug']!r} has the kind {e['kind']!r}")
        if e["slug"] in slugs or not e["slug"]:
            raise InvalidIndex(f"slug {e['slug']!r} is empty or repeated")
        slugs.add(e["slug"])
        bad = [k for k in LIST_KEYS if not isinstance(e[k], list)]
        if bad:
            raise InvalidIndex(f"entry {e['slug']!r}: {bad} must be lists")
        for a in e["access"]:
            if not isinstance(a, dict) or any(k not in a for k in ("kind", "url", "automatedAccess")):
                raise InvalidIndex(f"entry {e['slug']!r}: an access item lacks kind, url or automatedAccess")
    vocabulary = index["vocabulary"]
    for key in VOCABULARY_KEYS:
        if not isinstance(vocabulary.get(key), list):
            raise InvalidIndex(f"vocabulary.{key} must be a list")
        for record in vocabulary[key]:
            if not isinstance(record, dict) or any(k not in record for k in RECORD_KEYS[key]):
                raise InvalidIndex(f"vocabulary.{key} has a record without {RECORD_KEYS[key]}")
    if generation_of(index) != index["generation"]:
        raise InvalidIndex("the generation does not match the content")
    return index


def load_index(path) -> dict:
    """Read an index file (UTF-8 JSON) and check it. The only file this layer reads."""
    try:
        index = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise InvalidIndex(f"cannot read the index: {error}") from error
    return validate_index(index)


# --- Arguments and tool specs ---------------------------------------------------------------------------------------------------------

def _string(max_length, description):
    return {"type": "string", "maxLength": max_length, "description": description}


LANG_SCHEMA = {"type": "string", "enum": list(LANGS), "default": "ro", "description": "Language of the messages: `ro` (default) or `en`."}
ANNOTATIONS = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}

TOOL_SPECS = (
    {"name": "find_projects", "title": "Find projects",
     "description": ("Find the catalogue entries that can answer a question, with the reason for each match, the way to reach the data and the status of the entry. "
                     "Pass the full question in the person's own words (Romanian or English). A filter narrows the entries; a question is optional when a filter is present. "
                     "The tool names projects; it does not answer the question. A place named in the question (a county) is reported in `constraints` with `verified: false`: "
                     "the catalogue does not record which counties an entry covers. `no_match` means that no entry gives a reliable route; report that limit."),
     "inputSchema": {"type": "object", "additionalProperties": False, "properties": {
         "question": _string(MAX_QUESTION_CHARS, "The question, in plain Romanian or English. At most 500 characters."),
         "topic": _string(100, "One topic id from `list_vocabulary` (kind `topics`)."),
         "variable": _string(100, "One variable group id from `list_vocabulary` (kind `variables`)."),
         "provider": _string(100, "One provider id from `list_vocabulary` (kind `providers`)."),
         "access": {"type": "string", "enum": list(ACCESS_KINDS), "description": "Only entries with an access item of this kind."},
         "kind": {"type": "string", "enum": list(KINDS), "description": "Only entries of this section."},
         "live_only": {"type": "boolean", "default": False, "description": "True removes archived and offline entries."},
         "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5, "description": "How many results to return (1 to 20)."},
         "lang": LANG_SCHEMA}}},
    {"name": "get_project", "title": "Get one project",
     "description": ("Return one catalogue entry in full: description, status, providers, data-set cards, variables with their field names, and the access recipe "
                     "(page, file, API or MCP server, and whether automated access is allowed). An access item with `automatedAccess: interzis` must not be requested "
                     "by a tool: give the person the page address."),
     "inputSchema": {"type": "object", "additionalProperties": False, "required": ["slug"], "properties": {
         "slug": _string(200, "The slug of an entry, from `find_projects`."), "lang": LANG_SCHEMA}}},
    {"name": "get_variable", "title": "Get one variable group",
     "description": "Return one variable group (for example a kind of identifier or a place level): its definition, its ambiguities, and the entries that publish it with the real field names.",
     "inputSchema": {"type": "object", "additionalProperties": False, "required": ["id"], "properties": {
         "id": _string(100, "A variable group id from `list_vocabulary` (kind `variables`)."), "lang": LANG_SCHEMA}}},
    {"name": "list_vocabulary", "title": "List filter values",
     "description": "List the valid values of a filter of `find_projects`: topics, variables, providers, access kinds or counties, each with the number of entries.",
     "inputSchema": {"type": "object", "additionalProperties": False, "required": ["kind"], "properties": {
         "kind": {"type": "string", "enum": list(VOCABULARY_KINDS), "description": "Which list to return."}, "lang": LANG_SCHEMA}}},
)
SCHEMAS = {spec["name"]: spec["inputSchema"] for spec in TOOL_SPECS}
TYPES = {"string": str, "integer": int, "boolean": bool}


def tool_specs() -> list[dict]:
    """The four tool specs for an adapter: name, title, description, JSON input schema and annotations. A fresh copy on each call."""
    return [{**json.loads(json.dumps(spec)), "annotations": {"title": spec["title"], **ANNOTATIONS}} for spec in TOOL_SPECS]


def argument_problems(schema: dict, arguments) -> list[tuple[str, dict]]:
    """[(message key, values)] of every way that `arguments` breaks `schema` (type, unknown key, required, enum, range, length). An empty list means valid."""
    if not isinstance(arguments, dict):
        return [("invalid.not_object", {})]
    properties, found = schema["properties"], []
    for name in schema.get("required", []):
        if name not in arguments:
            found.append(("invalid.missing", {"name": name}))
    for name, value in arguments.items():
        spec = properties.get(name)
        if spec is None:
            found.append(("invalid.unknown_argument", {"name": name}))
            continue
        kind = TYPES[spec["type"]]
        if not isinstance(value, kind) or (kind is int and isinstance(value, bool)):
            found.append(("invalid.type", {"name": name, "type": spec["type"]}))
        elif "enum" in spec and value not in spec["enum"]:
            found.append(("invalid.enum", {"name": name, "values": ", ".join(spec["enum"])}))
        elif "minimum" in spec and not spec["minimum"] <= value <= spec["maximum"]:
            found.append(("invalid.range", {"name": name, "min": spec["minimum"], "max": spec["maximum"]}))
        elif "maxLength" in spec and len(value) > spec["maxLength"]:
            found.append(("invalid.too_long", {"name": name, "max": spec["maxLength"]}))
    return found


def tool_call(tool: str, **arguments) -> dict:
    return {"tool": tool, "arguments": arguments}


def check_recovery(items: list[dict]) -> list[dict]:
    """The recovery items that stay (spec 6.1): a `tool_call` whose tool is unknown or whose arguments break the schema of that tool is dropped; a `narrow` or
    `retry` item loses any tool; at most 3 items stay. Each item: {kind, message, tool, arguments}."""
    kept = []
    for item in items:
        kind = item.get("kind")
        if kind == "tool_call":
            schema = SCHEMAS.get(item.get("tool"))
            if schema is None or not isinstance(item.get("arguments"), dict) or argument_problems(schema, item["arguments"]):
                continue
            args = item["arguments"]
            if item["tool"] == "find_projects" and not (fold(args.get("question")) or any(args.get(k) for k in ("topic", "variable", "provider", "access", "kind", "live_only"))):
                continue  # a find call with no question and no filter is invalid input
            kept.append({"kind": kind, "message": item["message"], "tool": item["tool"], "arguments": item["arguments"]})
        elif kind in ("narrow", "retry"):
            kept.append({"kind": kind, "message": item["message"], "tool": None, "arguments": None})
    return kept[:MAX_RECOVERY]


# --- The prepared catalogue -----------------------------------------------------------------------------------------------------------

class Outcome:
    """What a tool returns: the pieces of an envelope (the status, the reason, the message, the data, the warnings and the recovery items)."""

    def __init__(self, reason, message, recovery=(), warnings=(), data=None, status="ok"):
        self.status, self.reason, self.message = status, reason, message
        self.recovery, self.warnings, self.data = list(recovery), list(warnings), data or {}


class Refusal(Outcome, Exception):
    """A tool ends with an error: raised inside a tool, caught by `call_tool`."""

    def __init__(self, reason, message, recovery=(), warnings=(), data=None, status="error"):
        Outcome.__init__(self, reason, message, recovery, warnings, data, status)
        Exception.__init__(self, message)


@dataclass
class Hit:
    """One ranked entry: its position in `Catalogue.entries`, the relevance, and the parts of it."""
    idx: int
    relevance: float
    bm25: float = 0.0
    bonus: float = 0.0
    why: dict = field(default_factory=lambda: {"topics": [], "variables": [], "providers": [], "question": None, "words": []})
    evidence: int = 0  # the distinct question terms that an evidence field of the entry holds


@dataclass
class Ranking:
    """What `Catalogue.rank` found. `hits` are the entries kept after the floors, in the final order. `terms` are the stems that went to BM25 (the question without
    its stop words and its county names). `phrases` are the reviewed phrases that matched ({type, id, text})."""
    question: str = ""
    words: list = field(default_factory=list)
    terms: list = field(default_factory=list)
    constraints: list = field(default_factory=list)
    phrases: list = field(default_factory=list)
    eligible: int = 0
    text_search: bool = False
    best: float = 0.0
    hits: list = field(default_factory=list)
    abstain: str = ""  # why a text search found no route: "floor" (the best relevance is below `floor_abs`) or "evidence" (no entry has the evidence)


class Catalogue:
    """A validated index with its search statistics. Build it with `prepare`. It is read only: `call_tool` and `rank` never change it."""

    def __init__(self, index: dict, settings: Settings):
        self.index, self.settings = index, settings
        self.generation = index["generation"]
        self.stem = STEMMERS[settings.inflection]
        self.entries = index["entries"]
        voc = index["vocabulary"]
        self.topic_by_id = {t["id"]: t for t in voc["topics"]}
        self.variable_by_id = {v["id"]: v for v in voc["variables"]}
        self.provider_by_id = {p["id"]: p for p in voc["providers"]}
        self.kind_by_code = {k["code"]: k for k in voc["accessKinds"]}
        self.area_label = {a["id"]: a["label"] for a in voc.get("areas", [])}
        self.counties = voc["counties"]
        self.by_slug = {e["slug"]: i for i, e in enumerate(self.entries)}
        self._prepare_entries()
        self._prepare_statistics()
        self._prepare_phrases()
        self._prepare_counties()

    # -- preparation

    def tokens(self, text) -> list[str]:
        return fold(text).split()

    def _terms(self, text) -> list[str]:
        return [self.stem(t) for t in self.tokens(text) if len(t) >= 2 or t.isdigit()]

    def _label(self, concept: str, lang: str = "ro") -> str:
        t = self.topic_by_id.get(concept)
        if not t:
            return concept
        ro, en = t["labelRo"], t["labelEn"]
        return (en or ro or concept) if lang == "en" else (ro or en or concept)

    def _prepare_entries(self):
        self.info = []
        for e in self.entries:
            kinds = {a["kind"] for a in e["access"]}
            variables = {v["id"] for v in e["variables"]}
            self.info.append({
                "concepts": {c for f in FACETS for c in e[f]}, "subjects": [c for f in SUBJECT_FACETS for c in e[f]],
                "variables": variables, "providers": {p["id"] for p in e["providers"]}, "kinds": kinds,
                "place": e["dataDetail"] in PLACE_DETAILS or bool(variables & set(PLACE_VARIABLES)),
                "live": e["status"] not in NOT_LIVE, "tie": (e["status"] in NOT_LIVE, -e["score"], e["slug"])})

    def _field_texts(self, e: dict) -> dict:
        t = self.topic_by_id
        topic_text = []
        for c in dict.fromkeys(c for f in SUBJECT_FACETS for c in e[f]):
            topic_text += [self._label(c, "ro"), self._label(c, "en"), *(a["text"] for a in t.get(c, {}).get("aliases", []))]
        facet_text = []
        for c in dict.fromkeys(c for f in FACETS if f not in SUBJECT_FACETS for c in e[f]):
            facet_text += [self._label(c, "ro"), self._label(c, "en"), *(a["text"] for a in t.get(c, {}).get("aliases", []))]
        provider_text = []
        for p in e["providers"]:
            row = self.provider_by_id.get(p["id"], {})
            provider_text += [p["name"], row.get("short", ""), *(a["text"] for a in row.get("aliases", []))]
        variable_text = []
        for v in e["variables"]:
            row = self.variable_by_id.get(v["id"], {})
            variable_text += [row.get("label", ""), *(a["text"] for a in row.get("aliases", [])), *v["fields"]]
        dataset_text = [x for d in e["datasets"] for x in (d.get("set", ""), d.get("record", ""), d.get("inregistrare", ""))]
        return {"name": e["name"], "tagline": e["tagline"], "topics": " ".join(topic_text), "questions": " ".join(q["text"] for q in e["questions"]),
                "providers": " ".join(provider_text), "variables": " ".join(variable_text), "datasets": " ".join(dataset_text),
                "description": e["description"], "keywords": e["keywords"], "facets": " ".join(facet_text)}

    def _prepare_statistics(self):
        self.post = defaultdict(lambda: defaultdict(dict))  # term -> doc -> field -> tf
        self.flen = {f: {} for f in FIELDS}
        for i, e in enumerate(self.entries):
            for name, text in self._field_texts(e).items():
                terms = self._terms(text)
                if not terms:
                    continue
                self.flen[name][i] = len(terms)
                for term, n in Counter(terms).items():
                    self.post[term][i][name] = n
        self.avg = {f: (sum(v.values()) / len(v) if v else 1.0) for f, v in self.flen.items()}
        self.n = len(self.entries)

    def phrase_key(self, words) -> tuple:
        """The words of a phrase, or of a stretch of the question, as the key of the phrase table (see `Settings.phrase_match`)."""
        mode = self.settings.phrase_match
        if mode == "exact" or (mode == "hybrid" and len(words) == 1):
            return tuple(words)
        return tuple(self.stem(w) for w in words)

    def _prepare_phrases(self):
        """{stem tuple: [(type, id, text)]} of the reviewed phrases: topic labels and aliases, variable labels and aliases, provider names, short names and
        aliases, and example questions."""
        table = defaultdict(list)

        def add(kind, ident, text):
            raw = self.tokens(text)
            stems = self.phrase_key(raw)
            if not stems or sum(map(len, raw)) < 3 or all(t in STOP_WORDS for t in raw):
                return
            if (kind, ident, text) not in table[stems]:
                table[stems].append((kind, ident, text))

        voc = self.index["vocabulary"]
        for t in voc["topics"]:
            for text in (t["labelRo"], t["labelEn"], *(a["text"] for a in t["aliases"])):
                add("topic", t["id"], text)
        for v in voc["variables"]:
            for text in (v["label"], *(a["text"] for a in v["aliases"])):
                add("variable", v["id"], text)
        for p in voc["providers"]:
            for text in (p["name"], re.sub(r"\([^)]*\)", " ", p["name"]), p["short"], *re.findall(r"\(([^)]+)\)", p["name"]), *(a["text"] for a in p["aliases"])):
                add("provider", p["id"], text)
        for i, e in enumerate(self.entries):
            for q in e["questions"]:
                add("question", e["slug"], q["text"])
        self.phrases = dict(table)
        self.phrase_max = max((len(k) for k in self.phrases), default=0)
        self.carriers = {"topic": defaultdict(set), "variable": defaultdict(set), "provider": defaultdict(set), "question": defaultdict(set)}
        for i, info in enumerate(self.info):
            for c in info["concepts"]:
                self.carriers["topic"][c].add(i)
            for v in info["variables"]:
                self.carriers["variable"][v].add(i)
            for p in info["providers"]:
                self.carriers["provider"][p].add(i)
            self.carriers["question"][self.entries[i]["slug"]].add(i)

    def _prepare_counties(self):
        table = {}
        for c in self.counties:
            words = tuple(self.tokens(c["name"]))
            if words:
                table[words] = c
        self.county_table = table
        self.county_max = max((len(k) for k in table), default=0)

    # -- retrieval

    def find_counties(self, words: list[str]) -> tuple[list[dict], set]:
        """The counties named in the folded question words: [{kind, value, code, verified}] and the word positions that they take (a county word before the name goes too)."""
        found, taken, i = [], set(), 0
        while i < len(words):
            hit = None
            for length in range(min(self.county_max, len(words) - i), 0, -1):
                county = self.county_table.get(tuple(words[i:i + length]))
                if county:
                    hit = (length, county)
                    break
            if hit is None:
                i += 1
                continue
            length, county = hit
            span = set(range(i, i + length))
            if i > 0 and words[i - 1] in COUNTY_WORDS:
                span.add(i - 1)
            taken |= span
            found.append({"kind": "judet", "value": county["name"], "code": county["code"], "verified": False})
            i += length
        return found, taken

    def match_phrases(self, words: list[str]) -> list[dict]:
        """The reviewed phrases that the folded question contains at word borders; a phrase inside a longer matched phrase is dropped."""
        spans = []
        for i in range(len(words)):
            for j in range(i + 1, min(len(words), i + self.phrase_max) + 1):
                for kind, ident, text in self.phrases.get(self.phrase_key(words[i:j]), ()):
                    spans.append((i, j, kind, ident, text))
        kept = [s for s in spans if not any(o[0] <= s[0] and s[1] <= o[1] and o[1] - o[0] > s[1] - s[0] for o in spans)]
        seen, out = set(), []
        for i, j, kind, ident, text in kept:
            if (kind, ident) not in seen:
                seen.add((kind, ident))
                out.append({"type": kind, "id": ident, "text": text})
        return sorted(out, key=lambda p: (p["type"], p["id"]))

    def _eligible(self, topic="", variable="", provider="", access="", kind="", live_only=False) -> list[int]:
        out = []
        for i, e in enumerate(self.entries):
            info = self.info[i]
            if (topic and topic not in info["concepts"]) or (variable and variable not in info["variables"]) or (provider and provider not in info["providers"]):
                continue
            if (access and access not in info["kinds"]) or (kind and e["kind"] != kind) or (live_only and not info["live"]):
                continue
            out.append(i)
        return out

    def _score_terms(self, doc: int, terms: list[str]) -> tuple[float, list]:
        """BM25 over weighted fields (BM25F with one `b`): the score of an entry and [(term score, term, field)] of the terms that it holds.
        The field is the strongest evidence field that holds the term, or the strongest field when no evidence field holds it (`why` shows it)."""
        s = self.settings
        total, parts = 0.0, []
        for term in terms:
            fields = self.post.get(term, {}).get(doc)
            if not fields:
                continue
            idf = math.log(1 + (self.n - len(self.post[term]) + 0.5) / (len(self.post[term]) + 0.5))
            weighted, best_field, best_value, evidence_field, evidence_value = 0.0, "", 0.0, "", 0.0
            for name in FIELDS:
                tf = fields.get(name)
                w = s.weights[name]
                if not tf or w <= 0:
                    continue
                value = w * tf / (1 - s.b + s.b * self.flen[name][doc] / self.avg[name])
                weighted += value
                if value > best_value:
                    best_field, best_value = name, value
                if name in s.evidence_fields and value > evidence_value:
                    evidence_field, evidence_value = name, value
            if weighted <= 0:
                continue
            score = idf * (s.k1 + 1) * weighted / (s.k1 + weighted)
            total += score
            parts.append((score, term, evidence_field or best_field))
        return total, parts

    def _evidence(self, doc: int, terms: list[str]) -> int:
        """The number of distinct question terms that an evidence field of the entry holds (a field of weight 0 counts too: evidence is not relevance)."""
        fields = set(self.settings.evidence_fields)
        return sum(1 for t in terms if fields & set(self.post.get(t, {}).get(doc, {})))

    def rank(self, question: str = "", *, topic="", variable="", provider="", access="", kind="", live_only=False) -> Ranking:
        """Rank the entries for a question and filters (spec 5.4, 5.5). Filters apply first. Text relevance floors apply only to a search with content words or a
        matched phrase. Without such evidence, the eligible entries come in the tie order: live before archived or offline, then the catalogue score, then the slug."""
        s = self.settings
        r = Ranking(question=question or "")
        words = self.tokens(r.question)
        r.constraints, taken = self.find_counties(words)
        r.phrases = self.match_phrases([("" if i in taken else w) for i, w in enumerate(words)])  # a county and its word are no topical evidence, and break a phrase
        content = [(w, self.stem(w)) for i, w in enumerate(words) if i not in taken and w not in STOP_WORDS and (len(w) >= 2 or w.isdigit())]
        r.words = list(dict.fromkeys(w for w, _ in content))
        stem_word = {}
        for w, t in content:
            stem_word.setdefault(t, w)
        r.terms = list(stem_word)
        eligible = self._eligible(topic, variable, provider, access, kind, live_only)
        r.eligible = len(eligible)
        r.text_search = bool(r.terms or r.phrases)
        if not r.text_search:
            if topic or variable or provider or access or kind or live_only:
                r.hits = [Hit(i, 0.0) for i in sorted(eligible, key=lambda i: self.info[i]["tie"])]
            return r
        bonuses = {"topic": s.bonus_topic, "variable": s.bonus_variable, "provider": s.bonus_provider, "question": s.bonus_question}
        hits = []
        for i in eligible:
            bm25, parts = self._score_terms(i, r.terms)
            bonus, why = 0.0, {"topics": [], "variables": [], "providers": [], "question": None}
            for p in r.phrases:
                if i in self.carriers[p["type"]].get(p["id"], ()):
                    bonus += bonuses[p["type"]]
                    if p["type"] == "question":
                        why["question"] = p["text"]
                    else:
                        why[p["type"] + "s"].append(p["id"])
            if bm25 + bonus <= 0:
                continue
            if r.constraints and self.info[i]["place"]:
                bonus += s.bonus_place
            parts.sort(key=lambda x: (-x[0], x[1]))
            why["words"] = [{"word": stem_word[t], "field": f} for _, t, f in parts[:WHY_WORDS]]
            hits.append(Hit(i, round(bm25 + bonus, 6), bm25, bonus, why, self._evidence(i, r.terms)))
        hits.sort(key=lambda h: (-h.relevance, self.info[h.idx]["tie"]))
        r.best = hits[0].relevance if hits else 0.0
        if r.best < s.floor_abs:
            r.abstain = "floor"
            return r
        kept = [h for h in hits if h.relevance >= s.floor_rel * r.best]
        if s.evidence_min and not any(self._has_evidence(h, len(r.terms)) for h in kept):
            r.abstain = "evidence"
            return r
        r.hits = kept
        return r

    def _has_evidence(self, hit: Hit, content_terms: int) -> bool:
        """The evidence rule (setting `evidence_min`; measured in part D of the build): an entry is a route for the question when it carries a matched reviewed
        phrase (a topic, a variable group, a provider or an example question), or when its evidence fields hold at least `evidence_min` distinct content
        words of the question, or half of them for a short question. One word that also matches many unrelated questions is a mention, not a route.
        The rule decides the status only: when one kept entry passes, the ranking stays as it is."""
        why = hit.why
        if why["topics"] or why["variables"] or why["providers"] or why["question"]:
            return True
        need = min(self.settings.evidence_min, math.ceil(content_terms / 2))
        return hit.evidence >= need

    # -- the tools

    def call_tool(self, name, arguments) -> dict:
        """Run one tool and return its envelope (spec 6.1). It never raises for bad input, a refusal or an unknown tool."""
        lang = arguments.get("lang") if isinstance(arguments, dict) and arguments.get("lang") in LANGS else "ro"
        tool = name if isinstance(name, str) and name in SCHEMAS else (str(name)[:64] if isinstance(name, str) else "")
        try:
            if tool not in SCHEMAS:
                raise Refusal("invalid_input", M.t(lang, "invalid.unknown_tool", tool=tool, tools=", ".join(SCHEMAS)))
            self._check_arguments(tool, arguments, lang)
            result = getattr(self, "_" + tool)(arguments, lang)
        except Refusal as stop:
            result = stop
        return self._fit(tool, lang, result)

    def refuse(self, tool, lang, reason, message, recovery=()) -> dict:
        """An error envelope that this catalogue's generation signs, for an adapter that refuses a call before the tools run (reason `busy`)."""
        return self._fit(tool, lang, Outcome(reason, message, recovery, status="error"))

    def _check_arguments(self, tool, arguments, lang):
        if not isinstance(arguments, dict):
            raise Refusal("invalid_input", M.t(lang, "invalid.not_object"))
        try:
            size = compact_size(arguments)
        except (TypeError, ValueError):
            raise Refusal("invalid_input", M.t(lang, "invalid.not_json"))
        if size > MAX_ARGUMENT_BYTES:
            raise Refusal("invalid_input", M.t(lang, "invalid.too_big", size=size, max=MAX_ARGUMENT_BYTES),
                          recovery=[self._narrow(lang, "recovery.shorter_arguments")])
        problems = argument_problems(SCHEMAS[tool], arguments)
        if problems:
            key, values = problems[0]
            raise Refusal("invalid_input", M.t(lang, key, **values))

    @staticmethod
    def _narrow(lang, key, **values) -> dict:
        return {"kind": "narrow", "message": M.t(lang, key, **values), "tool": None, "arguments": None}

    @staticmethod
    def _call(lang, key, tool, arguments, **values) -> dict:
        return {"kind": "tool_call", "message": M.t(lang, key, **values), "tool": tool, "arguments": arguments}

    def _provenance(self) -> dict:
        return {"generation": self.generation, "checked": self.index["checked"], "catalogue": self.index["catalogue"], "licence": self.index["licence"]}

    def _envelope(self, tool, result) -> dict:
        return {"contract": CONTRACT, "tool": tool, "status": result.status, "reason": result.reason, "message": result.message, "data": result.data,
                "provenance": self._provenance(), "warnings": list(result.warnings), "recovery": check_recovery(result.recovery)}

    def _fit(self, tool, lang, result) -> dict:
        """The envelope inside the size limit: shorten descriptions first, then refuse with `response_budget` (spec 6.1)."""
        env = self._envelope(tool, result)
        if compact_size(env) <= MAX_RESULT_BYTES:
            return env
        for limits in ({"description": 240, "definition": 240}, {"description": 80, "definition": 80, "tagline": 80, "keywords": 0, "inregistrare": 80, "methodNote": 80}):
            _shorten(env["data"], limits)
            if not any(w["code"] == "shortened" for w in env["warnings"]):
                env["warnings"].append({"code": "shortened", "message": M.t(lang, "warning.shortened")})
            if compact_size(env) <= MAX_RESULT_BYTES:
                return env
        size = compact_size(env)
        refusal = Outcome("response_budget", M.t(lang, "error.response_budget", size=size, max=MAX_RESULT_BYTES),
                          recovery=[self._narrow(lang, "recovery.narrow_budget")], status="error")
        return self._envelope(tool, refusal)

    @staticmethod
    def _ok(message, data, warnings=(), recovery=(), status="ok", reason="") -> Outcome:
        return Outcome(reason, message, recovery, warnings, data, status)

    # find_projects
    def _find_projects(self, a, lang):
        question = (a.get("question") or "").strip()
        topic, variable, provider = (a.get(k, "").strip() for k in ("topic", "variable", "provider"))
        access, kind, live_only = a.get("access", ""), a.get("kind", ""), a.get("live_only", False)
        limit = a.get("limit", 5)
        if not (question or topic or variable or provider or access or kind or live_only):
            raise Refusal("invalid_input", M.t(lang, "invalid.need_question_or_filter"),
                          recovery=[self._call(lang, "recovery.list_topics", "list_vocabulary", {"kind": "topics", "lang": lang})])
        if topic and topic not in self.topic_by_id:
            raise Refusal("invalid_input", M.t(lang, "invalid.unknown_filter", name="topic"),
                          recovery=[self._call(lang, "recovery.list_topics", "list_vocabulary", {"kind": "topics", "lang": lang})])
        if provider and provider not in self.provider_by_id:
            raise Refusal("invalid_input", M.t(lang, "invalid.unknown_filter", name="provider"),
                          recovery=[self._call(lang, "recovery.list_providers", "list_vocabulary", {"kind": "providers", "lang": lang})])
        if variable and variable not in self.variable_by_id:
            raise Refusal("unknown_variable", M.t(lang, "error.unknown_variable"),
                          recovery=[self._call(lang, "recovery.list_variables", "list_vocabulary", {"kind": "variables", "lang": lang})])
        r = self.rank(question, topic=topic, variable=variable, provider=provider, access=access, kind=kind, live_only=live_only)
        total = len(r.hits)
        place_note = " " + M.t(lang, "find.place_note") if r.constraints else ""
        filters = {k: v for k, v in (("topic", topic), ("variable", variable), ("provider", provider), ("access", access), ("kind", kind)) if v}
        refine = self._refine(r.hits, filters, lang)
        data = {"total": total, "results": [self._result(h, lang) for h in r.hits[:limit]], "constraints": r.constraints, "refine": refine}
        if not total:
            key = "find.no_match_filters" if not r.text_search and not r.eligible else "find.no_match"
            return self._ok(M.t(lang, key) + place_note, data, status="no_match",
                            recovery=[self._call(lang, "recovery.list_topics", "list_vocabulary", {"kind": "topics", "lang": lang}),
                                      self._narrow(lang, "recovery.describe_data")])
        warnings, recovery, reason = [], [], ""
        shown = data["results"]
        if r.text_search and len(r.words) <= 2 and total >= self.settings.many_matches and question:
            reason = "broad_question"
            warnings.append({"code": "broad_question", "message": M.t(lang, "warning.broad_question", total=total)})
            kept = {k: a[k] for k in ("kind", "live_only", "provider", "variable", "access", "limit") if a.get(k) not in (None, "", False)}
            for item in [x for x in refine if x["filter"] == "topic" and not topic][:3]:  # a caller topic would be replaced: the count would not hold
                recovery.append(self._call(lang, "recovery.refine_topic", "find_projects", {**kept, **({"question": question} if question else {}), "topic": item["id"], "lang": lang},
                                           label=item["label"], count=item["count"]))
            if not recovery:
                recovery.append(self._narrow(lang, "recovery.describe_data"))
        stale = [x["slug"] for x in shown if x["status"] in NOT_LIVE]
        if stale:
            warnings.append({"code": "not_live", "message": M.t(lang, "warning.not_live", slugs=", ".join(stale))})
        message = M.t(lang, "find.ok", total=total, shown=len(shown)) + place_note
        return self._ok(message, data, warnings, recovery, reason=reason)

    def _refine(self, hits, filters, lang) -> list[dict]:
        """The most frequent topics, providers and access kinds among all matches, each a ready filter; a value that every match holds does not narrow, so it stays out."""
        total = len(hits)
        counters = {"topic": Counter(), "provider": Counter(), "access": Counter()}
        for h in hits:
            info = self.info[h.idx]
            counters["topic"].update(set(info["subjects"]))
            counters["provider"].update(info["providers"])
            counters["access"].update(info["kinds"])
        out = []
        for kind, counter in counters.items():
            rows = [(n, ident) for ident, n in counter.items() if n < total and ident != filters.get(kind)]
            for n, ident in sorted(rows, key=lambda x: (-x[0], x[1]))[:REFINE_LIMITS[kind]]:
                if kind == "topic":
                    label = self._label(ident, lang)
                elif kind == "provider":
                    label = self.provider_by_id[ident]["name"]
                else:
                    row = self.kind_by_code.get(ident, {})
                    label = (row.get("labelEn") if lang == "en" else row.get("labelRo")) or ident
                out.append({"filter": kind, "id": ident, "label": label, "count": n})
        return out

    def _why(self, why: dict, lang: str) -> dict:
        """The reason of a match with labels in `lang`."""
        return {"topics": [{"id": c, "label": self._label(c, lang)} for c in why["topics"]],
                "variables": [{"id": v, "label": self.variable_by_id[v]["label"]} for v in why["variables"]],
                "providers": [{"id": p, "name": self.provider_by_id[p]["name"]} for p in why["providers"]],
                "question": why["question"], "words": why["words"]}

    def _result(self, hit, lang) -> dict:
        e, info = self.entries[hit.idx], self.info[hit.idx]
        access = []
        for a in e["access"]:
            item = {"kind": a["kind"], "automatedAccess": a["automatedAccess"]}
            if item not in access:
                access.append(item)
        return {"slug": e["slug"], "name": e["name"], "kind": e["kind"], "tagline": e["tagline"], "page": e["page"], "url": e["url"], "status": e["status"],
                "why": self._why(hit.why, lang), "dataRelation": e["dataRelation"], "providers": [p["name"] for p in e["providers"]], "access": access, "placeDetail": info["place"]}

    # get_project
    def _get_project(self, a, lang):
        slug = a["slug"]
        i = self.by_slug.get(slug)
        if i is None:  # a hidden entry is not in the index: it gets this same answer
            name = slug.replace("-", " ")
            raise Refusal("unknown_slug", M.t(lang, "error.unknown_slug"),
                          recovery=[self._call(lang, "recovery.find_by_name", "find_projects", {"question": name, "lang": lang})] if fold(name) else [])
        e = json.loads(json.dumps(self.entries[i]))
        variables = [{"id": v["id"], "label": self.variable_by_id.get(v["id"], {}).get("label", v["id"]), "fields": v["fields"]} for v in e["variables"]]
        e["variables"] = variables
        concepts = list(dict.fromkeys(c for f in FACETS for c in e[f]))
        e["labels"] = {"concepts": {c: self._label(c, lang) for c in concepts}, "areas": {x: self.area_label.get(x, x) for x in e["areas"]}}
        warnings = []
        if e["status"] in NOT_LIVE:
            warnings.append({"code": "not_live", "message": M.t(lang, "warning.not_live", slugs=e["slug"])})
        hosts = set()
        for item in e["access"]:
            if item["automatedAccess"] == "interzis":
                restriction = item.get("restriction") or {}
                host = restriction.get("host", "")
                if host not in hosts:
                    hosts.add(host)
                    warnings.append({"code": "automated_access_forbidden", "message": M.t(lang, "warning.forbidden", host=host, reason=item["reason"], page=e["page"])})
        kinds = {x["kind"] for x in e["access"]}
        if "api-cheie" in kinds:
            warnings.append({"code": "key_required", "message": M.t(lang, "warning.key_required")})
        if "la-cerere" in kinds:
            warnings.append({"code": "on_request", "message": M.t(lang, "warning.on_request")})
        return self._ok(M.t(lang, "project.ok", name=e["name"], kind=e["kind"], status=e["status"], page=e["page"]), e, warnings)

    # get_variable
    def _get_variable(self, a, lang):
        v = self.variable_by_id.get(a["id"])
        if v is None:
            raise Refusal("unknown_variable", M.t(lang, "error.unknown_variable"),
                          recovery=[self._call(lang, "recovery.list_variables", "list_vocabulary", {"kind": "variables", "lang": lang})])
        rows = []
        for i in sorted((i for i, info in enumerate(self.info) if v["id"] in info["variables"]), key=lambda i: self.info[i]["tie"]):
            e = self.entries[i]
            fields = next(x["fields"] for x in e["variables"] if x["id"] == v["id"])
            rows.append({"slug": e["slug"], "name": e["name"], "fields": fields, "page": e["page"]})
        data = {"id": v["id"], "label": v["label"], "definition": v["definition"], "category": v["category"], "family": v["family"],
                "ambiguities": v["ambiguities"], "aliases": v["aliases"], "entries": rows}
        return self._ok(M.t(lang, "variable.ok", label=v["label"], count=len(rows)), data)

    # list_vocabulary
    def _list_vocabulary(self, a, lang):
        kind = a["kind"]
        voc = self.index["vocabulary"]
        if kind == "topics":
            items = [{"id": t["id"], "label": self._label(t["id"], lang), "entries": t["entries"]} for t in voc["topics"]]
        elif kind == "variables":
            items = [{"id": v["id"], "label": v["label"], "entries": v["entries"]} for v in voc["variables"]]
        elif kind == "providers":
            items = [{"id": p["id"], "label": p["name"], "entries": p["entries"]} for p in voc["providers"]]
        elif kind == "access":
            items = [{"id": k["code"], "label": (k["labelEn"] if lang == "en" else k["labelRo"]) or k["code"], "entries": k["entries"]} for k in voc["accessKinds"]]
        else:
            items = [{"id": c["code"], "label": c["name"]} for c in sorted(voc["counties"], key=lambda c: c["code"])]
        if kind != "counties":
            items.sort(key=lambda x: (-x["entries"], x["id"]))
        key = "vocabulary.counties" if kind == "counties" else "vocabulary.ok"
        return self._ok(M.t(lang, key, kind=kind, count=len(items)), {"kind": kind, "items": items})


def _shorten(node, limits: dict):
    """Shorten, in place, the strings of the listed keys to the given number of characters (0 empties the string)."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in limits and isinstance(value, str) and len(value) > limits[key]:
                node[key] = value[: limits[key]].rstrip() + ("…" if limits[key] else "")
            else:
                _shorten(value, limits)
    elif isinstance(node, list):
        for item in node:
            _shorten(item, limits)


def prepare(index: dict, settings: Settings | None = None) -> Catalogue:
    """Validate an index (a dict) and prepare it for search."""
    return Catalogue(validate_index(index), settings or Settings())


def open_catalogue(path, settings: Settings | None = None) -> Catalogue:
    """`prepare(load_index(path), settings)`."""
    return prepare(load_index(path), settings)
