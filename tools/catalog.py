"""Catalog: check rigs.json and build the README's rig tables from it.

Usage:
  python3 tools/catalog.py --check   check rigs.json, and that the README's tables match it
  python3 tools/catalog.py --write   check rigs.json, then rewrite the README's tables

The tables sit between the two marker lines in README.md. Everything outside them is hand-written.
Exit 0: ok, or written. Exit 1: the README's tables are stale. Exit 2: rigs.json is invalid, or usage error.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIGS = os.path.join(ROOT, "rigs.json")
README = os.path.join(ROOT, "README.md")

START = "<!-- rigs:start (built by tools/catalog.py from rigs.json; do not edit by hand) -->"
END = "<!-- rigs:end -->"

GROUPS = ("ai-captains", "community")
JOBS = ("content", "leads-and-sales", "research", "writing", "video", "job-search", "business-ops", "learning")
AUDIENCES = ("owner", "agency", "builder")
SETUPS = ("easy", "medium", "hard")
KEYS = ("id", "name", "repo", "group", "made_by", "upstream", "job", "does", "for", "audiences", "setup", "needs",
        "quick_start", "license")
TEXT_LIMITS = {"does": 90, "for": 60}
MONEY = ("$", "€", "£", "price", "discount")
SETUP_WORDS = {"easy": "Easy", "medium": "Medium", "hard": "Harder"}


class Invalid(Exception):
    pass


def load(path=RIGS):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate(data):
    """Return the rigs, or raise Invalid naming the first problem."""
    if not isinstance(data, dict) or set(data) != {"rigs"} or not isinstance(data["rigs"], list):
        raise Invalid('rigs.json must be {"rigs": [...]}')
    seen = set()
    for i, rig in enumerate(data["rigs"]):
        where = f"rig {i + 1}"
        if not isinstance(rig, dict):
            raise Invalid(f"{where}: not an object")
        missing = [k for k in KEYS if k not in rig]
        extra = [k for k in rig if k not in KEYS]
        if missing or extra:
            raise Invalid(f"{where}: missing {missing}, unknown {extra}")
        where = f"rig {rig['id']!r}"
        for k in ("id", "name", "repo", "does", "for"):
            if not isinstance(rig[k], str) or not rig[k].strip():
                raise Invalid(f"{where}: {k} must be a non-empty string")
        if rig["id"] in seen:
            raise Invalid(f"{where}: duplicate id")
        seen.add(rig["id"])
        if not rig["repo"].startswith("https://github.com/"):
            raise Invalid(f"{where}: repo must be a https://github.com/ link")
        if rig["group"] not in GROUPS:
            raise Invalid(f"{where}: group must be one of {GROUPS}")
        if rig["group"] == "community":
            if not (isinstance(rig["made_by"], str) and rig["made_by"].strip()):
                raise Invalid(f"{where}: a community rig names its maker in made_by")
            if not (isinstance(rig["upstream"], str) and rig["upstream"].startswith("https://github.com/")):
                raise Invalid(f"{where}: a community rig links its maker's original in upstream")
        elif rig["made_by"] is not None or rig["upstream"] is not None:
            raise Invalid(f"{where}: made_by and upstream are only for community rigs")
        if rig["job"] not in JOBS:
            raise Invalid(f"{where}: job must be one of {JOBS}")
        if not isinstance(rig["audiences"], list) or not rig["audiences"] or \
                any(a not in AUDIENCES for a in rig["audiences"]):
            raise Invalid(f"{where}: audiences must be a non-empty list from {AUDIENCES}")
        if rig["setup"] not in SETUPS:
            raise Invalid(f"{where}: setup must be one of {SETUPS}")
        for k in ("needs", "quick_start"):
            if not isinstance(rig[k], list) or not rig[k] or any(not isinstance(s, str) or not s for s in rig[k]):
                raise Invalid(f"{where}: {k} must be a non-empty list of strings")
        if rig["license"] is not None and not isinstance(rig["license"], str):
            raise Invalid(f"{where}: license must be a string or null")
        for k, limit in TEXT_LIMITS.items():
            if len(rig[k]) > limit:
                raise Invalid(f"{where}: {k} is {len(rig[k])} characters, the limit is {limit}")
        for k in ("name", "does", "for"):
            low = rig[k].lower()
            if any(m in low for m in MONEY):
                raise Invalid(f"{where}: {k} mentions money; this repo names no prices")
    return data["rigs"]


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ")


def tables(rigs):
    """The generated block, markers included."""
    own = [r for r in rigs if r["group"] == "ai-captains"]
    community = [r for r in rigs if r["group"] == "community"]
    out = [START, "", "### AI Captains Rigs", "",
           "| Rig | What It Does | Who It's For | Setup |", "|---|---|---|---|"]
    for r in own:
        out.append(f"| [{cell(r['name'])}]({r['repo']}) | {cell(r['does'])} | {cell(r['for'])} | "
                   f"{SETUP_WORDS[r['setup']]} |")
    if community:
        out += ["", "### Community Picks", "",
                "Made by other builders. We keep a copy in our account; the credit and the original are theirs.", "",
                "| Rig | What It Does | Who It's For | Made By | Setup |", "|---|---|---|---|---|"]
        for r in community:
            out.append(f"| [{cell(r['name'])}]({r['repo']}) | {cell(r['does'])} | {cell(r['for'])} | "
                       f"[{cell(r['made_by'])}]({r['upstream']}) | {SETUP_WORDS[r['setup']]} |")
    out += ["", END]
    return "\n".join(out)


def rebuild(readme_text, rigs):
    """README text with the block between the markers replaced."""
    if readme_text.count(START) != 1 or readme_text.count(END) != 1:
        raise Invalid("README.md must hold each marker line exactly once")
    head, rest = readme_text.split(START, 1)
    _, tail = rest.split(END, 1)
    return head + tables(rigs) + tail


def main(argv):
    if argv not in (["--check"], ["--write"]):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        rigs = validate(load())
        with open(README, encoding="utf-8") as f:
            current = f.read()
        built = rebuild(current, rigs)
    except (Invalid, json.JSONDecodeError, OSError) as e:
        print(f"catalog: {e}", file=sys.stderr)
        return 2
    if argv == ["--write"]:
        if built != current:
            with open(README, "w", encoding="utf-8") as f:
                f.write(built)
            print(f"catalog: README.md rebuilt ({len(rigs)} rigs)")
        else:
            print(f"catalog: README.md already current ({len(rigs)} rigs)")
        return 0
    if built != current:
        print("catalog: README.md is stale; run python3 tools/catalog.py --write", file=sys.stderr)
        return 1
    print(f"catalog: ok ({len(rigs)} rigs)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
