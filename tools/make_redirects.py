#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 sliptonic <shopinthewoods@gmail.com>
"""Make redirect pages for the old site of a content repository.

Before the test bed, CAM_DOC and SheetDesign_DOC published their own sites. This tool reads the
HTML files of the old gh-pages branch and writes, for each one, a page that sends the reader to
the same page on the test bed. Put the result on the gh-pages branch of the old repository.

    python3 tools/make_redirects.py --repo ../CAM_DOC --out build/redirects/CAM_DOC \\
        --map cam/DEV/=cam/26.3/ --map cam/wiki-2026-08/=cam/wiki/ --keep 'pr-'

A --map OLD=NEW changes the start of a path (applied in sequence, first match wins). A path
with no map keeps its path below the new base. A path that starts with a --keep prefix gets no
redirect (for example the pull-request previews).
"""
import argparse
import html
import os
import subprocess

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved to Sliptonic's Documentation Test Bed</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<meta name="robots" content="noindex">
<script>location.replace({js} + location.hash)</script>
</head>
<body>
<p>This page moved to <a href="{url}">{url}</a>.</p>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="clone of the content repository")
    parser.add_argument("--ref", default="origin/gh-pages")
    parser.add_argument("--out", required=True)
    parser.add_argument("--base", default="https://sliptonic.github.io/doc-testbed/")
    parser.add_argument("--map", action="append", default=[], help="OLD=NEW path prefix")
    parser.add_argument("--keep", action="append", default=[], help="path prefix without a redirect")
    args = parser.parse_args()

    maps = [item.split("=", 1) for item in args.map]
    names = subprocess.run(
        ["git", "-C", args.repo, "ls-tree", "-r", "--name-only", args.ref], capture_output=True, text=True, check=True
    ).stdout.split("\n")
    count = 0
    for name in names:
        if not name.endswith(".html") or any(name.startswith(prefix) for prefix in args.keep):
            continue
        target = name
        for old, new in maps:
            if name.startswith(old):
                target = new + name[len(old):]
                break
        if target == "index.html":
            target = ""
        url = args.base + target
        path = os.path.join(args.out, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(TEMPLATE.format(url=html.escape(url, quote=True), js=repr(url)))
        count += 1
    with open(os.path.join(args.out, ".nojekyll"), "w") as handle:
        handle.write("")
    print(f"{count} redirect pages in {args.out}")


if __name__ == "__main__":
    main()
