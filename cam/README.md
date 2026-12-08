# CAM_DOC: FreeCAD CAM documentation (test bed)

This repository is a personal experiment by one FreeCAD contributor. It is **not** an official
FreeCAD project and does not replace the [FreeCAD wiki](https://wiki.freecad.org/CAM_Workbench).

The published site is "Sliptonic's Documentation Test Bed", which the hub repository
[sliptonic/doc-testbed](https://github.com/sliptonic/doc-testbed) assembles. The hub also has the
Sheet Design documentation. The aim is one repository with all the documentation. Until then,
each workbench has its own content repository.

See [PROPOSAL.md](PROPOSAL.md) for what the experiment tries to show and why.

## Versions

Each version is one branch. The `version` key of the `antora.yml` of the branch names it.

| Branch | Version | Content |
|---|---|---|
| `main` | `dev` (Development) | A rewrite in the Diátaxis form, against FreeCAD `main` (27.1dev). |
| `26.3` | `26.3` | The documentation for the FreeCAD 26.3 release. Corrections only. |
| `wiki` | `wiki-2026-08` | The CAM pages of the FreeCAD wiki, imported 2026-08-22, with de/fr/pl. It does not change. |

The `26.3` branch keeps the first version of gypsy, the bot that maintained it, for the record.
The wiki importer is on the `wiki` branch.

## Who owns what (branch `main`)

| Part | Owner | File |
|---|---|---|
| Which pages exist, their sequence, their Diátaxis form, their goal, their sources | A person | `structure.yml` |
| Style and language (ASD-STE100) | A person | `STYLE.md` |
| Facts of the workbench: commands, menus, tooltips, icons, properties, tool shapes, post-processors | The workbench | `facts/cam.json`, read from a FreeCAD that runs |
| Vocabulary | ADR-000 of the workbench | `reference/glossary.adoc`, `facts/vocabulary.json` |
| Navigation, section lists, stubs, infoboxes, property lists, data pages | `tools/generate.py` | `modules/ROOT/nav.adoc`, `modules/ROOT/partials/generated/`, generated pages |
| The text of the pages | A person or a writer agent | `modules/ROOT/pages/` |

The tools are the same as in SheetDesign_DOC. The settings of the workbench are at the top of
`structure.yml` (`component`, `title`, `source_root`). Only `tools/extract_facts.py` is
specific to the workbench.

## The four forms

- `tutorials/`: lessons for a new user.
- `how-to/`: steps for one task.
- `reference/`: facts. Most of it is generated.
- `explanation/`: background (the navigation calls it "Concepts").

## Commands

```
make facts      # read the facts from FreeCAD (needs a FreeCAD build and xvfb)
make generate   # navigation, stubs, generated reference content
make lint       # the mechanical checks of STYLE.md and of the structure
make status     # the state of each page, and the pages whose source changed
make site       # build the CAM versions alone into build/site (needs `npm ci` one time)
```

`FREECAD` selects the FreeCAD program. `DOC_SOURCE` selects the source tree of the workbench.
The defaults are `~/FreeCAD/build/bin/FreeCAD` and `~/FreeCAD/src/Mod/CAM`.

`make site` reads the `wiki`, `26.3`, and `main` branches of this clone, thus all three must
exist locally (`git branch wiki origin/wiki`, `git branch 26.3 origin/26.3`).

## How the documentation stays current

1. `make facts` reads the commands and the properties again. A change of the workbench shows as
   a difference in `facts/cam.json`.
2. `make generate` writes the generated content again. A new command needs one entry in
   `structure.yml`.
3. `make status` lists the pages whose source files have a newer commit than the page.
4. A person or a writer agent revises the pages of that list, from the `goal` and the `sources`
   of each page in `structure.yml`.
5. `make lint` and the site build check the result.

This loop is the interface for a later writer and reviewer agent (a new gypsy).

## CI

A push to `main`, `26.3`, or `wiki` checks the build and asks the hub to rebuild
(secret `HUB_DISPATCH_TOKEN`). A pull request gets a preview at
`https://sliptonic.github.io/CAM_DOC/pr-<n>/`, with a rendered diff.

## Licenses

- Documentation content is licensed [CC BY 3.0](LICENSE-CONTENT). The content of the `wiki`
  branch is © the FreeCAD wiki contributors.
- Tooling (`tools/`, CI, UI overrides) is [LGPL-2.1-or-later](LICENSE).
