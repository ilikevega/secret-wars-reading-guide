"""Add the tie-ins missing from the original guide to hickman-reading-list.json.

These are issues that Marvel collects in its own Hickman Avengers / Infinity editions
(Avengers by Jonathan Hickman Omnibus Vol. 1, Complete Collection Vols. 1-2, Infinity TPB)
but the v3 guide image leaves out. Credits were read from each issue's page in the
Marvel Comics app (marvelcomicsapp.com/issues/<mcId>); see README "Tie-ins added".

Issues keep their marvel.com ID as "id", like the rest of the list. FCBD 2013 (Infinity)
has no marvel.com issue page, so it uses "mc-<mcId>", which can never clash with one.

Covers come from Marvel's own image server (cdn.marvel.com) where marvel.com lists the issue.
Ad blockers often block WEBTOON's image server (pstatic.net), so that is used only for
FCBD 2013 (Infinity), which marvel.com does not list.

Running it again is safe: an entry with the same mcId is replaced, not duplicated.
Usage: python3 tools/add_tie_ins.py
"""
import json
import sys
from pathlib import Path

LIST = Path(__file__).resolve().parent.parent / "hickman-reading-list.json"
MARVEL_IMG = "https://cdn.marvel.com/u/prod/marvel/i/mg/{}/portrait_incredible.jpg"


def issue(id_, mc_id, title, series, date, cover, optional, url, note=None):
    entry = {
        "id": id_,
        "mcId": mc_id,
        "title": title,
        "series": series,
        "url": url,
        "cover": cover if cover.startswith("https://") else MARVEL_IMG.format(cover),
        "releaseDate": date,
        "optional": optional,
    }
    if note:
        entry["note"] = note
    return entry


def mojo(n, old_id, mc_id, date, cover):
    return issue(old_id, mc_id, f"Astonishing Tales: Mojoworld Digital Comic (2008) #{n}",
                 "Astonishing Tales: Mojoworld Digital Comic (2008 - 2009)", date, cover, True,
                 f"https://www.marvel.com/comics/issue/{old_id}/astonishing_tales_mojoworld_digital_comic_2008_{n}",
                 "Hickman bonus")


# (arc name, insert before this title or None, else after this title, issues)
ADDITIONS = [
    # Hickman + Nick Pitarra, Cannonball and Sunspot before they join the Avengers.
    # Marvel prints it in Avengers by Hickman Complete Collection Vol. 1.
    ("Avengers World", "Avengers (2012) #1", None, [
        mojo(1, "23555", "22562", "2008-12-24", "9/40/4bb5a47fa3556"),
        mojo(2, "23556", "22568", "2009-01-28", "9/b0/4bb567c2758af"),
        mojo(3, "23557", "22567", "2009-02-25", "b/c0/4bb5201be5db9"),
        mojo(4, "23558", "22571", "2009-03-25", "5/90/4bb4e8052213b"),
        mojo(5, "23559", "22569", "2009-04-22", "6/10/621e804eda354"),
        mojo(6, "23560", "22570", "2009-05-27", "b/d0/4bb47be0b17f2"),
    ]),
    # Anthology; Hickman wrote one of its four stories. Complete Collection Vol. 2
    # (Avengers #6-17) reprints it, so it goes just before Avengers #6.
    ("Avengers World", "Avengers (2012) #6", None, [
        issue("28594", "14228", "Shang-Chi: Master of Kung Fu (2009) #1",
              "Shang-Chi: Master of Kung Fu (2009)", "2009-09-30", "b/d0/5a7b23f50ee1b", True,
              "https://www.marvel.com/comics/issue/28594/shang-chi_master_of_kung_fu_2009_1",
              "Hickman story only"),
    ]),
    # Written by Hickman, drawn by Jim Cheung: the Infinity prologue (Free Comic Book Day, May 4 2013).
    ("Infinity", "Avengers (2012) #14", None, [
        issue("mc-36671", "36671", "Free Comic Book Day 2013 (Infinity) #1",
              "Free Comic Book Day 2013 (Infinity) (2013)", "2013-05-04",
              "https://dcp-ops-phinf.pstatic.net/20261012/0425/dd6f0da5-8a28-47c5-8c61-182816d4b2d6.jpg?type=f540_810_jpg",
              False, "https://www.marvelcomicsapp.com/issues/36671"),
    ]),
    # Written by Jason Latour; released alongside Infinity #1 and #2 and collected in the Infinity TPB.
    ("Infinity", None, "Infinity (2013) #1", [
        issue("47849", "17408", "Infinity: Against the Tide Infinite Comic (2013) #1",
              "Infinity: Against the Tide Infinite Comic (2013)", "2013-08-14", "8/c0/55c253b4bab72", True,
              "https://www.marvel.com/comics/issue/47849/infinity_against_the_tide_infinite_comic_2013_1"),
    ]),
    ("Infinity", None, "Infinity (2013) #2", [
        issue("47850", "17409", "Infinity: Against the Tide Infinite Comic (2013) #2",
              "Infinity: Against the Tide Infinite Comic (2013)", "2013-09-04", "5/70/55c2561f210aa", True,
              "https://www.marvel.com/comics/issue/47850/infinity_against_the_tide_infinite_comic_2013_2"),
    ]),
]


def main():
    data = json.loads(LIST.read_text(encoding="utf-8"))
    arcs = {a["name"]: a for a in data["arcs"]}
    new_mc = {i["mcId"] for _, _, _, new in ADDITIONS for i in new}
    removed = 0
    for arc in data["arcs"]:
        before = len(arc["issues"])
        arc["issues"] = [i for i in arc["issues"] if i.get("mcId") not in new_mc]
        removed += before - len(arc["issues"])
    added = 0
    for arc_name, before, after, new in ADDITIONS:
        issues = arcs[arc_name]["issues"]
        titles = [i["title"] for i in issues]
        anchor = before or after
        if anchor not in titles:
            sys.exit(f"Anchor not found in {arc_name}: {anchor}")
        pos = titles.index(anchor) + (0 if before else 1)
        issues[pos:pos] = new
        added += len(new)
    ids = [str(i["id"]) for a in data["arcs"] for i in a["issues"]]
    if len(ids) != len(set(ids)):
        sys.exit("Duplicate ids; nothing written.")
    LIST.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {added} tie-ins ({removed} older copies replaced). Total now {len(ids)}.")


if __name__ == "__main__":
    main()
