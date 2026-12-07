"""site/summary.json (build.summary): counts, filter addresses and the newest entries. Offline; fixture entries, no build."""
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402

VOCAB = {
    "subjectOrder": ["subiect:a", "subiect:b"],
    "kinds": [{"key": "proiect", "label": "Proiecte"}, {"key": "publicatie", "label": "Analize"}],
    "concepts": [{"id": "subiect:a", "scheme": "subiect", "label": "Alfa", "broader": []},
                 {"id": "subiect:b", "scheme": "subiect", "label": "Beta", "broader": []},
                 {"id": "subiect:t1", "scheme": "subiect", "label": "Tema 1", "broader": ["subiect:a"]},
                 {"id": "format:api", "scheme": "format", "label": "API", "broader": []}],
}


def entry(slug, kind="proiect", **kw):
    base = {"slug": slug, "kind": kind, "name": slug.upper(), "tagline": f"t {slug}", "status": "activ", "since": "2026-01-01", "icon": "",
            "subjects": [], "topics": [], "links": [], "formats": [], "technologies": [], "code": "", "dataSources": []}
    return base | kw


ITEMS = [
    entry("x", subjects=["subiect:b"], topics=["subiect:t1"], links=[{"role": "api"}], code="https://github.com/o/r", icon="img/icon/x.webp",
          dataSources=[{"name": "Institutul Național de Statistică (INS)"}, {"name": "INS (alt nume)"}]),
    entry("y", subjects=["subiect:a"], formats=["format:api"], technologies=["tehnologie:mcp"]),
    entry("z", "publicatie", links=[{"role": "mcp"}], status="arhivat"),
    entry("w", "publicatie", since="2026-02-02"),
]
PROVIDERS = [{"nume_sursa": n, "furnizor": "ins", "nume": "Institutul Național de Statistică (INS)", "nume_scurt": "", "stare": "acceptat"}
             for n in ("Institutul Național de Statistică (INS)", "INS (alt nume)")]
ADDED = {"x": "2026-12-04", "y": "2026-11-01", "z": "2026-12-05"}


class Summary(unittest.TestCase):
    def setUp(self):
        self.s = build.summary(ITEMS, VOCAB, ADDED, datetime(2026, 12, 6, 7, 8, 9, tzinfo=timezone.utc), "2026-12-02", PROVIDERS)

    def test_counts_and_dates(self):
        s = self.s
        self.assertEqual((s["schema"], s["total"], s["checked"], s["generated_at"]), (1, 4, "2026-12-02", "2026-12-06T07:08:09Z"))
        self.assertEqual([(k["key"], k["n"]) for k in s["kinds"]], [("proiect", 2), ("publicatie", 2)])
        self.assertEqual([(k["key"], k["n"]) for k in s["status"]], [("activ", 3), ("arhivat", 1)])
        self.assertEqual(s["code"], {"with_link": 1})

    def test_subjects_and_topics_follow_the_filters_of_app_js(self):
        s = self.s
        # entry x: subject b, topic t1 under a -> counts for a and b; entry y: a
        self.assertEqual([(k["key"], k["n"]) for k in s["subjects"]], [("a", 2), ("b", 1)])
        self.assertEqual(s["subjects"][0]["url"], "https://civtech.gov2.ro/?subj=subiect%3Aa")
        self.assertEqual([(k["key"], k["n"], k["url"]) for k in s["topics"]], [("t1", 1, "https://civtech.gov2.ro/?topic=subiect%3At1")])

    def test_providers_use_the_accepted_mapping_and_count_an_entry_once(self):
        self.assertEqual(self.s["providers"], [{"key": "ins", "label": "INS", "n": 1}])

    def test_api_mcp_and_newest(self):
        s = self.s
        self.assertEqual([e["slug"] for e in s["api"]], ["x", "y"])
        self.assertEqual([e["slug"] for e in s["mcp"]], ["y", "z"])
        self.assertEqual(s["api"][0]["url"], "https://civtech.gov2.ro/proiect/x/")
        # z is archived: left out; w has no `added`, so `since` dates it
        self.assertEqual([(e["slug"], e["added"]) for e in s["newest"]], [("x", "2026-12-04"), ("y", "2026-11-01"), ("w", "2026-02-02")])
        self.assertEqual([e["icon"] for e in s["newest"]], ["https://civtech.gov2.ro/img/icon/x.webp", None, None])
        self.assertEqual([e["slug"] for e in s["analyses"]], ["w"])

    def test_json_and_generated_list(self):
        json.dumps(self.s, ensure_ascii=False)
        self.assertIn("summary.json", build.GENERATED)


if __name__ == "__main__":
    unittest.main()
