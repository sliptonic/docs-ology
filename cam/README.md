# CAM documentation (component `cam`)

Part of Sliptonic's Documentation Test Bed: see the [README](../README.md) of the repository.
Not official FreeCAD documentation.

This folder on branch `main` is the CAM documentation of version 27.1 (development), against
FreeCAD `main` (27.1dev): a rewrite in the Diátaxis form. Version 26.3 is on branch `26.3`, and
the wiki snapshot is on branch `wiki`.

- `structure.yml`: the pages, their form, their goal, and their sources.
- `STYLE.md`: the style guide (ASD-STE100).
- `facts/cam.json`: the commands, the menu paths, the toolbars, the properties of each object,
  the tool bit shapes, and the post-processors, from `tools/extract_facts.py`.
- `tools/extract_facts.py`: the CAM part of the tools. It turns on the experimental and the
  OpenCamLib features for the run. The console messages of the empty test Job (for example
  "no machine configured") are normal; `facts/extract.log` says `ok` at the end.

```
make facts generate lint status
```
