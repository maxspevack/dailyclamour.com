#!/usr/bin/env python3
"""
Compare this paper's feeds and routing with the Vanilla demo's.

The Vanilla (fishwrap's demo, built from main every day) is the Daily
Clamour's dev edition. The two carry the same feed list and the same
source-to-section routing, so what a feed does there predicts what it does
here. This prints every difference and exits 1 if there is one.

Reads:
    config.py                       FEEDS, SOURCE_SECTIONS (via ast, no exec)
    fishwrap demo/masthead.toml     [feeds].urls, [source_sections]; from
                                    --masthead PATH, else fishwrap's main branch

Run: make feeds-check
     make feeds-check MASTHEAD=../fishwrap/demo/masthead.toml   (an unpushed edit)
"""
import argparse
import ast
import sys
import tomllib
import urllib.request

# The contents API, not raw.githubusercontent.com: the raw host serves a copy
# up to five minutes old, which reports a difference right after a push.
DEMO_MASTHEAD = "https://api.github.com/repos/maxspevack/fishwrap/contents/demo/masthead.toml?ref=main"


def clamour():
    with open("config.py", encoding="utf-8") as f:
        tree = ast.parse(f.read())
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in ("FEEDS", "SOURCE_SECTIONS"):
                    found[target.id] = ast.literal_eval(node.value)
    return found["FEEDS"], found["SOURCE_SECTIONS"]


def vanilla(path):
    if path:
        with open(path, "rb") as f:
            raw = f.read()
    else:
        req = urllib.request.Request(DEMO_MASTHEAD, headers={"Accept": "application/vnd.github.raw"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
    masthead = tomllib.loads(raw.decode("utf-8"))
    return masthead["feeds"]["urls"], masthead.get("source_sections", {})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--masthead", help="a local demo/masthead.toml instead of fishwrap's main branch")
    a = ap.parse_args(argv)

    feeds, routing = clamour()
    demo_feeds, demo_routing = vanilla(a.masthead)
    problems = []

    for url in sorted(set(feeds) - set(demo_feeds)):
        problems.append(f"feed here, not in the Vanilla:   {url}")
    for url in sorted(set(demo_feeds) - set(feeds)):
        problems.append(f"feed in the Vanilla, not here:   {url}")
    for key in sorted(set(routing) | set(demo_routing)):
        here, there = routing.get(key), demo_routing.get(key)
        if here != there:
            problems.append(f"routing {key!r}: here {here!r}, the Vanilla {there!r}")

    if problems:
        for p in problems:
            print(f"❌ {p}", file=sys.stderr)
        print(f"\n{len(problems)} difference(s). Change the Vanilla first, then here (OPERATIONS.md §7).", file=sys.stderr)
        return 1
    print(f"✅ feeds and routing match the Vanilla: {len(feeds)} feeds, {len(routing)} routing keys")
    return 0


if __name__ == "__main__":
    sys.exit(main())
