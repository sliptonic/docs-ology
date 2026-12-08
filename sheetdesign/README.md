# Sheet Design documentation (component `sheetdesign`)

Part of Sliptonic's Documentation Test Bed: see the [README](../README.md) of the repository.
Not official FreeCAD documentation.

End-user documentation for the Sheet Design workbench prototype. The documentation has one
version, `dev`, until the workbench is in a FreeCAD release.

- `structure.yml`: the pages, their form, their goal, and their sources.
- `STYLE.md`: the style guide (ASD-STE100).
- `facts/sheetdesign.json`: commands, tooltips, icons, properties, box styles, and material
  models, from `tools/extract_facts.py`.
- `tools/extract_facts.py` and `tools/figures/`: the Sheet Design part of the tools.

The source of the workbench is on the FreeCAD branch `sheetmetal-poc`. Set `DOC_SOURCE` to a
checkout of it:

```
make facts generate figures lint status DOC_SOURCE=/path/to/src/Mod/SheetDesign
```

`make figures` makes the 3D views, the task panel captures, the diagrams, and the fold
animations (needs ffmpeg and ImageMagick).

## Not built yet

- The writer and reviewer agents (brief, draft, review, revise). `structure.yml` has the inputs
  that they need: a goal and the sources for each page.
- A manifest of the figures, and a check that each figure is current.
