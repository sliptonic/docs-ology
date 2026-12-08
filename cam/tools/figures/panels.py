# SPDX-License-Identifier: LGPL-2.1-or-later
"""The task panel captures of the CAM documentation.

    xvfb-run -a -s "-screen 0 1920x1080x24" <build>/bin/FreeCAD tools/figures/panels.py

For each command of structure.yml that opens a task panel, the script runs the command on a
sample part and saves the panel to modules/ROOT/images/reference/commands/<page>/panel.png.
An operation panel has tabs: the script saves the Operation tab as panel.png, and the shared
tabs of some operations as <tab>.png (for example profile/heights.png).

A command that opens a modal dialog does not stop the script: a timer closes the dialog and
writes its title to the log. FIGURES=CAM_Profile,CAM_Job runs only those commands.
"""
import os
import re
import traceback

import FreeCAD
import FreeCADGui
import Part
import yaml
from PySide import QtCore, QtGui

V = FreeCAD.Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMAGES = os.path.join(ROOT, "modules", "ROOT", "images")
LOG = open(os.path.join(ROOT, "facts", "figures.log"), "a")
WIDTH = 460
#: Operations that also get a capture of each shared tab (Base Geometry, Heights, and so on).
ALL_TABS = {"CAM_Profile", "CAM_Pocket_Shape"}

FreeCAD.ParamGet("User parameter:BaseApp/Preferences/NaviCube").SetBool("ShowNaviCube", False)
# All the commands of the facts: the experimental and the OpenCamLib commands too.
PREFS = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/Mod/CAM")
PREFS.SetBool("EnableExperimentalFeatures", True)
PREFS.SetBool("EnableAdvancedOCLFeatures", True)
FreeCADGui.activateWorkbench("CAMWorkbench")
import Path.Main.Gui.Job as JobGui  # noqa: E402
import Path.Tool.Controller as Controller  # noqa: E402
from Path.Tool.toolbit import ToolBit  # noqa: E402

BITS = os.path.join(os.environ.get("DOC_SOURCE", os.path.expanduser("~/FreeCAD/src/Mod/CAM")), "Tools", "Bit")
#: The tool of the Job for a command. An operation accepts only a tool of the correct shape.
TOOL_FOR = {
    "CAM_Drilling": "5mm_Drill.fctb",
    "CAM_ThreadMilling": "5mm-thread-cutter.fctb",
    "CAM_Vcarve": "60degree_Vbit.fctb",
    "CAM_Engrave": "60degree_Vbit.fctb",
    "CAM_Deburr": "45degree_chamfer.fctb",
    "CAM_Probe": "probe.fctb",
    "CAM_Surface": "6mm_Ball_End.fctb",
    "CAM_Waterline": "6mm_Ball_End.fctb",
    "CAM_PlanarSurface": "6mm_Ball_End.fctb",
    "CAM_RotarySurface": "6mm_Ball_End.fctb",
}
CONTROLLERS = {}


def use_tool(job, command):
    """Give the Job only the tool controller that fits the command."""
    name = TOOL_FOR.get(command)
    if name is None:
        job.Tools.Group = [CONTROLLERS["default"]]
        return
    if name not in CONTROLLERS:
        bit = ToolBit.from_file(os.path.join(BITS, name)).attach_to_doc(doc=job.Document)
        CONTROLLERS[name] = Controller.Create(f"TC: {bit.Label}", bit, len(CONTROLLERS) + 1)
    job.Tools.Group = [CONTROLLERS[name]]


def log(text):
    LOG.write(text + "\n")
    LOG.flush()


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def picture(widget):
    """The widget on the light background of a task panel. A tab page alone has no background."""
    image = QtGui.QPixmap(widget.size())
    image.fill(QtGui.QColor("#efefef"))
    widget.render(image, QtCore.QPoint(), QtGui.QRegion(), QtGui.QWidget.DrawChildren)
    return image


def save(widget, path):
    target = os.path.join(IMAGES, path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    picture(widget).save(target)
    return target


def settle(count=5):
    for _ in range(count):
        FreeCADGui.updateGui()


# ------------------------------------------------------------------------------ modal dialogs

class ModalCatcher(QtCore.QObject):
    """Close each modal dialog. A command can open one before or instead of a panel."""

    def __init__(self):
        super().__init__()
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.check)
        self.timer.start(300)

    def check(self):
        widget = QtGui.QApplication.activeModalWidget()
        if widget is None:
            return
        log(f"  modal dialog closed: '{widget.windowTitle()}'")
        if isinstance(widget, QtGui.QDialog):
            widget.reject()
        else:
            widget.close()


CATCHER = ModalCatcher()


# ------------------------------------------------------------------------------ sample part

def sample():
    """A plate with a pocket, two holes, and a slot: geometry for each kind of operation."""
    doc = FreeCAD.newDocument("Panels")
    plate = Part.makeBox(120, 80, 15)
    plate = plate.cut(Part.makeBox(50, 30, 6, V(15, 25, 9)))
    for x in (85, 105):
        plate = plate.cut(Part.makeCylinder(4, 15, V(x, 40, 0)))
    part = doc.addObject("Part::Feature", "Plate")
    part.Shape = plate.removeSplitter()
    doc.recompute()
    job = JobGui.Create([part], openTaskPanel=False)
    doc.recompute()
    CONTROLLERS["default"] = job.Tools.Group[0]
    return doc, job


def faces(obj, test):
    return [f"Face{index + 1}" for index, face in enumerate(obj.Shape.Faces) if test(face)]


def select_for(command, doc, job):
    """Select the base geometry that fits the command, in the clone of the model in the Job."""
    model = job.Model.Group[0]
    FreeCADGui.Selection.clearSelection()
    names = []
    if command in ("CAM_Drilling", "CAM_Helix", "CAM_ThreadMilling"):
        names = faces(model, lambda f: f.Surface.TypeId == "Part::GeomCylinder")
    elif command in ("CAM_Pocket_Shape", "CAM_Adaptive", "CAM_Pocket3D"):
        names = faces(model, lambda f: f.Surface.TypeId == "Part::GeomPlane" and abs(f.CenterOfMass.z - 9) < 1e-6)
    elif command == "CAM_MillFacing":
        names = faces(model, lambda f: f.Surface.TypeId == "Part::GeomPlane" and abs(f.CenterOfMass.z - 15) < 1e-6)
    for name in names:
        FreeCADGui.Selection.addSelection(doc.Name, model.Name, name)
    if not names:
        FreeCADGui.Selection.addSelection(job)


# ------------------------------------------------------------------------------ captures

def task_boxes():
    """The boxes of the task view that is open, in the sequence of the view."""
    view = [w for w in FreeCADGui.getMainWindow().findChildren(QtGui.QWidget) if w.metaObject().className() == "Gui::TaskView::TaskView"]
    if not view:
        return []
    boxes = [w for w in view[0].findChildren(QtGui.QWidget) if w.metaObject().className() == "Gui::TaskView::TaskBox"]
    return [box for box in boxes if box.parentWidget() is not None and box.parentWidget().metaObject().className() != "Gui::TaskView::TaskBox"]


def fit(form, tabs=None):
    """Make the form as high as its content: no scroll bar, and no empty space under the tab."""
    for area in form.findChildren(QtGui.QScrollArea):
        inner = area.widget()
        if inner is not None and inner.isVisibleTo(form):
            inner.adjustSize()
            area.setMinimumHeight(inner.sizeHint().height() + 2 * area.frameWidth() + 2)
    width = WIDTH
    if tabs is not None:
        page = tabs.currentWidget()
        page.adjustSize()
        inner = [area.widget() for area in page.findChildren(QtGui.QScrollArea) if area.widget() is not None]
        width = max([WIDTH, tabs.tabBar().sizeHint().width() + 4, page.minimumSizeHint().width() + 12]
                    + [widget.minimumSizeHint().width() + 30 for widget in inner])
        tabs.setFixedWidth(width)
        tabs.setFixedHeight(tabs.tabBar().sizeHint().height() + page.minimumSizeHint().height() + 8)
    else:
        width = max(WIDTH, form.minimumSizeHint().width())
    form.setFixedWidth(width)
    form.adjustSize()
    form.resize(width, form.sizeHint().height())
    settle()


def main_tabs(form):
    """The tab widget with the most tabs: the pages of the panel, not a tab widget on a page."""
    found = form.findChildren(QtGui.QTabWidget) + ([form] if isinstance(form, QtGui.QTabWidget) else [])
    return max(found, key=lambda tabs: tabs.count()) if found else None


def light(widget):
    if not widget.objectName():
        widget.setObjectName("panelForm")
    widget.setStyleSheet(f"QWidget#{widget.objectName()} {{ background-color: #f2f2f2; }}")


def save_boxes(folder):
    """Save the task boxes in one picture, one below the other."""
    boxes = task_boxes()
    if not boxes:
        return False
    pictures = []
    for box in boxes:
        width = max(WIDTH, box.minimumSizeHint().width())
        box.setFixedWidth(width)
        box.resize(width, box.sizeHint().height())
        settle()
        pictures.append(picture(box))
    width = max(p.width() for p in pictures)
    height = sum(p.height() for p in pictures) + 8 * (len(pictures) - 1)
    image = QtGui.QPixmap(width, height)
    image.fill(QtGui.QColor("#ffffff"))
    painter = QtGui.QPainter(image)
    y = 0
    for shot in pictures:
        painter.drawPixmap(0, y, shot)
        y += shot.height() + 8
    painter.end()
    target = os.path.join(IMAGES, folder, "panel.png")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    image.save(target)
    return True


def save_tabs(form, folder, every, titles=()):
    """Save the Operation tab of an operation panel, and as an option each other tab."""
    tabs = main_tabs(form)
    if tabs is None:
        light(form)
        fit(form)
        save(form, os.path.join(folder, "panel.png"))
        return ["panel"]
    names = []
    form.setMinimumWidth(WIDTH)
    for index in range(tabs.count()):
        title = tabs.tabText(index) or (titles[index] if index < len(titles) else tabs.widget(index).windowTitle())
        is_operation = index == tabs.count() - 1 or title.lower() == "operation"
        if not (every or is_operation):
            continue
        tabs.setCurrentIndex(index)
        settle()
        fit(form, tabs)
        name = "panel" if is_operation else slug(title)
        save(tabs, os.path.join(folder, name + ".png"))
        names.append(f"{name} ({title})")
    return names


def close_dialog(doc):
    """Close the open task dialog with its own Cancel button, else force it closed."""
    view = [w for w in FreeCADGui.getMainWindow().findChildren(QtGui.QWidget) if w.metaObject().className() == "Gui::TaskView::TaskView"]
    for box in view[0].findChildren(QtGui.QDialogButtonBox) if view else []:
        button = box.button(QtGui.QDialogButtonBox.Cancel) or box.button(QtGui.QDialogButtonBox.Close)
        if button is not None and button.isEnabled():
            try:
                button.click()
            except Exception:
                pass
            settle()
            break
    try:
        FreeCADGui.Control.closeDialog()
    except Exception:
        pass
    try:
        FreeCADGui.ActiveDocument.resetEdit()
    except Exception:
        pass
    settle()


def new_profile(doc, job):
    """A new Profile with its view provider: the base operation of one dressup."""
    before = {o.Name for o in doc.Objects}
    use_tool(job, "CAM_Profile")
    FreeCADGui.Selection.clearSelection()
    FreeCADGui.Selection.addSelection(job)
    FreeCADGui.runCommand("CAM_Profile")
    settle(10)
    obj = [o for o in doc.Objects if o.Name not in before and o.Name.startswith("Profile")][0]
    obj.ViewObject.Proxy.panel.accept()
    close_dialog(doc)
    doc.recompute()
    return obj


def operation(command, folder, doc, job, select=True):
    before = {o.Name for o in doc.Objects}
    use_tool(job, command)
    if select:
        select_for(command, doc, job)
    log(f"  selected: {[(s.ObjectName, s.SubElementNames) for s in FreeCADGui.Selection.getSelectionEx()]}")
    FreeCADGui.runCommand(command)
    settle(10)
    new = [o for o in doc.Objects if o.Name not in before]
    panel = None
    for obj in new:
        proxy = getattr(obj.ViewObject, "Proxy", None) if obj.ViewObject else None
        panel = getattr(proxy, "panel", None) or panel
    if panel is not None and hasattr(panel, "form"):
        forms = panel.form if isinstance(panel.form, list) else [panel.form]
        obj = [o for o in new if getattr(getattr(o.ViewObject, "Proxy", None), "panel", None) is panel][0]
        titles = [page.getTitle(obj) for page in getattr(panel, "featurePages", [])]
        done = save_tabs(forms[0], folder, command in ALL_TABS, titles)
        log(f"  tabs: {', '.join(done)}")
        base = getattr(obj, "Base", None)
        if isinstance(base, list):
            log(f"  base: {[(item.Name, list(subs)) for item, subs in base]}")
        panel.accept()
    elif save_boxes(folder):
        log("  task boxes")
    else:
        close_dialog(doc)
        # Only for the dressups: an edit of a new Fixture stops FreeCAD (signal 11, under xvfb).
        made = [o for o in new if o.Name and o.Name.startswith("Dressup")]
        if made:
            log(f"  no task panel at creation: edit {made[-1].Name}")
            edit(made[-1], folder)
        else:
            log("  no task panel")
    close_dialog(doc)
    return new


def edit(obj, folder):
    """Open the edit panel of an object and save it."""
    FreeCADGui.ActiveDocument.setEdit(obj.Name, 0)
    settle(10)
    proxy = getattr(obj.ViewObject, "Proxy", None)
    for attribute in ("taskPanel", "panel"):
        panel = getattr(proxy, attribute, None)
        if panel is not None and hasattr(panel, "form"):
            break
    else:
        panel = None
    if panel is not None:
        forms = panel.form if isinstance(panel.form, list) else [panel.form]
        tabs = main_tabs(forms[0])
        if tabs is not None:
            for index in range(tabs.count()):
                tabs.setCurrentIndex(index)
                settle()
                fit(forms[0], tabs)
                name = "panel" if index == 0 else slug(tabs.tabText(index))
                save(tabs, os.path.join(folder, name + ".png"))
            log(f"  tabs: {[tabs.tabText(i) for i in range(tabs.count())]}")
        else:
            light(forms[0])
            fit(forms[0])
            save(forms[0], os.path.join(folder, "panel.png"))
            log("  form")
    elif save_boxes(folder):
        log("  task boxes")
    else:
        log("  no task panel")
    close_dialog(obj.Document)


# ------------------------------------------------------------------------------ main

def entries():
    structure = yaml.safe_load(open(os.path.join(ROOT, "structure.yml")))
    found = []

    def walk(node):
        if isinstance(node, dict):
            if "command" in node and str(node.get("path", "")).startswith("reference/commands/"):
                found.append((node["command"], node["path"][len("reference/commands/"):-len(".adoc")]))
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(structure)
    return found


#: Commands that open a window, a dock, or nothing: no task panel to capture.
SKIP = {
    "CAM_Post", "CAM_PostSelected", "CAM_SimulatorGL", "CAM_Simulator", "CAM_Inspect", "CAM_SelectLoop",
    "CAM_OpActiveToggle", "CAM_ToolBitDock", "CAM_ExportTemplate", "CAM_QuickValidate", "CAM_Sanity",
    "CAM_OperationCopy", "CAM_SimpleCopy", "CAM_ToolBitLibraryOpen", "CAM_ToolBitCreate", "CAM_Comment",
    "CAM_Stop", "CAM_PropertyBag", "CAM_Area", "CAM_Area_Workplane", "CAM_PathShape", "CAM_SetStartPoint",
}


def main():
    only = set(os.environ.get("FIGURES", "").split(",")) - {""}
    doc, job = sample()
    profile = None
    todo = [(c, p) for c, p in entries() if (not only or c in only)]
    # The Profile first: the dressups need an operation.
    todo.sort(key=lambda item: item[0] != "CAM_Profile")
    for command, page in todo:
        folder = os.path.join("reference", "commands", page)
        log(f"{command} -> {folder}")
        try:
            if command == "CAM_Job":
                edit(job, folder)
            elif command == "CAM_ToolController":
                edit(job.Tools.Group[0], folder)
            elif command in SKIP:
                log("  skipped: no task panel")
                continue
            elif command.startswith("CAM_Dressup") or command == "CAM_Array":
                base = new_profile(doc, job)
                FreeCADGui.Selection.clearSelection()
                FreeCADGui.Selection.addSelection(doc.Name, base.Name)
                operation(command, folder, doc, job, select=False)
            else:
                new = operation(command, folder, doc, job)
                if command == "CAM_Profile":
                    profile = [o for o in new if o.Name and o.Name.startswith("Profile")][0]
                    doc.recompute()
            log("  ok")
        except Exception:
            log("  FAILED\n" + traceback.format_exc())
            close_dialog(doc)


try:
    main()
except Exception:
    log(traceback.format_exc())
LOG.close()
os._exit(0)
