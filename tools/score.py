"""Score review files against the ground truth.

usage: python tools/score.py [review.json ...]     (default: results/reviews/*.json)

Findings in the three measured categories are scored by PR and category. Findings
in "other" get the verdict recorded in answers/other-claims.json for the stored
reviews. In a new review they are listed as open: a person has to check them.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_truth():
    planted, difficulty = set(), {}
    for path in sorted((ROOT / "answers").glob("pr-*.json")):
        answer = json.loads(path.read_text())
        for defect in answer["defects"]:
            key = (answer["id"], defect["category"])
            planted.add(key)
            difficulty[key] = defect["difficulty"]
    return planted, difficulty, json.loads((ROOT / "answers" / "other-claims.json").read_text())


def score(review, findings, planted, claims):
    hits, false_alarms, other = {}, {}, {"confirmed": [], "refuted": [], "open": []}
    for f in findings:
        key = (f["pr"], f["category"])
        if f["category"] == "other":
            verdicts = {c["verdict"] for c in claims if c["pr"] == f["pr"] and review in c["reported_by"]}
            other[verdicts.pop() if len(verdicts) == 1 else "open"].append(f["pr"])
        elif key in planted:
            hits[key] = max(f["confidence"], hits.get(key, 0))
        else:
            false_alarms[key] = max(f["confidence"], false_alarms.get(key, 0))
    return hits, false_alarms, other


def main():
    planted, difficulty, claims = load_truth()
    paths = [Path(p) for p in sys.argv[1:]] or sorted((ROOT / "results" / "reviews").glob("*.json"))
    print("| Review | Found | Missed | False alarms | Precision | Other (confirmed / refuted / open) |")
    print("|---|---|---|---|---|---|")
    details = []
    for path in paths:
        hits, alarms, other = score(path.stem, json.loads(path.read_text()), planted, claims)
        reported = len(hits) + len(alarms)
        precision = f"{len(hits) / reported:.0%}" if reported else "n/a"
        counts = " / ".join(str(len(other[k])) for k in ("confirmed", "refuted", "open"))
        print(f"| {path.stem} | {len(hits)}/{len(planted)} | {len(planted) - len(hits)} | {len(alarms)} | {precision} | {counts} |")
        missed = ", ".join(f"{p} {c} ({difficulty[p, c]})" for p, c in sorted(planted - set(hits)))
        wrong = ", ".join(f"{p} {c} @{conf}" for (p, c), conf in sorted(alarms.items()))
        lowest = min(hits.items(), key=lambda item: item[1], default=None)
        details.append(f"{path.stem}\n  missed: {missed or '-'}\n  false alarms: {wrong or '-'}"
                       + (f"\n  least confident hit: {lowest[0][0]} {lowest[0][1]} @{lowest[1]}" if lowest else ""))
    print("\n" + "\n".join(details))


if __name__ == "__main__":
    main()
