# SPDX-License-Identifier: LGPL-2.1-or-later
"""Paths and settings that the tools share.

The tools are the same for each documentation component (cam/, sheetdesign/). Run them from
the folder of the component (`cd cam && python3 ../tools/generate.py`), or set DOC_ROOT to that
folder. The settings of a component are at the top of its structure.yml:

    component: cam              Antora component name; the facts file is facts/<component>.json
    title: CAM                  the name of the workbench in the text and the navigation
    source_root: src/Mod/CAM    the workbench in the FreeCAD source tree

DOC_SOURCE selects a different source tree of the workbench. The default is
~/FreeCAD/<source_root>.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _component_root():
    root = os.environ.get("DOC_ROOT") or os.getcwd()
    root = os.path.abspath(root)
    if not os.path.exists(os.path.join(root, "structure.yml")):
        names = sorted(name for name in os.listdir(REPO) if os.path.exists(os.path.join(REPO, name, "structure.yml")))
        sys.exit(f"no structure.yml in {root}: run the tool in a component folder ({', '.join(names)}) or set DOC_ROOT")
    return root


ROOT = _component_root()
PAGES = os.path.join(ROOT, "modules", "ROOT", "pages")
PARTIALS = os.path.join(ROOT, "modules", "ROOT", "partials", "generated")
IMAGES = os.path.join(ROOT, "modules", "ROOT", "images")
NAV = os.path.join(ROOT, "modules", "ROOT", "nav.adoc")
STRUCTURE = os.path.join(ROOT, "structure.yml")
VOCABULARY = os.path.join(ROOT, "facts", "vocabulary.json")

FORMS = ("tutorial", "how-to", "reference", "explanation")


def _settings():
    text = open(STRUCTURE, encoding="utf-8").read()
    found = dict(re.findall(r"^(component|title|source_root):[ \t]*(.+?)[ \t]*$", text, re.M))
    return found.get("component", "cam"), found.get("title", "CAM"), found.get("source_root", "src/Mod/CAM")


COMPONENT, TITLE, SOURCE_ROOT = _settings()
FACTS = os.path.join(ROOT, "facts", f"{COMPONENT}.json")

#: The FreeCAD source tree of the workbench. DOC_SOURCE selects a different one.
SOURCE = os.environ.get("DOC_SOURCE", os.path.join(os.path.expanduser("~/FreeCAD"), SOURCE_ROOT))
ADR = os.path.join(SOURCE, "Roadmap", "ADR", "ADR-000.md")
ICONS = os.path.join(SOURCE, "Gui", "Resources", "icons")


def load_structure():
    import yaml

    with open(STRUCTURE, encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    for section in data["sections"]:
        groups = section.get("groups") or [{"title": None, "pages": section.get("pages", [])}]
        section["groups"] = groups
        for group in groups:
            for page in group["pages"]:
                page.setdefault("form", section["form"])
                page["section"] = section["id"]
    return data


def all_pages(structure):
    for section in structure["sections"]:
        for group in section["groups"]:
            for page in group["pages"]:
                yield page


def slug(text):
    text = re.sub(r"\s*\(.*?\)\s*", " ", text)
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
