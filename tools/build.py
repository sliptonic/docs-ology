#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 sliptonic <shopinthewoods@gmail.com>
"""Build the test bed site.

The English site goes to build/site/. Each language of the CAM wiki snapshot gets one more site
at build/site/<lang>/ (the per-language-site pattern). Only the `wiki` branch of CAM_DOC has
translations, thus a language site reads only that branch.

    python3 tools/build.py [--fetch] [--local] [--base-url URL] [--langs de,fr,pl]

--local   read the sibling clones ../CAM_DOC and ../SheetDesign_DOC in place of GitHub. Antora
          reads the local branches of a clone, and the working tree of the branch that is
          checked out.
--fetch   fetch the remote repositories again (CI).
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
CAM = "https://github.com/sliptonic/CAM_DOC.git"
LOCAL = {
    CAM: os.path.join(os.path.dirname(ROOT), "CAM_DOC"),
    "https://github.com/sliptonic/SheetDesign_DOC.git": os.path.join(os.path.dirname(ROOT), "SheetDesign_DOC"),
}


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--langs", default=",".join(DEFAULT_LANGS))
    parser.add_argument("--playbook", default=os.path.join(ROOT, "antora-playbook.yml"))
    parser.add_argument("--local", action="store_true")
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    langs = [lang for lang in args.langs.split(",") if lang]

    with open(args.playbook, encoding="utf-8") as handle:
        base = yaml.safe_load(handle)
    if args.base_url:
        base["site"]["url"] = args.base_url
    elif args.local:
        base["site"].pop("url", None)  # relative links, so the site opens from the disk
    if args.local:
        for source in base["content"]["sources"]:
            if source["url"] in LOCAL:
                source["url"] = LOCAL[source["url"]]
    base_url = base["site"].get("url")
    env = {"SITE_LANGS": ",".join(langs)}

    run(write("playbook-en.yml", base), args.fetch, env)

    for lang in langs:
        playbook = copy.deepcopy(base)
        if base_url:
            playbook["site"]["url"] = f"{base_url}/{lang}"
        playbook["site"]["start_page"] = "cam::index.adoc"
        sources = []
        for source in playbook["content"]["sources"]:
            if source["url"] in (CAM, LOCAL[CAM]):
                source["branches"] = ["wiki"]
                source["start_path"] = f"l10n/{lang}"
                source.pop("edit_url", None)
                sources.append(source)
        playbook["content"]["sources"] = sources
        # the language site has only the wiki snapshot of CAM
        playbook["antora"]["extensions"] = [
            ext for ext in playbook["antora"]["extensions"] if "default-version" not in str(ext.get("require", ext))
        ]
        playbook["output"]["dir"] = f"./build/site/{lang}"
        run(write(f"playbook-{lang}.yml", playbook), args.fetch, dict(env, SITE_LANG=lang))
    print("built: en" + "".join(f", {lang}" for lang in langs))


if __name__ == "__main__":
    main()
