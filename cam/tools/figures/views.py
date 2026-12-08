# SPDX-License-Identifier: LGPL-2.1-or-later
"""The 3D figures of the CAM documentation: models, stock, and toolpaths.

    xvfb-run -a -s "-screen 0 1920x1080x24" <build>/bin/FreeCAD tools/figures/views.py

Each figure is one function with its own Job; all Jobs are in one document. The image goes to
modules/ROOT/images/<page>/<what>.png. FIGURES=hero,first_job runs only those functions.
"""
import os
import traceback

import FreeCAD
import FreeCADGui
import Part
from pivy import coin  # noqa: F401  The camera node needs the coin library.

V = FreeCAD.Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMAGES = os.path.join(ROOT, "modules", "ROOT", "images")
LOG = open(os.path.join(ROOT, "facts", "figures.log"), "a")
PART, STOCK = (0.62, 0.68, 0.76), (0.96, 0.78, 0.35)
#: The toolpath colors: the feed moves in a dark green, the rapid moves in red.
FEED, RAPID = (0.05, 0.45, 0.15), (0.85, 0.15, 0.10)

FreeCAD.ParamGet("User parameter:BaseApp/Preferences/NaviCube").SetBool("ShowNaviCube", False)
PREFS = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/Mod/CAM")
PREFS.SetBool("EnableExperimentalFeatures", True)
FreeCADGui.activateWorkbench("CAMWorkbench")
import Path.Main.Gui.Job as JobGui  # noqa: E402


def log(text):
    LOG.write(text + "\n")
    LOG.flush()


# ------------------------------------------------------------------------------ scene helpers

def new_job(name, shape, extent=1.0):
    """A document with one part and its Job. The Stock is larger by extent on each side."""
    doc = FreeCAD.ActiveDocument or FreeCAD.newDocument("Figures")
    part = doc.addObject("Part::Feature", name)
    part.Shape = shape
    doc.recompute()
    job = JobGui.Create([part], openTaskPanel=False)
    for axis in ("X", "Y"):
        setattr(job.Stock, f"ExtXneg".replace("X", axis), extent)
        setattr(job.Stock, f"ExtXpos".replace("X", axis), extent)
    job.Stock.ExtZneg, job.Stock.ExtZpos = 0.0, extent
    tc = job.Tools.Group[0]
    tc.HorizFeed, tc.VertFeed, tc.SpindleSpeed = 600, 200, 10000
    doc.recompute()
    part.ViewObject.hide()
    model = job.Model.Group[0]
    color(model, PART)
    job.Stock.ViewObject.ShapeColor = STOCK
    job.Stock.ViewObject.Transparency = 80
    job.Stock.ViewObject.DisplayMode = "Shaded"
    return doc, job, model


def color(obj, rgb):
    """The color of a solid. ShapeAppearance wins over ShapeColor in FreeCAD 1.x."""
    material = FreeCAD.Material()
    material.DiffuseColor = rgb
    obj.ViewObject.ShapeAppearance = [material]
    obj.ViewObject.LineColor = (0.15, 0.17, 0.2)
    obj.ViewObject.LineWidth = 1


def faces(obj, test):
    return [f"Face{index + 1}" for index, face in enumerate(obj.Shape.Faces) if test(face)]


def flat_at(z):
    return lambda face: face.Surface.TypeId == "Part::GeomPlane" and abs(face.normalAt(0, 0).z) > 0.99 and abs(face.CenterOfMass.z - z) < 1e-6


def holes(face):
    return face.Surface.TypeId == "Part::GeomCylinder"


def operation(job, module_name, name, base=None, **values):
    module = __import__(f"Path.Op.{module_name}", fromlist=["Create"])
    gui = __import__(f"Path.Op.Gui.{module_name}", fromlist=["Command"])
    import Path.Op.Gui.Base as OpGui

    obj = module.Create(name, parentJob=job)
    # The view provider of the operation GUI: without it, the 3D view does not show the toolpath.
    obj.ViewObject.Proxy = OpGui.ViewProvider(obj.ViewObject, gui.Command.res)
    if base:
        obj.Base = [(job.Model.Group[0], base)]
    for key, value in values.items():
        setattr(obj, key, value)
    job.Document.recompute()
    style(obj)
    log(f"  {name}: {len(obj.Path.Commands)} commands")
    return obj


def style(obj):
    view = obj.ViewObject
    for key, value in (("NormalColor", FEED), ("RapidColor", RAPID), ("LineWidth", 2)):
        if hasattr(view, key):
            setattr(view, key, value)


def dressup(base, kind):
    """A dressup on an operation: Tags, Dogbone, or LeadInOut."""
    if kind == "Tags":
        import Path.Dressup.Gui.Tags as gui
        import Path.Dressup.Tags as module

        obj = module.Create(base)
        obj.ViewObject.Proxy = gui.PathDressupTagViewProvider(obj.ViewObject)
    elif kind == "Dogbone":
        import Path.Dressup.Gui.DogboneII as module

        obj = module.Create(base)
    else:
        import Path.Dressup.Gui.LeadInOut as module

        obj = module.Create(base, mode=2)
    base.Document.recompute()
    base.ViewObject.hide()
    style(obj)
    log(f"  {obj.Name}: {len(obj.Path.Commands)} commands")
    return obj


def shoot(path, job, yaw=30, pitch=55, margin=1.15, stock=True, extra=(), focus=None, see_through=0):
    """Save a picture of the Job: the model, as an option the Stock, and the toolpaths."""
    doc = job.Document
    # All figures are in one document: a second document gives an empty capture under xvfb.
    FreeCADGui.Selection.clearSelection()
    view = FreeCADGui.getDocument(doc.Name).ActiveView
    view.setCameraType("Orthographic")
    try:
        view.getViewer().setEnabledNaviCube(False)
    except Exception:
        pass
    job.Stock.ViewObject.Visibility = stock
    # Show only the model, the Stock, and the toolpaths: not the tool bit bodies and the groups.
    shown = {job.Model.Group[0].Name, job.Stock.Name} | {op.Name for op in job.Operations.Group if op.ViewObject.Visibility}
    shown |= {obj.Name for obj in extra}
    for obj in doc.Objects:
        if obj.ViewObject is not None and obj.Name not in shown and obj.ViewObject.Visibility:
            obj.ViewObject.Visibility = False
    # A hidden group hides its content: show the wanted objects after the others are hidden.
    for name in shown:
        doc.getObject(name).ViewObject.Visibility = True
    job.Stock.ViewObject.Visibility = stock
    color(job.Model.Group[0], PART)
    job.Model.Group[0].ViewObject.Transparency = see_through
    box = FreeCAD.BoundBox()
    for obj in [job.Model.Group[0]] + ([job.Stock] if stock else []) + list(extra):
        box.add(obj.Shape.BoundBox)
    for op in job.Operations.Group:
        if op.ViewObject.Visibility and op.Path.Commands:
            box.add(op.Path.BoundBox)
    if focus is not None:
        box = focus
    rotation = FreeCAD.Rotation(V(0, 0, 1), yaw) * FreeCAD.Rotation(V(1, 0, 0), pitch)
    right, up = rotation.multVec(V(1, 0, 0)), rotation.multVec(V(0, 1, 0))
    corners = [V(x, y, z) for x in (box.XMin, box.XMax) for y in (box.YMin, box.YMax) for z in (box.ZMin, box.ZMax)]
    wide = max(c.dot(right) for c in corners) - min(c.dot(right) for c in corners)
    high = max(c.dot(up) for c in corners) - min(c.dot(up) for c in corners)
    width, height = 1400, 800
    camera = view.getCameraNode()
    camera.orientation.setValue(*rotation.Q)
    position = box.Center + rotation.multVec(V(0, 0, 1)) * 3000.0
    camera.position.setValue(position.x, position.y, position.z)
    camera.height.setValue(max(high, wide * height / width) * margin)
    camera.focalDistance.setValue(3000.0)
    # The clipping planes of the camera before can cut the model: set them for this view.
    camera.nearDistance.setValue(1000.0)
    camera.farDistance.setValue(5000.0)
    view.setAxisCross(False)
    FreeCADGui.updateGui()
    target = os.path.join(IMAGES, path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    view.saveImage(target, width, height, "White")



def run(function):
    log(f"{function.__name__}")
    try:
        function()
        log("  ok")
    except Exception:
        log(f"  FAILED\n{traceback.format_exc()}")


# ------------------------------------------------------------------------------ models

def plate_with_pocket():
    """The plate of the first tutorial: 100 x 60 x 10 mm, with a pocket 40 x 20 x 5 mm."""
    return Part.makeBox(100, 60, 10).cut(Part.makeBox(40, 20, 5, V(30, 20, 5)))


def bracket():
    """A plate with rounded corners, a pocket, and four holes."""
    plate = Part.makeBox(120, 80, 12)
    vertical = [e for e in plate.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99]
    plate = plate.makeFillet(8.0, vertical)
    pocket = Part.makeBox(56, 32, 6, V(32, 24, 6))
    pocket_edges = [e for e in pocket.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99]
    plate = plate.cut(pocket.makeFillet(5.0, pocket_edges))
    for x, y in ((12, 12), (108, 12), (12, 68), (108, 68)):
        plate = plate.cut(Part.makeCylinder(3.0, 12, V(x, y, 0)))
    return plate.removeSplitter()


# ------------------------------------------------------------------------------ figures

def first_job():
    """The result of the first tutorial: the pocket and the outline of the plate."""
    doc, job, model = new_job("FirstJob", plate_with_pocket())
    operation(job, "PocketShape", "Pocket_Shape", faces(model, flat_at(5)))
    operation(job, "Profile", "Profile")
    shoot("tutorials/first-job/result.png", job)


def hero():
    """The landing page: a part in its Stock with a pocket, holes, and an outline with tags."""
    doc, job, model = new_job("Hero", bracket(), 2.0)
    operation(job, "Adaptive", "Adaptive", faces(model, flat_at(6)))
    operation(job, "Drilling", "Drilling", faces(model, holes)[:4])
    profile = operation(job, "Profile", "Profile")
    dressup(profile, "Tags")
    shoot("index/hero.png", job, 25, 58)


def outline():
    doc, job, model = new_job("Outline", bracket())
    operation(job, "Profile", "Profile")
    shoot("how-to/cut-an-outline/result.png", job, stock=False)


def tags():
    doc, job, model = new_job("Tags", bracket())
    dressup(operation(job, "Profile", "Profile"), "Tags")
    shoot("how-to/hold-the-part-with-tags/result.png", job, 20, 70, stock=False)


def lead_in_out():
    """The start of the outline: the arc into the material and the arc out of it."""
    doc, job, model = new_job("Lead", plate_with_pocket())
    lead = dressup(operation(job, "Profile", "Profile"), "LeadInOut")
    center = first_arc(lead)
    shoot("how-to/enter-and-leave-the-material/result.png", job, 0, 0, 1.0, stock=False,
          focus=FreeCAD.BoundBox(center.x - 14, center.y - 8, 0, center.x + 14, center.y + 8, 10))


def first_arc(obj):
    """The end point of the first arc move of a toolpath: the place of a lead or a dogbone."""
    for command in obj.Path.Commands:
        if command.Name in ("G2", "G02", "G3", "G03"):
            return V(command.Parameters.get("X", 0), command.Parameters.get("Y", 0), 0)
    raise RuntimeError(f"{obj.Name}: no arc")


def pocket():
    doc, job, model = new_job("Pocket", plate_with_pocket())
    operation(job, "PocketShape", "Pocket_Shape", faces(model, flat_at(5)))
    shoot("how-to/clear-a-pocket/result.png", job, stock=False)


def patterns():
    """The clearing patterns of Pocket Shape, and Adaptive, side by side, from the top."""
    for pattern in ("Offset", "ZigZag", "Adaptive"):
        doc, job, model = new_job("Pattern" + pattern, Part.makeBox(60, 40, 10).cut(Part.makeBox(50, 30, 5, V(5, 5, 5))))
        floor = faces(model, flat_at(5))
        if pattern == "Adaptive":
            operation(job, "Adaptive", "Adaptive", floor)
        else:
            op = operation(job, "PocketShape", "Pocket_Shape", floor)
            for key in ("OffsetPattern", "ClearingPattern"):
                if hasattr(op, key):
                    setattr(op, key, pattern)
            doc.recompute()
        shoot(f"explanation/clearing/{pattern.lower()}.png", job, 0, 0, 1.08, stock=False)


def holes_figure():
    doc, job, model = new_job("Holes", bracket())
    operation(job, "Drilling", "Drilling", faces(model, holes)[:4])
    shoot("how-to/drill-holes/result.png", job, 25, 70, stock=False, see_through=55)


def facing():
    doc, job, model = new_job("Facing", plate_with_pocket(), 3.0)
    operation(job, "MillFacing", "MillFacing")
    shoot("how-to/face-the-stock/result.png", job)


def stock():
    doc, job, model = new_job("Stock", bracket(), 5.0)
    shoot("how-to/define-stock/stock.png", job)


def dogbone():
    doc, job, model = new_job("Dogbone", Part.makeBox(80, 60, 10).cut(Part.makeBox(40, 30, 5, V(20, 15, 5))))
    profile = operation(job, "Profile", "Profile", faces(model, flat_at(5)), Side="Inside")
    dressup(profile, "Dogbone")
    shoot("how-to/square-inside-corners/result.png", job, 0, 0, 1.0, stock=False,
          focus=FreeCAD.BoundBox(17.5, 37.5, 0, 31.5, 45.5, 10))


ONLY = os.environ.get("FIGURES", "").split(",") if os.environ.get("FIGURES") else None
for function in (first_job, hero, outline, tags, lead_in_out, pocket, patterns, holes_figure, facing, stock, dogbone):
    if ONLY and function.__name__ not in ONLY:
        continue
    run(function)
LOG.close()
os._exit(0)
