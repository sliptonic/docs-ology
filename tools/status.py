#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Report the state of each page, and the pages whose source changed after the page.

    python3 tools/status.py            the table
    python3 tools/status.py --review   only the pages that need a look

A page names its sources in structure.yml. If a source file of the FreeCAD tree has a commit
that is newer than the last change of the page, the page is a candidate for a revision. This
is the signal that keeps the documentation current: a person or a writer agent takes the list
and revises the pages.
"""
import os
import re
import subprocess
import sys

import config


def last_change(repo, path):
    """The time of the last commit of a file, or of the file itself if it has no commit."""
    out = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%ct", "--", path], capture_output=True, text=True).stdout.strip()
    full = os.path.join(repo, path)
    dirty = subprocess.run(["git", "-C", repo, "status", "--porcelain", "--", path], capture_output=True, text=True).stdout.strip()
    if out and not dirty:
        return int(out)
    return int(os.path.getmtime(full)) if os.path.exists(full) else 0


def main():
    review_only = "--review" in sys.argv
    structure = config.load_structure()
    counts = {}
    rows = []
    for page in config.all_pages(structure):
        path = os.path.join(config.PAGES, page["path"])
        text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        status = re.search(r"^:page-status:[ \t]*(.*)$", text, re.M)
        status = (status.group(1).strip() if status else "missing") or "reviewed"
        counts[status] = counts.get(status, 0) + 1
        words = len(re.sub(r"^[:/\[].*$", "", text, flags=re.M).split())
        changed = last_change(config.ROOT, os.path.relpath(path, config.ROOT)) if text else 0
        newer = []
        for source in page.get("sources", []):
            if last_change(config.SOURCE, source) > changed:
                newer.append(os.path.basename(source))
        note = ""
        if status == "stub":
            note = "write"
        elif newer and status != "generated":
            note = "review: " + ", ".join(newer)
        if review_only and not note.startswith("review"):
            continue
        rows.append((page["section"], page["path"], page["form"], status, words, note))
    width = max((len(row[1]) for row in rows), default=10)
    for section, path, form, status, words, note in rows:
        print(f"{path:<{width}}  {form:<11}  {status:<9}  {words:>5}  {note}")
    total = sum(counts.values())
    print("\n" + ", ".join(f"{name}: {count}" for name, count in sorted(counts.items())) + f", total: {total}")
    facts_file = os.path.relpath(config.FACTS, config.ROOT)
    facts = subprocess.run(["git", "-C", config.ROOT, "status", "--porcelain", "--", facts_file], capture_output=True, text=True).stdout.strip()
    if facts:
        print(f"{facts_file} has changes that are not committed: the workbench changed.")


if __name__ == "__main__":
    main()
