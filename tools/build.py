#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 sliptonic <shopinthewoods@gmail.com>
"""Build the test bed site.

The English site goes to build/site/. Each language of the CAM wiki snapshot gets one more site
at build/site/<lang>/ (the per-language-site pattern). Only the branch wiki has
translations, thus a language site reads only that branch.

    python3 tools/build.py [--local] [--fetch] [--base-url URL] [--langs de,fr,pl] [--pr-base BRANCH]

--local     relative links, so the site opens from the disk.
--pr-base   a pull request build: the checked-out content (HEAD) replaces BRANCH, the branch
            that the pull request targets. Branch main must exist locally.
--only-base with --pr-base: build the committed branches only, with BRANCH as it is committed (the
            'before' side of tools/render_diff.py).

Antora reads the local branches of this clone (26.3, wiki) and the working tree of the
branch that is checked out. In CI, make the branches local first.
"""
import argparse
import copy
import os
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_LANGS = ["de", "fr", "pl"]
WIKI = "wiki"


def run(playbook, fetch, env_extra):
    cmd = ["npx", "antora", "--stacktrace"]
    if fetch:
        cmd.append("--fetch")
    cmd.append(playbook)
    result = subprocess.run(cmd, cwd=ROOT, env=dict(os.environ, **env_extra))
    if result.returncode != 0:
        sys.exit(result.returncode)


def write(name, playbook):
    # at the root: the relative paths of the playbook (., ./lib, ./supplemental-ui) stay correct
    path = os.path.join(ROOT, f"build-{name}")
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(playbook, handle, sort_keys=False)
    return path


def as_list(value):
    return list(value) if isinstance(value, list) else [value]


def pull_request(playbook, base, only_base):
    """Put HEAD (the pull request) in place of the base branch, or build the base branch only."""
    sources = []
    for source in playbook["content"]["sources"]:
        branches = ["main" if branch == "HEAD" else branch for branch in as_list(source["branches"])]
        if only_base:
            # Keep the other versions: pages on the base branch link to them (home -> 26.3@cam).
            source["branches"] = branches
            source["worktrees"] = False  # the committed branches, not the checked-out files
        else:
            source["branches"] = ["HEAD" if branch == base else branch for branch in branches]
        sources.append(source)
    playbook["content"]["sources"] = sources


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--langs", default=",".join(DEFAULT_LANGS))
    parser.add_argument("--playbook", default=os.path.join(ROOT, "antora-playbook.yml"))
    parser.add_argument("--local", action="store_true")
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--pr-base", default=None)
    parser.add_argument("--only-base", action="store_true")
    parser.add_argument("--out", default=None, help="output folder (default build/site)")
    args = parser.parse_args()
    langs = [lang for lang in args.langs.split(",") if lang]

    with open(args.playbook, encoding="utf-8") as handle:
        base = yaml.safe_load(handle)
    if args.base_url:
        base["site"]["url"] = args.base_url
    elif args.local:
        base["site"].pop("url", None)
    if args.pr_base:
        pull_request(base, args.pr_base, args.only_base)
        base["site"]["title"] += " (pull request preview)"
    if args.only_base and base["site"]["start_page"].startswith("ROOT::") and args.pr_base != "main":
        base["site"].pop("start_page")
    out = args.out or base["output"]["dir"]
    base["output"]["dir"] = out
    base_url = base["site"].get("url")
    env = {"SITE_LANGS": ",".join(langs)}

    run(write("playbook-en.yml", base), args.fetch, env)

    wiki_ref = "HEAD" if args.pr_base == WIKI and not args.only_base else WIKI
    for lang in langs:
        if args.only_base:
            break
        playbook = copy.deepcopy(base)
        if base_url:
            playbook["site"]["url"] = f"{base_url}/{lang}"
        playbook["site"]["start_page"] = "cam::index.adoc"
        source = copy.deepcopy(base["content"]["sources"][0])
        source["branches"] = [wiki_ref]
        source.pop("start_paths", None)
        source["start_path"] = f"cam/l10n/{lang}"
        source.pop("edit_url", None)
        playbook["content"]["sources"] = [source]
        # the language site has only the wiki snapshot of CAM
        playbook["antora"]["extensions"] = [
            ext for ext in playbook["antora"]["extensions"] if "default-version" not in str(ext.get("require", ext))
        ]
        playbook["output"]["dir"] = f"{out}/{lang}"
        run(write(f"playbook-{lang}.yml", playbook), args.fetch, dict(env, SITE_LANG=lang))
    print("built: en" + "".join(f", {lang}" for lang in ([] if args.only_base else langs)))


if __name__ == "__main__":
    main()
