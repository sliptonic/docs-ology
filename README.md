# doc-testbed: Sliptonic's Documentation Test Bed

A personal test bed for versioned FreeCAD workbench documentation. It is **not** official FreeCAD
documentation, and the FreeCAD project does not maintain it. For the official documentation, use
the [FreeCAD wiki](https://wiki.freecad.org/).

Site: https://sliptonic.github.io/doc-testbed/

## What is here

This repository has the landing pages, the site build, and the user interface. The
documentation is in the content repositories:

| Repository | Component | Versions (branch: version) |
|---|---|---|
| [CAM_DOC](https://github.com/sliptonic/CAM_DOC) | `cam` | `main`: dev, `26.3`: 26.3 (default), `wiki`: wiki-2026-08 |
| [SheetDesign_DOC](https://github.com/sliptonic/SheetDesign_DOC) | `sheetdesign` | `main`: dev |

The aim is one repository with all the documentation. Until then, the hub reads the content
repositories, and the content repositories share the same tools (`structure.yml`, `make facts
generate lint status`).

```
antora-playbook.yml        the sources and the versions of the site
antora.yml, modules/       the landing component (ROOT): the home page and the about page
lib/default-version.js     Antora extension: the default version and the order of the versions
supplemental-ui/           header (version and language selectors, "not official" mark), CSS
tools/build.py             builds the English site and one site for each wiki language
tools/make_redirects.py    redirect pages for the old sites of the content repositories
.github/workflows/site.yml build and deploy to gh-pages
```

## Build locally

```
npm ci
python3 tools/build.py --local     # reads ../CAM_DOC and ../SheetDesign_DOC; output in build/site/
```

The clones must have the local branches that the playbook names (`wiki`, `26.3`, `main` in
CAM_DOC). Antora reads the working tree of the branch that is checked out.

## Publish

A push to `main` here, a `repository_dispatch` of type `content-changed`, the daily schedule,
or a manual run builds the site and deploys it to `gh-pages`. The content repositories send the
dispatch after a push when they have the secret `HUB_DISPATCH_TOKEN` (a fine-grained token with
"Contents: read and write" on this repository).

## Old URLs

The content repositories published their own sites before. `tools/make_redirects.py` makes a
redirect page for each old page:

```
python3 tools/make_redirects.py --repo ../CAM_DOC --out build/redirects/CAM_DOC \
    --map cam/DEV/=cam/26.3/ --keep pr-
python3 tools/make_redirects.py --repo ../SheetDesign_DOC --out build/redirects/SheetDesign_DOC \
    --map sheetdesign/DEV/=sheetdesign/dev/
```

Put each result on the `gh-pages` branch of its repository. Keep the `pr-<n>/` folders of
CAM_DOC: the pull-request previews stay there.

## Licenses

- Content: [CC BY 3.0](LICENSE-CONTENT).
- Tools, UI overrides, CI: [LGPL-2.1-or-later](LICENSE).
