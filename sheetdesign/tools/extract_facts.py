# SPDX-License-Identifier: LGPL-2.1-or-later
"""Read the facts of the Sheet Design workbench from a running FreeCAD.

    xvfb-run -a <build>/bin/FreeCAD tools/extract_facts.py

The script runs in FreeCAD. It writes facts/sheetdesign.json: the commands (menu text, tooltip,
icon, toolbar), the properties of each feature, the properties of a Sheet Rule, the box styles,
and the material models. tools/generate.py makes the reference content from that file. The file
is in the repository, thus a change of the workbench shows as a change of the file.
"""
import json
import os
import subprocess
import traceback

import FreeCAD
import FreeCADGui

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "facts", "sheetdesign.json")
LOG = os.path.join(ROOT, "facts", "extract.log")


def value_text(obj, name):
    try:
        value = getattr(obj, name)
    except Exception:
        return ""
    if value is None:
        return ""
    if hasattr(value, "UserString"):
        return value.UserString
    if isinstance(value, float):
        return f"{value:g}"
    if isinstance(value, (list, tuple)):
        return ", ".join(str(item) for item in value) if len(value) <= 6 else f"{len(value)} values"
    if hasattr(value, "Name") and hasattr(value, "TypeId"):
        return value.Label
    text = str(value)
    return text if len(text) <= 60 else ""


def properties(obj, groups=None):
    """The properties of an object that a user sees in the property editor."""
    rows = []
    for name in obj.PropertiesList:
        group = obj.getGroupOfProperty(name)
        if groups is not None and group not in groups:
            continue
        status = obj.getPropertyStatus(name)
        kinds = obj.getTypeOfProperty(name)
        if "Hidden" in kinds or "Hidden" in status:
            continue
        row = {
            "name": name,
            "type": obj.getTypeIdOfProperty(name).replace("App::Property", "").replace("Part::Property", ""),
            "group": group,
            "doc": obj.getDocumentationOfProperty(name),
            "default": value_text(obj, name),
            "read_only": "ReadOnly" in kinds or "ReadOnly" in status,
            "output": "Output" in kinds or "Output" in status,
        }
        try:
            values = obj.getEnumerationsOfProperty(name)
            if values:
                row["values"] = list(values)
        except Exception:
            pass
        rows.append(row)
    return rows


def main():
    FreeCADGui.activateWorkbench("SheetDesignWorkbench")
    import Materials
    import SheetDesign  # noqa: F401
    import SheetDesignBoxStyles
    import SheetDesignCommands
    import SheetDesignViewProviders

    module = os.path.dirname(os.path.abspath(SheetDesignCommands.__file__))
    source = os.environ.get("DOC_SOURCE", os.environ.get("SHEETDESIGN_SOURCE", ""))
    commit = ""
    if source:
        commit = subprocess.run(
            ["git", "-C", source, "log", "-1", "--format=%h %cs", "--", "."], capture_output=True, text=True
        ).stdout.strip()
    facts = {
        "freecad": ".".join(FreeCAD.Version()[0:3]),
        "source_commit": commit,
    }

    # Commands, in the sequence of the menu.
    workbench = FreeCADGui.activeWorkbench()
    toolbar = set(workbench.getToolbarItems().get("Sheet Design", []))
    commands = []
    for name in SheetDesignCommands.register():
        info = FreeCADGui.Command.get(name).getInfo()
        commands.append(
            {
                "name": name,
                "menu": info["menuText"],
                "tooltip": info["toolTip"],
                "icon": os.path.basename(info["pixmap"]) + ".svg",
                "toolbar": name in toolbar,
            }
        )
    facts["commands"] = commands

    # Features: the properties of the group "Sheet Design" of each type.
    doc = FreeCAD.newDocument("Facts")
    features = {}
    for type_name in sorted(SheetDesignViewProviders.ICONS):
        obj = doc.addObject(type_name, "Feature")
        features[type_name] = {
            "icon": SheetDesignViewProviders.ICONS[type_name] + ".svg",
            "properties": properties(obj, groups={"Sheet Design"}),
        }
        doc.removeObject(obj.Name)
    facts["features"] = features

    # The Sheet Rule: all the properties that the command adds.
    rule = SheetDesignCommands.make_rule(doc)
    facts["features"]["SheetRule"] = {"icon": "SheetDesign_Rule.svg", "properties": properties(rule)}

    # The Box Style Catalog.
    styles = []
    for title, function in SheetDesignBoxStyles.STYLES.items():
        code, _, label = title.partition(" ")
        pieces = function(4.0, 300.0, 200.0, 150.0)
        styles.append(
            {"code": code, "name": label, "pieces": [piece.name for piece in pieces], "scores": sum(len(piece.lines) for piece in pieces)}
        )
    facts["box_styles"] = styles

    # The material models for sheet parts.
    models = []
    for uuid, model in Materials.ModelManager().Models.items():
        if model.Name not in ("SheetForming", "SheetBendData"):
            continue
        rows = []
        for name, prop in model.Properties.items():
            row = {"name": name, "display": prop.DisplayName or name, "type": prop.Type, "units": prop.Units or "", "doc": " ".join(prop.Description.split())}
            columns = [
                {"name": column.DisplayName or column.Name, "type": column.Type, "units": column.Units or "", "doc": " ".join(column.Description.split())}
                for column in prop.Columns
            ]
            if columns:
                row["columns"] = columns
            rows.append(row)
        models.append({"name": model.Name, "uuid": uuid, "doc": " ".join(model.Description.split()), "properties": rows})
    facts["material_models"] = sorted(models, key=lambda item: item["name"], reverse=True)

    FreeCAD.closeDocument(doc.Name)
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump(facts, handle, indent=1, ensure_ascii=False, sort_keys=False)
        handle.write("\n")


try:
    main()
    open(LOG, "w").write("ok\n")
except Exception:
    open(LOG, "w").write(traceback.format_exc())
os._exit(0)
