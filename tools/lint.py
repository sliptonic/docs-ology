#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""The mechanical checks of STYLE.md and of the structure.

    python3 tools/lint.py [PAGE.adoc ...]

An error stops a merge: a page that is not in structure.yml, an absent attribute, an absent
heading of the skeleton, a cross-reference to a page that does not exist. A warning is a
default of STYLE.md that a page can depart from with a reason: a long sentence, a word from an
avoid list. A stub is not checked for its text.
"""
import json
import os
import re
import sys

import config

REQUIRED = (":page-form:", ":page-status:", ":description:")
HEADINGS = {
    "tutorial": ["== What you make", "== Before you start", "== Steps", "== Result"],
    "how-to": ["== Steps"],
    "explanation": ["== Overview", "== Related"],
    "reference": [],
    "command": ["== Description", "== Usage", "== Properties"],
}
#: Words that STYLE.md section 2 does not permit.
FILLER = ("simply", "just", "please", "note that", "easy", "easily", "obviously", "of course", "the user", "users")
MAX_WORDS = 25
STATUSES = ("stub", "draft", "generated", "")


def prose_lines(text):
    """The lines of a page that are sentences: no attributes, blocks, tables, or includes."""
    in_block = False
    for number, line in enumerate(text.split("\n"), 1):
        stripped = line.strip()
        if stripped in ("----", "....", "|===", "--"):
            in_block = not in_block
            continue
        if in_block or not stripped or stripped.startswith((":", "//", "include::", "image::", "[", "=", "|", ".")):
            continue
        yield number, re.sub(r"^(\*+|\.+|\d+\.)\s+", "", stripped)


def plain(line):
    line = re.sub(r"xref:[^\[]+\[([^\]]*)\]", r"\1", line)
    line = re.sub(r"(menu|btn|kbd|image):[^\[]*\[[^\]]*\]", "X", line)
    return re.sub(r"`[^`]*`", "X", line)


def check(path, structure_pages, vocabulary):
    errors, warnings = [], []
    rel = os.path.relpath(path, config.PAGES)
    text = open(path, encoding="utf-8").read()
    page = structure_pages.get(rel)
    for attribute in REQUIRED:
        if attribute not in text:
            errors.append(f"no attribute {attribute}")
    status = re.search(r"^:page-status:[ \t]*(.*)$", text, re.M)
    status = status.group(1).strip() if status else ""
    if status not in STATUSES:
        errors.append(f"page-status '{status}' is not one of stub, draft, generated, or empty")
    form = re.search(r"^:page-form:\s*(\S+)", text, re.M)
    form = form.group(1) if form else None
    if form and form not in config.FORMS + ("index",):
        errors.append(f"page-form '{form}' is not a Diataxis form")
    if page and form and form != page["form"]:
        errors.append(f"page-form is {form}, structure.yml says {page['form']}")
    for target in re.findall(r"xref:([^\[#]+\.adoc)", text):
        if not os.path.exists(os.path.join(config.PAGES, target)):
            errors.append(f"xref to a page that does not exist: {target}")
    for target in re.findall(r"include::partial\$([^\[]+)\[", text):
        if not os.path.exists(os.path.join(os.path.dirname(config.PARTIALS), target)):
            errors.append(f"include of a partial that does not exist: {target}")
    if status in ("stub", "generated"):
        return errors, warnings
    kind = "command" if page and page.get("command") else form
    for heading in HEADINGS.get(kind, []):
        if not re.search("^" + re.escape(heading) + r"\s*$", text, re.M):
            errors.append(f"no heading '{heading}' (skeleton of a {kind} page)")
    for number, line in prose_lines(text):
        clean = plain(line)
        for sentence in re.split(r"(?<=[.?!])\s+", clean):
            words = len(sentence.split())
            if words > MAX_WORDS:
                warnings.append(f"line {number}: a sentence of {words} words (maximum {MAX_WORDS})")
        lower = " " + clean.lower() + " "
        for word in FILLER:
            if re.search(r"\b" + re.escape(word) + r"\b", lower):
                warnings.append(f"line {number}: '{word}' (STYLE.md section 2)")
        for term, avoid in vocabulary.items():
            # a word inside the term itself is correct: "bit" in "Tool Bit"
            text = lower.replace(term.lower(), " ")
            for word in avoid:
                if re.search(r"\b" + re.escape(word.lower()) + r"s?\b", text):
                    warnings.append(f"line {number}: '{word}': use the term {term}")
    return errors, warnings


def main():
    structure = config.load_structure()
    pages = {page["path"]: page for page in config.all_pages(structure)}
    known = set(pages) | {section["index"] for section in structure["sections"]} | {"index.adoc"}
    vocabulary = json.load(open(config.VOCABULARY, encoding="utf-8")) if os.path.exists(config.VOCABULARY) else {}
    # Words of an avoid list that are also ordinary words of a procedure ("step", "task").
    allowed = {word.lower() for word in structure.get("lint_allow") or []}
    vocabulary = {term: [word for word in words if word.lower() not in allowed] for term, words in vocabulary.items()}
    selected = [os.path.abspath(arg) for arg in sys.argv[1:]]
    failed = 0
    on_disk = set()
    for root, _dirs, files in os.walk(config.PAGES):
        for name in sorted(files):
            if not name.endswith(".adoc"):
                continue
            path = os.path.join(root, name)
            rel = os.path.relpath(path, config.PAGES)
            on_disk.add(rel)
            if selected and path not in selected:
                continue
            errors, warnings = check(path, pages, vocabulary)
            if rel not in known:
                errors.append("the page is not in structure.yml")
            for message in errors:
                print(f"ERROR   {rel}: {message}")
            for message in warnings:
                print(f"warning {rel}: {message}")
            failed += len(errors)
    if not selected:
        for rel in sorted(known - on_disk):
            print(f"ERROR   {rel}: in structure.yml, but the file does not exist (run tools/generate.py)")
            failed += 1
    print(f"lint: {failed} errors")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
