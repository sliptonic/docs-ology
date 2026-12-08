# FreeCAD Sheet Design documentation

End-user documentation for the Sheet Design workbench prototype. It is an Antora site, modelled on
the FreeCAD CAM documentation project (`CAM_DOC`) and its maintenance pipeline (gypsy).

The aim: the documentation keeps itself current with the workbench as much as possible, and a
person guides the structure.

Site: https://sliptonic.github.io/doc-testbed/sheetdesign/dev/ (part of "Sliptonic's Documentation Test Bed",
which the hub repository `sliptonic/doc-testbed` assembles. It is not official FreeCAD
documentation.)

A push to `main` checks the build and asks the hub to rebuild (`.github/workflows/docs.yml`). The job has no FreeCAD, thus the facts, the generated content, and the figures are in the repository. Run `make facts generate figures` on a computer with a build of the workbench before a push.

The tools (`tools/config.py`, `generate.py`, `lint.py`, `status.py`) are the same as in `CAM_DOC`. The settings of the workbench are at the top of `structure.yml` (`component`, `title`, `source_root`). Only `tools/extract_facts.py` and `tools/figures/` are specific to the workbench.

## Who owns what

| Part | Owner | File |
|---|---|---|
| Which pages exist, their sequence, their Diátaxis form, their goal | A person | `structure.yml` |
| Style and language | A person | `STYLE.md` |
| Facts of the workbench: commands, tooltips, icons, properties, box styles, material models | The workbench | `facts/sheetdesign.json`, read from a FreeCAD that runs |
| Vocabulary | ADR-000 of the workbench | `reference/glossary.adoc`, `facts/vocabulary.json` |
| Navigation, section lists, stubs, infoboxes, property lists | `tools/generate.py` | `modules/ROOT/nav.adoc`, `modules/ROOT/partials/generated/` |
| The text of the pages | A person or a writer agent | `modules/ROOT/pages/` |

## The four forms

The documentation follows Diátaxis. Each page has one form:

- `tutorials/`: lessons for a new user.
- `how-to/`: steps for one task.
- `reference/`: facts. Most of it is generated.
- `explanation/`: background (the navigation calls it "Concepts").

## Commands

```
make facts      # read the facts from FreeCAD (needs a build of the workbench and xvfb)
make generate   # navigation, stubs, generated reference content
make figures    # 3D views, task panel captures, and diagrams, from tools/figures/*.py
make lint       # the mechanical checks of STYLE.md and of the structure
make status     # the state of each page, and the pages whose source changed
make site       # build the site into build/site (needs `npm ci` one time)
make all        # facts, generate, lint, site
```

`FREECAD` selects the FreeCAD program. `DOC_SOURCE` selects the source tree of the
workbench. The defaults are `~/FreeCAD/build/bin/FreeCAD` and `~/FreeCAD/src/Mod/SheetDesign`.

## How the documentation stays current

1. **The workbench changes.** `make facts` reads the new commands and properties. The change shows
   as a difference in `facts/sheetdesign.json`.
2. **`make generate`** writes the generated reference content again. A new command needs one entry
   in `structure.yml`. The tool then makes its page with the infobox and the property list.
3. **`make status`** lists the pages whose source files have a newer commit than the page. Each
   page names its sources in `structure.yml`.
4. **A person or a writer agent** revises the pages of that list. A page starts from its `goal` in
   `structure.yml` and from the source files.
5. **`make lint`** and the site build check the result.

## How to add or move a page

1. Add an entry to `structure.yml`, in the section of its form.
2. Run `make generate`. The tool makes a stub and puts the page in the navigation.
3. Write the page. Set `:page-status: draft`.

To move a page, change its `path` in `structure.yml` and move the file.

## Not built yet

- The writer and reviewer agents of gypsy (brief, draft, review, revise). `structure.yml` has the
  inputs that they need: a goal and the sources for each page.
- A manifest of the figures, and a check that each figure is current.
- Versions and translations. The documentation has one version, `dev`, until the workbench is in a
  FreeCAD release.
