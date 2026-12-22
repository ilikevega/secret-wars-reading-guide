"""Add the tie-ins missing from the original guide to hickman-reading-list.json.

These are issues that Marvel collects in its own Hickman Avengers / Infinity editions
(Avengers by Jonathan Hickman Omnibus Vol. 1, Complete Collection Vols. 1-2, Infinity TPB)
but the v3 guide image leaves out. Credits were read from each issue's page in the
Marvel Comics app (marvelcomicsapp.com/issues/<mcId>); see README "Tie-ins added".

Issues that have a marvel.com ID keep it as "id". The two that have no known
marvel.com ID use "mc-<mcId>" so they never clash with a marvel.com ID.

Running it twice is safe: issues already present are skipped.
Usage: python3 tools/add_tie_ins.py
"""
import json
import sys
from pathlib import Path

LIST = Path(__file__).resolve().parent.parent / "hickman-reading-list.json"
MC = "https://www.marvelcomicsapp.com/issues/"
CDN = "https://dcp-ops-phinf.pstatic.net/"


def issue(id_, mc_id, title, series, date, cover, optional, note=None, url=None):
    entry = {
        "id": id_,
        "mcId": mc_id,
        "title": title,
        "series": series,
        "url": url or MC + mc_id,
        "cover": CDN + cover + "?type=f540_810_jpg",
        "releaseDate": date,
        "optional": optional,
    }
    if note:
        entry["note"] = note
    return entry


def mojo(n, old_id, mc_id, date, cover):
    return issue(old_id, mc_id, f"Astonishing Tales: Mojoworld Digital Comic (2008) #{n}",
                 "Astonishing Tales: Mojoworld Digital Comic (2008 - 2009)", date, cover,
                 True, "Hickman bonus",
                 f"https://www.marvel.com/comics/issue/{old_id}/astonishing_tales_mojoworld_digital_comic_2008_{n}")


# (arc name, insert before this title or None = after `after`, after this title, issues)
ADDITIONS = [
    # Hickman + Nick Pitarra, Cannonball and Sunspot before they join the Avengers.
    # Marvel prints it in Avengers by Hickman Complete Collection Vol. 1.
    ("Avengers World", "Avengers (2012) #1", None, [
        mojo(1, "23555", "22562", "2008-12-24", "20260825/1600/6354eed7-3067-4774-b69a-32f55822a409.jpg"),
        mojo(2, "23556", "22568", "2009-01-28", "20260825/1600/beb6ca12-40b9-4fff-90fc-3744969add18.jpg"),
        mojo(3, "23557", "22567", "2009-02-25", "20260825/1600/1d147048-96a9-47b0-b8f7-5b9ab24504a3.jpg"),
        mojo(4, "23558", "22571", "2009-03-25", "20260825/1600/6c9a0ca4-63a1-4145-a83f-416fb6b1d622.jpg"),
        mojo(5, "23559", "22569", "2009-04-22", "20260825/1600/fd018362-8295-4422-825d-91dad4623d3c.jpg"),
        mojo(6, "23560", "22570", "2009-05-27", "20260825/1600/c4bdb6fa-a251-490e-91c7-56e63982153e.jpg"),
    ]),
    # Anthology; Hickman wrote one of its four stories. Complete Collection Vol. 2
    # (Avengers #6-17) reprints it, so it goes just before Avengers #6.
    ("Avengers World", "Avengers (2012) #6", None, [
        issue("mc-14228", "14228", "Shang-Chi: Master of Kung Fu (2009) #1",
              "Shang-Chi: Master of Kung Fu (2009)", "2009-09-30",
              "20260825/1537/8a1bcfab-25f6-41f5-88da-517caa12256b.jpg", True, "Hickman story only"),
    ]),
    # Written by Hickman, drawn by Jim Cheung: the Infinity prologue (Free Comic Book Day, May 4 2013).
    ("Infinity", "Avengers (2012) #14", None, [
        issue("mc-36671", "36671", "Free Comic Book Day 2013 (Infinity) #1",
              "Free Comic Book Day 2013 (Infinity) (2013)", "2013-05-04",
              "20261012/0425/dd6f0da5-8a28-47c5-8c61-182816d4b2d6.jpg", False),
    ]),
    # Written by Jason Latour; released alongside Infinity #1 and #2 and collected in the Infinity TPB.
    ("Infinity", None, "Infinity (2013) #1", [
        issue("47849", "17408", "Infinity: Against the Tide Infinite Comic (2013) #1",
              "Infinity: Against the Tide Infinite Comic (2013)", "2013-08-14",
              "20260825/1546/68bf802d-ca84-45f0-8c04-3f7b4439c880.jpg", True,
              url="https://www.marvel.com/comics/issue/47849/infinity_against_the_tide_infinite_comic_2013_1"),
    ]),
    ("Infinity", None, "Infinity (2013) #2", [
        issue("47850", "17409", "Infinity: Against the Tide Infinite Comic (2013) #2",
              "Infinity: Against the Tide Infinite Comic (2013)", "2013-09-04",
              "20260825/1546/24b2e6fc-292f-4ac0-a77b-9f6c8f428a6c.jpg", True,
              url="https://www.marvel.com/comics/issue/47850/infinity_against_the_tide_infinite_comic_2013_2"),
    ]),
]


def main():
    data = json.loads(LIST.read_text(encoding="utf-8"))
    arcs = {a["name"]: a for a in data["arcs"]}
    have = {str(i["id"]) for a in data["arcs"] for i in a["issues"]}
    added = 0
    for arc_name, before, after, new in ADDITIONS:
        issues = arcs[arc_name]["issues"]
        titles = [i["title"] for i in issues]
        anchor = before or after
        if anchor not in titles:
            sys.exit(f"Anchor not found in {arc_name}: {anchor}")
        pos = titles.index(anchor) + (0 if before else 1)
        fresh = [i for i in new if i["id"] not in have]
        issues[pos:pos] = fresh
        have.update(i["id"] for i in fresh)
        added += len(fresh)
    LIST.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    total = sum(len(a["issues"]) for a in data["arcs"])
    print(f"Added {added} issues. Total now {total}.")


if __name__ == "__main__":
    main()
