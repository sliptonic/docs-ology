# SPDX-License-Identifier: LGPL-2.1-or-later
"""The figure of the landing page: a folded part and its flat pattern.

    xvfb-run -a -s "-screen 0 1920x1080x24" <build>/bin/FreeCAD tools/figures/hero.py

The part is a tray with closed corners, two hems, a dimple, a louver, two holes, and a slot that
was cut in the flat pattern across a bend. The figure goes to modules/ROOT/images/index/hero.png.
"""
import os
import traceback

import FreeCAD
import FreeCADGui
import Part
from pivy import coin  # noqa: F401  The camera node needs the coin library.

V = FreeCAD.Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "modules", "ROOT", "images", "index", "hero.png")
LOG = os.path.join(ROOT, "facts", "figures.log")
STEEL = (0.52, 0.62, 0.76)
FLAT = (0.96, 0.78, 0.35)


def top_edges(shape, height, longer=30.0):
    return [
        f"Edge{index + 1}"
        for index, edge in enumerate(shape.Edges)
        if len(edge.Vertexes) == 2
        and all(abs(vertex.Point.z - height) < 1e-6 for vertex in edge.Vertexes)
        and edge.Length > longer
    ]


def line_edge(shape, axis, value, height):
    best, name = 0.0, None
    for index, edge in enumerate(shape.Edges):
        if len(edge.Vertexes) != 2 or edge.Curve.TypeId != "Part::GeomLine":
            continue
        points = [vertex.Point for vertex in edge.Vertexes]
        if all(abs(getattr(p, axis) - value) < 1e-5 and abs(p.z - height) < 1e-5 for p in points) and edge.Length > best:
            best, name = edge.Length, f"Edge{index + 1}"
    return name


def faces(shape, normals):
    names = []
    for normal in normals:
        names += [
            f"Face{index + 1}"
            for index, face in enumerate(shape.Faces)
            if face.Surface.TypeId == "Part::GeomPlane" and face.normalAt(0, 0).dot(normal) > 0.99
        ]
    return names


def main():
    FreeCAD.ParamGet("User parameter:BaseApp/Preferences/NaviCube").SetBool("ShowNaviCube", False)
    FreeCADGui.activateWorkbench("SheetDesignWorkbench")
    import SheetDesign  # noqa: F401
    import SheetDesignCommands
    import SheetDesignViewProviders

    doc = FreeCAD.newDocument("Hero")
    view = FreeCADGui.ActiveDocument.ActiveView
    view.setCameraType("Orthographic")
    try:
        view.getViewer().setEnabledNaviCube(False)
    except Exception:
        pass
    rule = SheetDesignCommands.make_rule(doc)
    rule.Thickness, rule.BendRadius, rule.KFactor = 2.0, 1.5, 0.42
    length, width, t, r, wall = 160.0, 100.0, 2.0, 1.5, 28.0

    def feature(kind, name, color=STEEL, **values):
        obj = SheetDesignViewProviders.attach(doc.addObject("SheetDesign::" + kind, name))
        for key, value in values.items():
            setattr(obj, key, value)
        doc.recompute()
        if not obj.isValid():
            raise RuntimeError(f"{name}: {obj.getStatusString()}")
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.LineWidth = 2.0
        obj.ViewObject.LineColor = (0.1, 0.12, 0.16)
        return obj

    def tool(name, shape):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shape
        obj.ViewObject.hide()
        doc.recompute()
        return obj

    outline = tool(
        "Outline",
        Part.makeCompound(
            [
                Part.makePolygon([V(0, 0, 0), V(length, 0, 0), V(length, width, 0), V(0, width, 0), V(0, 0, 0)]),
                Part.Wire(Part.makeCircle(5, V(18, 18, 0))),
                Part.Wire(Part.makeCircle(5, V(18, width - 18, 0))),
            ]
        ),
    )
    base = feature("BasePanel", "Base", Profile=outline, Rule=rule)
    walls = feature("Flange", "Walls", Edge=(base, top_edges(base.Shape, t)), Length=wall, CornerType="Overlap", CornerGap=0.3)
    top = t + r + wall
    hem = feature("Hem", "Hem", Edge=(walls, [line_edge(walls.Shape, "x", length + r + t, top)]), Type="Open", Length=9, Gap=3)
    if hem.Overlap.Value > 0:
        hem.Reversed = True
        doc.recompute()
    hem2 = feature("Hem", "Hem2", Edge=(hem, [line_edge(hem.Shape, "x", -(r + t), top)]), Type="Teardrop", Length=9, Gap=3, Reversed=hem.Reversed)
    dome = Part.makeSphere(40, V(62, 50, t - 31)).common(Part.makeBox(300, 300, 100, V(-50, -50, t)))
    dimple = feature("Form", "Dimple", Source=hem2, Tool=(tool("DimpleTool", dome), faces(dome, [V(0, 0, -1)])))
    wedge = Part.Face(Part.makePolygon([V(104, 30, t), V(128, 30, t), V(128, 30, t + 8), V(104, 30, t)])).extrude(V(0, 40, 0))
    louver = feature("Form", "Louver", Source=dimple, Tool=(tool("LouverTool", wedge), faces(wedge, [V(0, 0, -1), V(1, 0, 0)])))
    slot = tool("Slot", Part.Face(Part.makePolygon([V(140, 38, 0), V(182, 38, 0), V(182, 62, 0), V(140, 62, 0), V(140, 38, 0)])))
    part = feature("Cut", "FlatCut", Source=louver, Profile=slot, Space="Flat")
    flat = feature("FlatPattern", "FlatPattern", FLAT, Source=part)
    flat.Placement = FreeCAD.Placement(V(0, -(width + 120), 0), FreeCAD.Rotation())
    doc.recompute()
    for obj in doc.Objects:
        if obj not in (part, flat) and obj.ViewObject is not None:
            obj.ViewObject.hide()

    # The camera: from the front and above, thus the two shapes are one above the other.
    rotation = FreeCAD.Rotation(V(0, 0, 1), 28) * FreeCAD.Rotation(V(1, 0, 0), 52)
    camera = view.getCameraNode()
    camera.orientation.setValue(*rotation.Q)
    center = V(length / 2, -45, 5)
    position = center + rotation.multVec(V(0, 0, 1)) * 2000.0
    camera.position.setValue(position.x, position.y, position.z)
    camera.height.setValue(330)
    camera.focalDistance.setValue(2000.0)
    FreeCADGui.updateGui()
    view.saveImage(OUT, 1600, 1000, "White")


try:
    main()
    open(LOG, "a").write("hero: ok\n")
except Exception:
    open(LOG, "a").write(traceback.format_exc())
os._exit(0)
