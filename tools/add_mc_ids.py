"""Add Marvel Comics app issue IDs (mcId) to hickman-reading-list.json.

Input: tools/mc-id-map.json, a mapping of old marvel.com / Marvel Unlimited ID ->
{"mcId": "<new id>", "title": "<title on marvelcomicsapp.com>"}. It was made by opening
https://www.marvelcomicsapp.com/mu/issues/<old id> for every issue and recording which
/issues/<new id> page it redirected to (see README, "Comic links").

The script checks each new title against the reading list's own title and stops if any
issue does not match, so a wrong mapping never reaches the site.

Usage: python3 tools/add_mc_ids.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "hickman-reading-list.json"
MAP = Path(__file__).resolve().parent / "mc-id-map.json"


def norm(title):
    """Compare titles loosely: the new site writes "Ff", "S.h.i.e.l.d.", "Ultimate Thor" for
    "Ultimate Comics Thor", and sometimes repeats the year, e.g. "(Secret Wars) (2015) #0"."""
    t = title.lower()
    t = re.sub(r"^the\s+", "", t)
    t = t.replace("ultimate comics thor", "ultimate thor")
    t = re.sub(r"(\(\d{4}\))\s*(\(\d{4}\))", r"\1", t)  # keep the first of two years
    t = re.sub(r"\)\s*\(\d{4}\)\s*#", ") #", t)
    return re.sub(r"[^a-z0-9#]", "", t)


def main():
    data = json.loads(LIST.read_text(encoding="utf-8"))
    mapping = json.loads(MAP.read_text(encoding="utf-8"))
    problems = []
    count = 0
    for arc in data["arcs"]:
        new_issues = []
        for issue in arc["issues"]:
            old = str(issue["id"])
            entry = mapping.get(old)
            if not entry or not entry.get("mcId"):
                problems.append(f"{old} {issue['title']}: no Marvel Comics ID")
            elif norm(entry["title"]) != norm(issue["title"]):
                problems.append(f"{old} {issue['title']!r} != {entry['title']!r}")
            rebuilt = {}
            for key, value in issue.items():
                if key == "mcId":
                    continue
                rebuilt[key] = value
                if key == "id" and entry and entry.get("mcId"):
                    rebuilt["mcId"] = str(entry["mcId"])
                    count += 1
            new_issues.append(rebuilt)
        arc["issues"] = new_issues
    if problems:
        print("Not written. Fix these first:", *problems, sep="\n  ")
        sys.exit(1)
    LIST.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Added mcId to {count} issues.")


if __name__ == "__main__":
    main()
