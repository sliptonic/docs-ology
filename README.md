# docs-ology: Sliptonic's Documentation Test Bed

A personal test bed for FreeCAD workbench documentation. It is **not** official FreeCAD
documentation, and the FreeCAD project does not maintain it. For the official documentation, use
the [FreeCAD wiki](https://wiki.freecad.org/).

Site: https://sliptonic.github.io/docs-ology/

This one repository has the whole experiment: the site, the documentation sets, and the tools.
See [PROPOSAL.md](PROPOSAL.md) for what the experiment tries to show and why.

## Layout

```
antora-playbook.yml        the components and the versions of the site
home/                      component ROOT: the test bed pages (home, about)
cam/                       component cam: the CAM documentation
sheetdesign/               component sheetdesign: the Sheet Design documentation
tools/                     shared: build, generate, lint, status, render_diff, make_redirects
lib/default-version.js     Antora extension: the default version and the order of the versions
supplemental-ui/           header (About, Repository, FreeCAD wiki; version and language
                           selectors; "not official" mark), left navigation with one section
                           for each documentation set, CSS
.github/workflows/         build, deploy, pull-request previews
```

## Versions

A version of the site is the documentation for one FreeCAD version, and it is one branch. The
header has one version selector for the whole site. The `version` key of the `antora.yml` in
each component folder of a branch names the version; all components of a branch have the same
version.

| Branch | Version | Components |
|---|---|---|
| `main` | `27.1` (27.1 (development)) | `cam` (Diátaxis rewrite), `sheetdesign` (prototype workbench); `home/` is on `main` only and has no version |
| `26.3` | `26.3` (the default version; corrections only) | `cam` |
| `wiki` | `wiki` (Wiki (Aug 2026), the imported wiki snapshot with de/fr/pl; does not change) | `cam` |

When FreeCAD 27.1 is released: make a branch `27.1` from `main` without `home/` and `tools/`,
remove `prerelease` and "(development)" from its `antora.yml` files, set the next development
version on `main`, and add the branch to `antora-playbook.yml`, to the `order` of the
default-version extension, and to the workflow. Copy `.github/workflows/rebuild.yml` from `26.3`
to the new branch: GitHub runs a push workflow from the pushed branch, and this file starts the
site workflow on `main`.

`26.3` keeps the first version of gypsy, the bot that maintained it, for the record. The wiki
importer is on `wiki`.

## A documentation set (branch main)

| Part | Owner | File (in the component folder) |
|---|---|---|
| Which pages exist, their sequence, their Diátaxis form, their goal, their sources | A person | `structure.yml` |
| Style and language (ASD-STE100) | A person | `STYLE.md` |
| Facts of the workbench: commands, menus, tooltips, icons, properties | The workbench | `facts/<component>.json`, from a FreeCAD that runs |
| Vocabulary | ADR-000 of the workbench | `reference/glossary.adoc`, `facts/vocabulary.json` |
| Navigation, section lists, stubs, infoboxes, property lists, data pages | `tools/generate.py` | `modules/ROOT/nav.adoc`, `modules/ROOT/partials/generated/`, generated pages |
| The text of the pages | A person or a writer agent | `modules/ROOT/pages/` |

The settings of a set are at the top of its `structure.yml` (`component`, `title`,
`source_root`, `lint_allow`). Only `<component>/tools/extract_facts.py` and
`<component>/tools/figures/` are specific to a workbench.

The four forms: `tutorials/`, `how-to/`, `reference/`, `explanation/` (the navigation calls it
"Concepts").

## Commands

```
npm ci                      # one time
make site                   # the whole site, all versions and languages, into build/site/
make site-en                # English only

make -C cam facts           # read the facts from FreeCAD (needs a FreeCAD build and xvfb)
make -C cam generate        # navigation, stubs, generated reference content
make -C cam lint            # the mechanical checks of STYLE.md and of the structure
make -C cam status          # the state of each page, and the pages whose source changed
make -C sheetdesign figures # the figures from scripts
```

`FREECAD` selects the FreeCAD program. `DOC_SOURCE` selects the source tree of the workbench
(default `~/FreeCAD/<source_root>`). The Sheet Design source is on the FreeCAD branch
`sheetmetal-poc`.

The local build reads the branches of this clone, thus `26.3` and `wiki` must exist locally.
Antora reads the working tree of the branch that is checked out.

## How a documentation set stays current

1. `make facts` reads the commands and the properties again. A change of the workbench shows as
   a difference in `facts/<component>.json`.
2. `make generate` writes the generated content again. A new command needs one entry in
   `structure.yml`.
3. `make status` lists the pages whose source files have a newer commit than the page.
4. A person or a writer agent revises the pages of that list, from the `goal` and the `sources`
   of each page in `structure.yml`.
5. `make lint` and the site build check the result.

This loop is the interface for a later writer and reviewer agent (a new gypsy).

## CI and publish

A push to `main`, `26.3`, or `wiki` builds the whole site and deploys it to
`gh-pages`. A pull request gets a preview at `https://sliptonic.github.io/docs-ology/pr-<n>/`,
with a rendered diff (`changes.html`) and the lint result in a comment.

## Old URLs

The repositories CAM_DOC and SheetDesign_DOC published their own sites before this repository
took their content. `tools/make_redirects.py` makes a redirect page for each old page:

```
python3 tools/make_redirects.py --repo ../CAM_DOC --out build/redirects/CAM_DOC \
    --map cam/DEV/=cam/26.3/ --map cam/wiki-2026-08/=cam/wiki/ \
    --map de/cam/wiki-2026-08/=de/cam/wiki/ --map fr/cam/wiki-2026-08/=fr/cam/wiki/ \
    --map pl/cam/wiki-2026-08/=pl/cam/wiki/ --keep pr-
python3 tools/make_redirects.py --repo ../SheetDesign_DOC --out build/redirects/SheetDesign_DOC \
    --map sheetdesign/DEV/=sheetdesign/27.1/
```

Put each result on the `gh-pages` branch of the old repository, then archive it.

## Licenses

- Content: [CC BY 3.0](LICENSE-CONTENT). The content of the wiki snapshot is © the FreeCAD wiki
  contributors.
- Tools, UI overrides, CI: [LGPL-2.1-or-later](LICENSE).
