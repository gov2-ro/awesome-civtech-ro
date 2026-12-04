"""Reproduce the offline lexical pilot on an existing inventory-enabled site build."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import unicodedata


HERE = Path(__file__).resolve().parent
STOP = set(
    "a ai al ale am are au ca care cat cata cate cati ce cel cea cei cele cu cum de din dupa e este "
    "exista fost iar il in intre isi la le lor mai mea meu mi o pe pentru pot prin s sa sau se si "
    "sunt un unde unei unui the is a an in of to are who".split()
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def tokens(text):
    folded = unicodedata.normalize("NFKD", text.lower())
    folded = "".join(char for char in folded if not unicodedata.combining(char))
    return [word[:5] for word in re.findall(r"[^\W_]+", folded) if word not in STOP]


def documents(site):
    catalogue = read(site / "data.json")
    finder = read(site / "inventar/index.json")
    concepts = {c["id"]: " ".join([c["label"], c["labelEn"], *c["alt"]]) for c in catalogue["vocabulary"]["concepts"]}
    variables = {v["id"]: v["label"] for v in finder["variables"]}
    inventory = {e["slug"]: e for e in finder["entries"]}
    docs = {}
    for item in catalogue["items"]:
        slug = item["slug"]
        topics = [concepts.get(key, "") for key in item["subjects"] + item["topics"]]
        evidence = [source["name"] for source in item["dataSources"]]
        evidence.extend(variables[v["id"]] for v in inventory.get(slug, {}).get("variables", []))
        evidence.extend(card["set"] + " " + card["record"] for card in item["datasets"])
        fields = [(3, item["name"]), (2.5, " ".join([item["tagline"], *topics])), (2, " ".join(evidence)), (1, item["desc"])]
        counts = Counter()
        for weight, text in fields:
            for token in tokens(text):
                counts[token] += weight
        docs[slug] = counts
    return docs


def rank(question, docs, idf, lengths, average_length):
    terms = sorted(set(tokens(question)))
    scores = []
    for slug, counts in docs.items():
        length_factor = 1.2 * (0.25 + 0.75 * lengths[slug] / average_length)
        score = sum(idf[t] * 2.2 * counts[t] / (counts[t] + length_factor) for t in terms if counts[t])
        if score:
            scores.append((-score, slug))
    return sorted(scores)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="directory containing data.json and inventar/index.json")
    site = parser.parse_args().site
    docs = documents(site)
    lengths = {slug: sum(counts.values()) for slug, counts in docs.items()}
    average_length = sum(lengths.values()) / len(docs)
    frequencies = Counter(term for counts in docs.values() for term in counts)
    idf = {term: math.log1p((len(docs) - freq + 0.5) / (freq + 0.5)) for term, freq in frequencies.items()}

    def search(question):
        return rank(question, docs, idf, lengths, average_length)

    regression = read(HERE.parent / "questions.json")["questions"]
    negatives = [search(q["question"]) for q in regression if q["kind"] == "none"]
    floor = max((-scores[0][0] for scores in negatives if scores), default=0.0)
    print(f"Entries: {len(docs)}. Refusal threshold from {len(negatives)} regression questions: {floor:.4f}")
    for case in read(HERE / "prompts.json")["questions"]:
        scores = search(case["question"])
        best = -scores[0][0] if scores else 0
        result = ", ".join(slug for _, slug in scores[:5]) if best > floor else "no_match"
        print(f"{case['id']}  {best:5.2f}  {result}")


if __name__ == "__main__":
    main()
