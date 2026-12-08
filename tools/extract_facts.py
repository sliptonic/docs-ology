# SPDX-License-Identifier: LGPL-2.1-or-later
"""Read the facts of the CAM workbench from a running FreeCAD.

    xvfb-run -a <build>/bin/FreeCAD tools/extract_facts.py

The script runs in FreeCAD. It writes facts/cam.json: the commands (menu text, tooltip, icon,
menu path, toolbar), the properties of each document object that a command makes, the tool bit
shapes, and the post-processors. tools/generate.py makes the reference content from that file.
The file is in the repository, thus a change of the workbench shows as a change of the file.

The script turns on the experimental features and the OpenCamLib features for the run, thus
the facts have all the commands. The Makefile starts FreeCAD with an empty user folder.
"""
import glob
import json
import os
import re
import subprocess
import traceback

import FreeCAD
import FreeCADGui

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "facts", "cam.json")
LOG = os.path.join(ROOT, "facts", "extract.log")
MESSAGES = []
#: Properties that the source makes visible with setEditorMode(name, <not the constant 2>).
SHOWN = set()


def shown_properties(source):
    names = set()
    for path in glob.glob(os.path.join(source, "**", "*.py"), recursive=True):
        text = open(path, encoding="utf-8", errors="replace").read()
        for name, mode in re.findall(r'setEditorMode\(\s*["\'](\w+)["\']\s*,\s*([^)]+?)\s*\)', text):
            if mode != "2":
                names.add(name)
    return names

#: Properties that each document object has. They are not facts of the workbench.
COMMON = {"Label", "Label2", "Placement", "ExpressionEngine", "Visibility", "Proxy", "Shape", "Path"}


def note(text):
    MESSAGES.append(text)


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
        return ""  # a link to a different object of this test document
    text = str(value)
    return text if len(text) <= 60 else ""


def properties(obj):
    """The properties of an object that a user sees in the property editor."""
    rows = []
    for name in obj.PropertiesList:
        if name in COMMON:
            continue
        group = obj.getGroupOfProperty(name)
        status = obj.getPropertyStatus(name)
        kinds = obj.getTypeOfProperty(name)
        if "Hidden" in kinds:
            continue
        row = {
            "name": name,
            "type": obj.getTypeIdOfProperty(name).replace("App::Property", "").replace("Part::Property", ""),
            "group": group,
            "doc": " ".join(obj.getDocumentationOfProperty(name).split()),
            "default": value_text(obj, name),
            "read_only": "ReadOnly" in kinds or "ReadOnly" in status,
            "output": "Output" in kinds or "Output" in status,
        }
        if "Hidden" in status:
            # The editor mode hides it now. It is conditional (an operation shows it when a
            # different property changes) only if the source also shows it somewhere.
            # Otherwise it is internal.
            if name not in SHOWN:
                continue
            row["conditional"] = True
        try:
            values = obj.getEnumerationsOfProperty(name)
            if values:
                row["values"] = list(values)
        except Exception:
            pass
        rows.append(row)
    return rows


def menu_paths():
    """The menu path of each command, from the menu bar of the main window."""
    paths = {}
    by_text = {}
    for name in FreeCADGui.listCommands():
        if not name.startswith("CAM_"):
            continue
        try:
            text = FreeCADGui.Command.get(name).getInfo()["menuText"].replace("&", "")
        except Exception:
            continue
        by_text.setdefault(text, []).append(name)

    def walk(menu, trail):
        for action in menu.actions():
            text = action.text().replace("&", "")
            if action.menu():
                walk(action.menu(), trail + [text])
            elif action.objectName().startswith("CAM_"):
                # FreeCAD gives the action of a command the name of the command
                paths.setdefault(action.objectName(), trail)
            elif text:
                for name in by_text.get(text, []):
                    paths.setdefault(name, trail)

    window = FreeCADGui.getMainWindow()
    for action in window.menuBar().actions():
        if action.menu() and action.text().replace("&", "") == "CAM":
            walk(action.menu(), ["CAM"])
    return paths


def commands():
    workbench = FreeCADGui.activeWorkbench()
    on_toolbar = {}
    for toolbar, items in workbench.getToolbarItems().items():
        for item in items:
            on_toolbar.setdefault(item, toolbar)
    # A command in a drop-down group of a toolbar: getAction() of the group gives its actions,
    # with the menu text but no command name. "Array" is two commands; the one that has its
    # own toolbar button is not the one in the group.
    texts = {}
    for name in FreeCADGui.listCommands():
        if name.startswith("CAM_"):
            texts.setdefault(FreeCADGui.Command.get(name).getInfo()["menuText"].replace("&", ""), []).append(name)
    direct = set(on_toolbar)
    for group, toolbar in list(on_toolbar.items()):
        try:
            actions = FreeCADGui.Command.get(group).getAction()
        except Exception:
            continue
        if len(actions) < 2:
            continue
        for action in actions:
            candidates = [name for name in texts.get(action.text().replace("&", ""), []) if name not in direct]
            if len(candidates) == 1:
                on_toolbar.setdefault(candidates[0], toolbar)
    paths = menu_paths()
    rows = []
    for name in sorted(FreeCADGui.listCommands()):
        if not name.startswith("CAM_"):
            continue
        info = FreeCADGui.Command.get(name).getInfo()
        pixmap = info.get("pixmap") or ""
        rows.append(
            {
                "name": name,
                "menu": info["menuText"].replace("&", ""),
                "tooltip": " ".join(info["toolTip"].split()).rstrip("."),
                "icon": os.path.splitext(os.path.basename(pixmap))[0] + ".svg" if pixmap else "",
                "menu_path": paths.get(name, []),
                "toolbar": on_toolbar.get(name, ""),
            }
        )
    return rows


def features():
    import Path.Main.Job as Job
    import Path.Main.Workplane as Workplane
    import Path.Tool.Controller as Controller

    doc = FreeCAD.newDocument("Facts")
    box = doc.addObject("Part::Box", "Box")
    doc.recompute()
    job = Job.Create("Job", [box])
    doc.recompute()
    found = {"Job": properties(job)}
    if getattr(job, "Stock", None) is not None:
        found["Stock"] = properties(job.Stock)
    try:
        found["Workplane"] = properties(Workplane.createWorkplane(job))
    except Exception as error:
        note(f"Workplane: {error}")
    tc = job.Tools.Group[0] if job.Tools.Group else Controller.Create()
    found["ToolController"] = properties(tc)
    if getattr(tc, "Tool", None) is not None:
        found["ToolBit"] = properties(tc.Tool)
    try:
        import Path.Main.Gui.Fixture as Fixture

        fixture = doc.addObject("Path::FeaturePython", "Fixture")
        Fixture.Fixture(fixture)
        found["Fixture"] = properties(fixture)
    except Exception as error:
        note(f"Fixture: {error}")

    operations = {
        "Profile": "Profile",
        "Pocket_Shape": "PocketShape",
        "Pocket3D": "Pocket",
        "MillFacing": "MillFacing",
        "Helix": "Helix",
        "Adaptive": "Adaptive",
        "Slot": "Slot",
        "Drilling": "Drilling",
        "ThreadMilling": "ThreadMilling",
        "Engrave": "Engrave",
        "Deburr": "Deburr",
        "Vcarve": "Vcarve",
        "Surface": "Surface",
        "Waterline": "Waterline",
        "PlanarSurface": "PlanarSurface",
        "RotarySurface": "RotarySurface",
        "Flute": "Flute",
        "Custom": "Custom",
        "Probe": "Probe",
    }
    base = None
    for key, module_name in operations.items():
        try:
            module = __import__(f"Path.Op.{module_name}", fromlist=["Create"])
            obj = module.Create(key, parentJob=job)
            found[key] = properties(obj)
            if key == "Profile":
                base = obj
        except Exception as error:
            note(f"operation {key}: {error!r}")

    for key in ("Comment", "Stop"):
        try:
            module = __import__(f"Path.Op.Gui.{key}", fromlist=["x"])
            obj = doc.addObject("Path::FeaturePython", key)
            getattr(module, key)(obj)
            found[key] = properties(obj)
        except Exception as error:
            note(f"{key}: {error!r}")

    doc.recompute()  # a dressup needs the toolpath of its base operation
    dressups = {
        "DressupArray": ("Path.Dressup.Array", "Create"),
        "DressupPathBoundary": ("Path.Dressup.Boundary", "Create"),
        "DressupDogbone": ("Path.Dressup.DogboneII", "Create"),
        "DressupTag": ("Path.Dressup.Tags", "Create"),
        "DressupAxisMap": ("Path.Dressup.Gui.AxisMap", None),
        "DressupDragKnife": ("Path.Dressup.Gui.Dragknife", None),
        "DressupLeadInOut": ("Path.Dressup.Gui.LeadInOut", None),
        "DressupMirror": ("Path.Dressup.Gui.Mirror", None),
        "DressupPlungeMilling": ("Path.Dressup.Gui.PlungeMilling", None),
        "DressupRampEntry": ("Path.Dressup.Gui.RampEntry", None),
        "DressupZCorrect": ("Path.Dressup.Gui.ZCorrect", None),
    }
    for key, (module_name, create) in dressups.items():
        if base is None:
            note("no Profile: the dressups are not read")
            break
        try:
            module = __import__(module_name, fromlist=["x"])
            if create:
                obj = getattr(module, create)(base, key)
            else:
                obj = doc.addObject("Path::FeaturePython", key)
                try:
                    module.ObjectDressup(obj, base)
                except TypeError:
                    module.ObjectDressup(obj)
            found[key] = properties(obj)
        except Exception as error:
            note(f"dressup {key}: {error!r}")

    FreeCAD.closeDocument(doc.Name)
    return {key: {"properties": rows} for key, rows in found.items()}


def tool_shapes():
    import Path.Tool.shape.models as models  # noqa: F401
    from Path.Tool.shape.models.base import ToolBitShape

    def subclasses(cls):
        for sub in cls.__subclasses__():
            yield sub
            yield from subclasses(sub)

    rows = []
    for cls in sorted(set(subclasses(ToolBitShape)), key=lambda item: item.name):
        if not getattr(cls, "name", "") or cls.name == "Custom":
            continue
        try:
            schema = cls.schema()
        except Exception as error:
            note(f"shape {cls.name}: {error!r}")
            continue
        rows.append(
            {
                "name": cls.name,
                "parameters": [
                    {"name": name, "label": label, "type": kind.replace("App::Property", "")}
                    for name, (label, kind) in sorted(schema.items())
                ],
            }
        )
    return rows


def post_processors(source):
    rows = []
    for path in sorted(glob.glob(os.path.join(source, "Path", "Post", "scripts", "*_post.py"))):
        name = os.path.basename(path)[: -len("_post.py")]
        text = open(path, encoding="utf-8").read()
        match = re.search(r'tooltip=translate\(\s*"[^"]*",\s*"([^"]+)"', text) or re.search(
            r'TOOLTIP\s*=\s*"""\s*(.+?)(?:\n\s*\n|""")', text, re.S
        )
        rows.append(
            {
                "name": name,
                # Preferences.classifyPostProcessor: POST_TYPE of the module, else legacy
                "type": "machine" if re.search(r'^POST_TYPE\s*=\s*["\']machine["\']', text, re.M) else "legacy",
                "description": " ".join(match.group(1).split()) if match else "",
            }
        )
    return rows


def main():
    prefs = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/Mod/CAM")
    prefs.SetBool("EnableExperimentalFeatures", True)
    prefs.SetBool("EnableAdvancedOCLFeatures", True)
    FreeCADGui.activateWorkbench("CAMWorkbench")

    source = os.environ.get("DOC_SOURCE", os.path.expanduser("~/FreeCAD/src/Mod/CAM"))
    commit = subprocess.run(
        ["git", "-C", source, "log", "-1", "--format=%h %cs", "--", "."], capture_output=True, text=True
    ).stdout.strip()
    facts = {"freecad": ".".join(FreeCAD.Version()[0:3]), "source_commit": commit}
    SHOWN.update(shown_properties(source))
    facts["commands"] = commands()
    facts["features"] = features()
    facts["tool_shapes"] = tool_shapes()
    facts["post_processors"] = post_processors(source)
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump(facts, handle, indent=1, ensure_ascii=False, sort_keys=False)
        handle.write("\n")


try:
    main()
    open(LOG, "w").write("ok\n" + "".join(line + "\n" for line in MESSAGES))
except Exception:
    open(LOG, "w").write(traceback.format_exc() + "".join(line + "\n" for line in MESSAGES))
os._exit(0)
