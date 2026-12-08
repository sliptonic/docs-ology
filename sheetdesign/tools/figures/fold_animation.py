# SPDX-License-Identifier: LGPL-2.1-or-later
"""The frames of the fold animations: a part between flat and folded, as the Fold State shows it.

    xvfb-run -a -s "-screen 0 1920x1080x24" <build>/bin/FreeCAD tools/figures/fold_animation.py

The frames go to build/frames/<name>/NNN.png. `make figures` makes a GIF file from each folder.
The states come from SheetDesignFold, thus the animation shows what the Flat Pattern panel shows.
"""
import os
import traceback

import FreeCAD
import FreeCADGui
import Part
from pivy import coin  # noqa: F401  The camera node needs the coin library.

V = FreeCAD.Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRAMES = os.path.join(ROOT, "build", "frames")
LOG = open(os.path.join(ROOT, "facts", "figures.log"), "a")
BOARD = (0.78, 0.62, 0.42)
QUICK = os.environ.get("FIGURES_QUICK") == "1"

FreeCAD.ParamGet("User parameter:BaseApp/Preferences/NaviCube").SetBool("ShowNaviCube", False)
FreeCADGui.activateWorkbench("SheetDesignWorkbench")
import SheetDesign  # noqa: E402,F401
import SheetDesignBoxStyles  # noqa: E402
import SheetDesignCommands  # noqa: E402
import SheetDesignFold  # noqa: E402

doc = FreeCAD.newDocument("Fold")
view = FreeCADGui.ActiveDocument.ActiveView
view.setCameraType("Orthographic")
try:
    view.getViewer().setEnabledNaviCube(False)
except Exception:
    pass
board = SheetDesignCommands.make_rule(doc)
board.Thickness, board.BendRadius, board.KFactor = 4.0, 0.0, 0.5


def ease(x):
    import math

    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, x)))


def animation(name, style, size, steps, in_sequence, yaw=(20.0, 55.0), pitch=(38.0, 58.0), hold=(8, 14), width=900, height=560):
    """Fold a box style from flat to folded and save one picture for each state."""
    piece = SheetDesignBoxStyles.STYLES[style](4.0, *size)[0]
    tag = name.replace("-", "")
    folded = SheetDesignBoxStyles.fold(doc, board, piece, tag)
    for suffix in ("Blank", "Scores"):
        doc.getObject(tag + suffix).ViewObject.hide()
    flat = doc.addObject("SheetDesign::FlatPattern", tag + "Flat")
    flat.Source = folded
    doc.recompute()
    if not folded.isValid() or not flat.isValid():
        raise RuntimeError(f"{name}: {folded.getStatusString()} {flat.getStatusString()}")
    LOG.write(f"  {name}: {SheetDesignFold.message(flat) or 'no coupled folds'}\n")
    if QUICK:
        steps, hold = 6, (1, 1)
    shapes = [SheetDesignFold.shape(flat, index / steps, in_sequence, False)[0] for index in range(steps + 1)]
    preview = doc.addObject("Part::Feature", tag + "Preview")
    preview.Shape = shapes[0]
    preview.ViewObject.ShapeColor = BOARD
    preview.ViewObject.LineWidth = 1.5
    preview.ViewObject.LineColor = (0.1, 0.12, 0.16)
    for obj in doc.Objects:
        if obj.ViewObject is not None:
            obj.ViewObject.Visibility = obj is preview
    states = [0] * hold[0] + list(range(steps + 1)) + [steps] * hold[1]
    target = os.path.join(FRAMES, name)
    os.makedirs(target, exist_ok=True)
    for old in os.listdir(target):
        os.remove(os.path.join(target, old))
    camera = view.getCameraNode()
    total = len(states) - 1

    def frame(number):
        """The rotation of a frame, the center of its shape, and the view height that it needs."""
        s = ease(number / total)
        rotation = FreeCAD.Rotation(V(0, 0, 1), yaw[0] + (yaw[1] - yaw[0]) * s) * FreeCAD.Rotation(V(1, 0, 0), pitch[0] + (pitch[1] - pitch[0]) * s)
        box = shapes[states[number]].BoundBox
        right, up = rotation.multVec(V(1, 0, 0)), rotation.multVec(V(0, 1, 0))
        corners = [V(x, y, z) for x in (box.XMin, box.XMax) for y in (box.YMin, box.YMax) for z in (box.ZMin, box.ZMax)]
        wide = max(c.dot(right) for c in corners) - min(c.dot(right) for c in corners)
        high = max(c.dot(up) for c in corners) - min(c.dot(up) for c in corners)
        return rotation, box.Center, max(high, wide * height / width) * 1.12, s

    # The view goes in slowly from the size of the blank to the size of the folded part. It is
    # never smaller than a state needs.
    first, last = frame(0)[2], frame(total)[2]
    for number in range(len(states)):
        rotation, center, need, s = frame(number)
        preview.Shape = shapes[states[number]]
        doc.recompute()
        camera.orientation.setValue(*rotation.Q)
        position = center + rotation.multVec(V(0, 0, 1)) * 4000.0
        camera.position.setValue(position.x, position.y, position.z)
        camera.height.setValue(max(need, first + (last - first) * s))
        camera.focalDistance.setValue(4000.0)
        FreeCADGui.updateGui()
        view.saveImage(os.path.join(target, f"{number:03d}.png"), width, height, "White")
    preview.ViewObject.hide()
    LOG.write(f"  {name}: {len(states)} frames\n")


def run(name, *args, **kwargs):
    try:
        animation(name, *args, **kwargs)
        LOG.write(f"fold animation {name}: ok\n")
    except Exception:
        LOG.write(f"fold animation {name}: FAILED\n{traceback.format_exc()}\n")
    LOG.flush()


# The landing page: a tray with a cover folds score by score.
run("fold-tray", "0427 Roll End Tray with Locking Cover", (300.0, 200.0, 150.0), 72, True)
# The fold check page: a bellows box. The scores of each end fold together (coupled folds).
run("fold-coupled", "0226 Bellows Style Top and Bottom Container", (300.0, 200.0, 150.0), 60, True)
LOG.close()
os._exit(0)
