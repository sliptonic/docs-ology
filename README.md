# CAM_DOC: FreeCAD CAM documentation, maintained by gypsy

This repository is a personal experiment by one FreeCAD contributor. It is **not** an official
FreeCAD project and does not replace the [FreeCAD wiki](https://wiki.freecad.org/CAM_Workbench).

It holds the CAM workbench documentation as a versioned set of branches. The published site is
"Sliptonic's Documentation Test Bed" (repository `sliptonic/doc-testbed`), which also has the
Sheet Design documentation.

- branch `main` — version `dev`: a rewrite in the Diátaxis form, against FreeCAD `main` (27.1dev);
- branch `26.3` (this branch) — version `26.3`: the documentation for the FreeCAD 26.3 release.
  It is the former `main` (version `DEV`), frozen on 2026-12-08. It was seeded 2026-10-01 from
  the `audit` branch of `sliptonic/freecad-cam-docs` and then maintained by gypsy. Corrections
  only;
- branch `wiki` — version `wiki-2026-08`: the wiki's CAM pages, imported mechanically from
  MediaWiki markup and labelled by import date, with the de/fr/pl translations.

`gypsy/` on this branch is the first version of the bot that maintained the former `main`. It is
kept for the record and does not run. See `gypsy/README.md`.

See [PROPOSAL.md](PROPOSAL.md) for what the experiment is trying to show and why.

## Layout

```
antora.yml                 component descriptor (differs per branch)
antora-playbook.yml        site assembly: which branches become which versions
modules/ROOT/              pages, navigation, images, partials (Antora standard layout)
supplemental-ui/           header override that puts the version selector in the header
gypsy/                     triage, lint, prompts, verdicts, bot
tools/                     wiki importer, template handlers, migration report, helpers
.github/workflows/         build, validate, deploy, pull-request previews
```

## Build locally

```
npm ci
npx antora antora-playbook.yml        # output in build/site/
```

`antora-playbook.yml` reads the `wiki` and `main` branches of this clone, so both must exist
locally (`git branch wiki origin/wiki`).

To re-run the wiki import (branch `wiki` only) you need `pandoc` and a clone of the wiki bridge
repository:

```
python3 tools/import_wiki.py --source ../FreeCAD-Documentation-Project/wiki --out modules/ROOT
```

## Licenses

- Documentation content on the `wiki` branch is imported from the FreeCAD wiki and is licensed
  [CC BY 3.0](LICENSE-CONTENT), © the FreeCAD wiki contributors. Rewritten content on `DEV` is
  CC BY 3.0 as well.
- Tooling (`tools/`, CI, UI overrides) is [LGPL-2.1-or-later](LICENSE).
