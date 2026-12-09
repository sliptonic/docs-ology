#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""The concept diagrams of the CAM documentation, as SVG files. Plain Python: no FreeCAD is necessary.

    python3 tools/figures/diagrams.py

The style agrees with sheetdesign/tools/figures/diagrams.py.
"""
import math
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMAGES = os.path.join(ROOT, "modules", "ROOT", "images")
INK, STEEL, BLUE, GREEN, RED, GRAY = "#1a2028", "#a9b8cf", "#1f5fbf", "#1b8a3a", "#c0392b", "#6b7785"
STOCK, PALE, PALE_BLUE, PALE_GREEN = "#f5c75a", "#f3f5f8", "#e6eefb", "#e5f3e9"
FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
MONO = 'font-family="DejaVu Sans Mono, monospace"'
DEFS = (
    '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{INK}"/></marker>'
    '<marker id="arrow-gray" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{GRAY}"/></marker></defs>'
)


def save(path, width, height, body):
    target = os.path.join(IMAGES, path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n'
            f'{DEFS}\n<rect width="{width}" height="{height}" fill="#ffffff"/>\n' + "\n".join(body) + "\n</svg>\n"
        )


def text(x, y, value, color=INK, size=15, anchor="start", weight="normal", mono=False):
    face = MONO if mono else FONT
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" {face} font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}" font-weight="{weight}">{escape(value)}</text>'
    )


def line(x1, y1, x2, y2, color=INK, width=1.5, dash=None, arrow=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    if arrow:
        marker = "arrow-gray" if color == GRAY else "arrow"
        extra += f' marker-end="url(#{marker})"' if arrow == "end" else f' marker-start="url(#{marker})" marker-end="url(#{marker})"'
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"{extra}/>'


def rect(x, y, w, h, fill=PALE, stroke=INK, radius=6, width=1.5, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{extra}/>'


def box(x, y, w, h, title, lines=(), fill=PALE, stroke=INK, size=13):
    """A box with a bold title and lines of small text below it."""
    body = [rect(x, y, w, h, fill, stroke)]
    body.append(text(x + w / 2, y + 22, title, INK, 15, "middle", "bold"))
    for index, value in enumerate(lines):
        body.append(text(x + w / 2, y + 42 + index * 17, value, GRAY, size, "middle"))
    return body


# ------------------------------------------------------------------------------ cam-workflow

def workflow():
    """The stages from a model to G-code, and the object that each stage adds."""
    stages = [
        ("Model", ["A solid or a", "2D object"]),
        ("Job", ["Clone of the Model,", "Stock, origin"]),
        ("Tools", ["Tool Controllers", "with Tool Bits"]),
        ("Operations", ["One Toolpath", "for each"]),
        ("Dressups", ["Changed", "Toolpaths"]),
        ("Simulation", ["No object"]),
        ("Post-processing", ["Post-Processor"]),
        ("G-code file", ["Outside the", "document"]),
    ]
    w, h, gap, top = 178, 84, 44, 40
    body = []
    for index, (title, lines) in enumerate(stages):
        row, col = divmod(index, 4)
        x = 20 + col * (w + gap)
        y = top + row * (h + 70)
        fill = PALE_GREEN if index == len(stages) - 1 else (PALE_BLUE if 1 <= index <= 4 else PALE)
        body += box(x, y, w, h, title, lines, fill)
        if col < 3 and index < len(stages) - 1:
            body.append(line(x + w + 4, y + h / 2, x + w + gap - 4, y + h / 2, arrow="end"))
    # From the end of the first row to the start of the second row.
    x1, y1 = 20 + 3 * (w + gap) + w / 2, top + h
    x2, y2 = 20 + w / 2, top + h + 70
    body.append(f'<path d="M {x1} {y1 + 4} L {x1} {y1 + 35} L {x2} {y1 + 35} L {x2} {y2 - 4}" fill="none" stroke="{INK}" stroke-width="1.5" marker-end="url(#arrow)"/>')
    body.append(rect(20, top - 30, 18, 14, PALE_BLUE, INK, 2, 1))
    body.append(text(46, top - 18, "The stage adds an object below the Job", GRAY, 13))
    save("explanation/cam-workflow/stages.svg", 4 * w + 3 * gap + 40, 2 * h + 70 + top + 30, body)


# ------------------------------------------------------------------------------ depths and heights

def depth_levels(start, step, finish, final):
    """The cut levels, from the top down, as PathUtils.depth_params calculates them (not equalstep)."""
    depths = [final]
    if finish > 0:
        if finish < start - final:
            depths.append(final + finish)
        else:
            return depths
    stop = depths[-1]
    if not math.isclose(start, stop):
        full = int((start - stop) / step)
        last = start - full * step
        steps = [last + i * (start - last) / full for i in range(full)] if full else []
        steps = steps if math.isclose(last, stop) else [stop] + steps
        depths += steps[1:]
    return sorted(set(round(d, 6) for d in depths), reverse=True)


def depths():
    """A section through a pocket: the heights, the depths, and the cut levels."""
    clearance, safe, start, step, finish, final = 15.0, 13.0, 10.0, 4.0, 1.0, 0.0
    levels = depth_levels(start, step, finish, final)
    scale, base_y, left = 22.0, 400.0, 90.0

    def y(z):
        return base_y - z * scale

    body = []
    # The material: a block from Z -4 to the Start Depth, with the pocket to the Final Depth.
    x0, x1, p0, p1 = left + 20, left + 520, left + 150, left + 390
    outline = (
        f"M {x0} {y(-4)} L {x0} {y(start)} L {p0} {y(start)} L {p0} {y(final)} L {p1} {y(final)} "
        f"L {p1} {y(start)} L {x1} {y(start)} L {x1} {y(-4)} Z"
    )
    body.append(f'<path d="{outline}" fill="{STEEL}" stroke="{INK}" stroke-width="2"/>')
    # The material that the Operation removes.
    body.append(f'<rect x="{p0}" y="{y(start)}" width="{p1 - p0}" height="{(start - final) * scale}" fill="{STOCK}" fill-opacity="0.35" stroke="none"/>')
    # The heights and the Start Depth: lines across the full width.
    for z, label, color, dash in (
        (clearance, "Clearance Height", RED, "8 5"),
        (safe, "Safe Height", RED, "3 4"),
        (start, "Start Depth", BLUE, "8 5"),
        (final, "Final Depth", BLUE, None),
    ):
        body.append(line(x0 - 10, y(z), x1 + 30, y(z), color, 1.4, dash))
        body.append(text(x1 + 38, y(z) + 5, label, color, 15, weight="bold"))
    # The cut levels in the pocket.
    for number, z in enumerate(levels, 1):
        body.append(line(p0 + 8, y(z), p1 - 8, y(z), GREEN, 3))
        body.append(text(p0 + 14, y(z) - 6, f"Level {number}", GREEN, 12))
    # The Step Down and the Finish Depth, as dimensions at the right of the pocket.
    dx = p1 + 40
    body.append(line(dx, y(start), dx, y(levels[0]), INK, 1.2, arrow="both"))
    body.append(text(dx + 8, (y(start) + y(levels[0])) / 2 + 5, "Step Down", INK, 13))
    body.append(line(dx, y(levels[0]), dx, y(levels[1]), INK, 1.2, arrow="both"))
    body.append(text(dx + 8, (y(levels[0]) + y(levels[1])) / 2 + 5, "Step Down", INK, 13))
    body.append(line(dx, y(levels[1]), dx, y(levels[2]), INK, 1.2, arrow="both"))
    body.append(text(dx + 8, (y(levels[1]) + y(levels[2])) / 2 + 5, "smaller", INK, 13))
    body.append(line(dx, y(levels[2]), dx, y(final), INK, 1.2, arrow="both"))
    body.append(text(dx + 8, (y(levels[2]) + y(final)) / 2 + 5, "Finish Depth", INK, 13))
    # The tool, on the first level, and its rapid moves above the part.
    tx, tw = p1 - 50, 26
    body.append(f'<rect x="{tx - tw / 2}" y="{y(levels[0]) - 130}" width="{tw}" height="130" fill="#d7dbe0" stroke="{INK}" stroke-width="1.5"/>')
    for k in range(5):
        yy = y(levels[0]) - 125 + k * 22
        body.append(line(tx - tw / 2, yy + 14, tx + tw / 2, yy, GRAY, 1))
    # The Z scale.
    for z in (-4, 0, 5, 10, 15):
        body.append(line(left - 8, y(z), left, y(z), INK, 1))
        body.append(text(left - 12, y(z) + 5, f"{z:g}", GRAY, 12, "end"))
    body.append(line(left, y(-4), left, y(17), INK, 1, arrow="end"))
    body.append(text(left - 4, y(17) - 8, "Z (mm)", GRAY, 12, "middle"))
    body.append(text(left + 20, 520, f"Example: Start Depth {start:g} mm, Step Down {step:g} mm, Finish Depth {finish:g} mm, Final Depth {final:g} mm.", GRAY, 13))
    body.append(text(left + 20, 540, "Levels: " + ", ".join(f"{z:g} mm" for z in levels) + ".", GRAY, 13))
    save("explanation/depths-and-heights/levels.svg", 840, 560, body)


# ------------------------------------------------------------------------------ coordinates

def axes(x, y, size=46, label="", color=INK, angle=0.0, z_up=True):
    """A 2D frame: X to the right and Y (or Z) up, turned by angle degrees."""
    a = math.radians(angle)
    ux, uy = math.cos(a), -math.sin(a)
    vx, vy = -math.sin(a), -math.cos(a)
    body = [
        line(x, y, x + ux * size, y + uy * size, RED, 2, arrow="end"),
        line(x, y, x + vx * size, y + vy * size, BLUE if z_up else GREEN, 2, arrow="end"),
        f'<circle cx="{x}" cy="{y}" r="3.5" fill="{color}"/>',
    ]
    body.append(text(x + ux * (size + 10), y + uy * (size + 10) + 5, "X", RED, 12, "middle", "bold"))
    body.append(text(x + vx * (size + 12), y + vy * (size + 12) + 5, "Z" if z_up else "Y", BLUE if z_up else GREEN, 12, "middle", "bold"))
    if label:
        body.append(text(x - 8, y + 18, label, color, 13, "end", "bold"))
    return body


def coordinates():
    """Three panels: the Job origin, the Fixtures on the machine, and a tilted Work Plane."""
    body = []
    panels = [(20, "The document and the Job"), (340, "The work coordinate systems"), (660, "A Work Plane")]
    for x, title in panels:
        body.append(rect(x, 20, 300, 330, "#ffffff", "#c8ced6", 8, 1))
        body.append(text(x + 150, 46, title, INK, 15, "middle", "bold"))

    # 1. The original part away from the origin, and the clone at the origin (top view).
    ox, oy = 70, 290
    body.append(rect(170, 90, 110, 64, "none", GRAY, 3, 1.5, "6 4"))
    body.append(text(225, 84, "Your part", GRAY, 12, "middle"))
    body.append(rect(ox, oy - 64, 110, 64, STEEL, INK, 3))
    body.append(text(ox + 66, oy - 26, "Clone in the Job", INK, 12, "middle"))
    body += axes(ox, oy, 80, "", z_up=False)
    body.append(text(ox - 6, oy + 22, "Origin = zero of the G-code", INK, 12))
    body.append(line(200, 158, 150, oy - 70, GRAY, 1.4, "4 3", "end"))
    body.append(text(196, 196, "The Job moves", GRAY, 12))
    body.append(text(196, 212, "and turns the clone", GRAY, 12))

    # 2. Two parts on the table, each with its own Fixture (top view).
    body.append(rect(360, 80, 260, 200, "#e9ecef", GRAY, 4))
    body.append(text(490, 300, "Machine table", GRAY, 12, "middle"))
    for px, name in ((380, "G54"), (500, "G55")):
        body.append(rect(px, 160, 100, 70, STEEL, INK, 3))
        body += axes(px + 12, 218, 40, "", z_up=False)
        body.append(text(px + 50, 150, name, INK, 14, "middle", "bold"))
    body.append(text(490, 325, "One program, once for each Fixture", INK, 12, "middle"))

    # 3. A side view: a part with a sloped face, and a Work Plane on it.
    part = "M 690 300 L 950 300 L 950 220 L 850 140 L 690 140 Z"
    body.append(f'<path d="{part}" fill="{STEEL}" stroke="{INK}" stroke-width="2"/>')
    body += axes(706, 284, 38, "", z_up=True)
    body.append(text(714, 318, "Job: Z = Tool Axis", INK, 12))
    # The Work Plane on the slope: its +Z is normal to the face.
    angle = math.degrees(math.atan2(80, 100))
    wx, wy = 870, 156
    body += axes(wx, wy, 40, "", angle=-angle, z_up=True)
    nx, ny = math.sin(math.radians(angle)), -math.cos(math.radians(angle))
    tool_x, tool_y = wx + nx * 52, wy + ny * 52
    body.append(f'<g transform="rotate({angle:.1f} {tool_x:.1f} {tool_y:.1f})">'
                f'<rect x="{tool_x - 9:.1f}" y="{tool_y - 48:.1f}" width="18" height="48" fill="#d7dbe0" stroke="{INK}" stroke-width="1.5"/></g>')
    body.append(text(680, 80, "Work Plane: +Z = Tool Axis", INK, 12))
    body.append(text(680, 96, "The Operation is Indexed", GRAY, 12))
    save("explanation/coordinates/frames.svg", 980, 370, body)


# ------------------------------------------------------------------------------ job

def job():
    """The Job and its content; the original object stays outside the Job."""
    body = []
    body += box(20, 120, 180, 70, "Your object", ["In the document"], PALE)
    jx, jy, jw = 330, 20, 440
    body.append(rect(jx, jy, jw, 330, PALE_BLUE, BLUE, 10))
    body.append(text(jx + 20, jy + 30, "Job", BLUE, 17, weight="bold"))
    rows = [
        ("Operations", "In the sequence of the output"),
        ("Model", "A Resource Clone of each Model"),
        ("Stock", "The material before the first cut"),
        ("SetupSheet", "Default values for new Operations"),
        ("Tools", "The Tool Controllers"),
        ("Workplanes", "The Work Planes"),
    ]
    for index, (name, what) in enumerate(rows):
        y = jy + 50 + index * 38
        body.append(rect(jx + 20, y, 120, 28, "#ffffff", INK, 4, 1.2))
        body.append(text(jx + 80, y + 19, name, INK, 13, "middle", "bold"))
        body.append(text(jx + 152, y + 19, what, INK, 13))
    body.append(text(jx + 20, jy + 296, "Output settings: the Machine or the Post-Processor,", GRAY, 12))
    body.append(text(jx + 20, jy + 312, "the output file, the Fixtures", GRAY, 12))
    # The clone link.
    y_model = jy + 50 + 38 + 14
    body.append(line(204, 155, jx + 16, y_model, INK, 1.5, arrow="end"))
    body.append(text(206, 60, "Resource Clone", INK, 13, weight="bold"))
    body.append(text(206, 76, "The Job moves", GRAY, 12))
    body.append(text(206, 92, "the clone.", GRAY, 12))
    body.append(text(20, 214, "Your object does not move.", GRAY, 12))
    body.append(text(20, 230, "A change to it goes", GRAY, 12))
    body.append(text(20, 246, "to the clone.", GRAY, 12))
    save("explanation/job/structure.svg", 790, 370, body)


# ------------------------------------------------------------------------------ tools

def tools():
    """Tool Shape, Tool Bit, Tool Library, and Tool Controller: where each is and what it keeps."""
    body = []
    body.append(rect(20, 20, 400, 360, "#ffffff", GRAY, 10, 1.2, "6 4"))
    body.append(text(36, 44, "Asset folder (outside all documents)", GRAY, 13, weight="bold"))
    body.append(rect(460, 20, 400, 360, "#ffffff", BLUE, 10, 1.2, "6 4"))
    body.append(text(476, 44, "Document", BLUE, 13, weight="bold"))

    body += box(40, 64, 170, 82, "Tool Shape", [".fcstd", "e.g. Endmill"])
    body += box(40, 220, 170, 100, "Tool Bit", [".fctb, with an ID", "Shape + dimensions", "Presets"])
    body += box(240, 220, 160, 100, "Tool Library", [".fctl", "T1 = ID", "T2 = ID"])
    body.append(line(125, 150, 125, 216, arrow="end"))
    body.append(text(132, 188, "+ values", GRAY, 12))
    body.append(line(236, 270, 214, 270, GRAY, 1.4, "4 3", "end"))
    body.append(text(320, 210, "refers to the ID", GRAY, 12, "middle"))

    body += box(480, 64, 180, 82, "Job", ["Tools group"], PALE_BLUE)
    body += box(480, 200, 180, 120, "Tool Controller", ["Tool number", "Spindle Speed", "Feeds", "+ copy of the Tool Bit"], PALE_BLUE)
    body += box(690, 200, 150, 82, "Operation", ["Uses one", "Tool Controller"], PALE_BLUE)
    body.append(line(570, 150, 570, 196, arrow="end"))
    body.append(line(686, 241, 664, 241, arrow="end"))
    # The copy into the Job, and the update back from the library.
    body.append(f'<path d="M 214 300 C 300 400, 420 400, 476 304" fill="none" stroke="{INK}" stroke-width="1.5" marker-end="url(#arrow)"/>')
    body.append(text(345, 352, "Add to Job: a copy", INK, 12, "middle"))
    body.append(text(690, 316, "Update Tools from Library", GRAY, 12))
    body.append(text(690, 332, "gets the changes again", GRAY, 12))
    save("explanation/tools/objects.svg", 880, 400, body)


# ------------------------------------------------------------------------------ dressups

def dressups():
    """Stacked Dressups: the tree view, and the flow of the Toolpath to the Post-Processor."""
    body = []
    # The tree view.
    body.append(rect(20, 20, 300, 230, "#ffffff", "#c8ced6", 6, 1))
    body.append(text(36, 44, "Tree view", GRAY, 13, weight="bold"))
    rows = [(0, "Job", INK), (1, "Operations", INK), (2, "DressupTag", INK), (3, "DressupLeadInOut", INK), (4, "Profile (hidden)", GRAY), (1, "Model", INK), (1, "Stock", INK)]
    for index, (depth, name, color) in enumerate(rows):
        y = 70 + index * 24
        x = 40 + depth * 20
        if depth:
            body.append(line(x - 12, y - 5, x - 4, y - 5, "#c8ced6", 1))
        body.append(text(x, y, name, color, 13))
    # The flow.
    x, w = 420, 220
    steps = [("Profile", "Base Operation", PALE), ("Lead In/Out", "Adds entry and exit moves", PALE_BLUE), ("Tag", "Adds the tags", PALE_BLUE), ("Post-Processor", "Gets the top Toolpath only", PALE_GREEN)]
    for index, (title, what, fill) in enumerate(steps):
        y = 250 - index * 76
        body += box(x, y, w, 56, title, [what], fill)
        if index:
            body.append(line(x + w / 2, y + 56 + 18, x + w / 2, y + 60, arrow="end"))
    body.append(text(x + w + 16, 270, "Tool Controller,", GRAY, 12))
    body.append(text(x + w + 16, 286, "coolant, Work Plane:", GRAY, 12))
    body.append(text(x + w + 16, 302, "from the base", GRAY, 12))
    body.append(text(x + w + 16, 318, "Operation", GRAY, 12))
    save("explanation/dressups/stack.svg", 820, 330, body)


# ------------------------------------------------------------------------------ operations

def operations():
    """The inputs of an Operation and its result."""
    body = []
    inputs = [("Base Geometry", "faces, edges, vertices"), ("Tool Controller", "tool, speed, feeds"),
              ("Depths and heights", "from the Setup Sheet"), ("Work Plane", "or the XY plane of the Job"),
              ("Operation properties", "e.g. cut side, pattern")]
    for index, (title, what) in enumerate(inputs):
        y = 20 + index * 62
        body += box(20, y, 230, 50, title, [what], PALE, size=12)
        body.append(line(254, y + 25, 336, 170, GRAY, 1.2, arrow="end"))
    body += box(340, 120, 180, 100, "Operation", ["Reads the Model", "and the Stock at", "each calculation"], PALE_BLUE)
    body.append(line(524, 170, 586, 170, arrow="end"))
    body += box(590, 130, 180, 80, "Toolpath", ["Path commands"], PALE_GREEN)
    body.append(text(555, 260, "When an input changes,", GRAY, 12, "middle"))
    body.append(text(555, 276, "FreeCAD calculates the Toolpath again.", GRAY, 12, "middle"))
    save("explanation/operations/inputs.svg", 790, 340, body)


# ------------------------------------------------------------------------------ post-processing

#: Path commands of the Profile in the first tutorial, and the same moves from the
#: linuxcnc_legacy Post-Processor (tools/figures/views.py writes facts/post-sample.txt).
SAMPLE = os.path.join(ROOT, "facts", "post-sample.txt")


def post_processing():
    """Path commands in, G-code out."""
    commands, gcode = [], []
    if os.path.exists(SAMPLE):
        part = commands
        for raw in open(SAMPLE, encoding="utf-8").read().splitlines():
            if raw == "--":
                part = gcode
                continue
            part.append(raw)
    body = []
    body += box(20, 20, 600, 190, "Toolpath", [], PALE)
    body.append(text(320, 60, "Path commands: mm, mm/s, absolute", GRAY, 13, "middle"))
    for index, value in enumerate(commands[:7]):
        body.append(text(40, 88 + index * 18, value, INK, 13, mono=True))
    body.append(line(320, 214, 320, 246, arrow="end"))
    body += box(220, 250, 200, 56, "Post-Processor", ["linuxcnc_legacy"], PALE_BLUE)
    body.append(line(320, 310, 320, 342, arrow="end"))
    body += box(20, 346, 600, 190, "G-code", [], PALE_GREEN)
    body.append(text(320, 386, "For one control: mm/min", GRAY, 13, "middle"))
    for index, value in enumerate(gcode[:7]):
        body.append(text(40, 414 + index * 18, value, INK, 13, mono=True))
    body.append(text(20, 562, "The same moves of a Profile. F10 mm/s in the Toolpath is F600 mm/min in the G-code.", GRAY, 13))
    save("explanation/post-processing/flow.svg", 640, 580, body)

# ------------------------------------------------------------------------------ feeds and speeds

def feeds():
    """The formulas of the Suggest Feeds & Speeds dialog, with an example."""
    vc, diameter, flutes, fz, ratio = 150.0, 6.0, 2, 0.05, 0.33
    rpm = vc * 1000 / (math.pi * diameter)
    feed = rpm * flutes * fz
    body = []
    # The tool from the top, with two flutes, in a cut.
    cx, cy, r = 150, 160, 60
    body.append(f'<rect x="20" y="{cy - r - 30}" width="{cx - 20}" height="{2 * r + 60}" fill="{STEEL}" stroke="none"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#d7dbe0" stroke="{INK}" stroke-width="2"/>')
    for a in (0, 180):
        t = math.radians(a)
        body.append(f'<path d="M {cx} {cy} Q {cx + r * 0.6 * math.cos(t + 0.9):.1f} {cy + r * 0.6 * math.sin(t + 0.9):.1f} {cx + r * math.cos(t):.1f} {cy + r * math.sin(t):.1f}" fill="none" stroke="{INK}" stroke-width="2"/>')
    body.append(f'<path d="M {cx + r + 18} {cy - 30} A {r + 18} {r + 18} 0 0 1 {cx + r + 18 - 12} {cy + 44}" fill="none" stroke="{BLUE}" stroke-width="2" marker-end="url(#arrow)"/>')
    body.append(text(cx + r + 30, cy + 8, "Spindle Speed", BLUE, 13, weight="bold"))
    body.append(line(cx, cy + r + 40, cx - 90, cy + r + 40, GREEN, 2.5, arrow="end"))
    body.append(text(cx - 40, cy + r + 62, "Horizontal Feed", GREEN, 13, "middle", "bold"))
    body.append(line(cx - r, cy - r - 14, cx + r, cy - r - 14, INK, 1.2, arrow="both"))
    body.append(text(cx, cy - r - 22, "D", INK, 13, "middle", "bold"))
    # The formulas and the example.
    x = 390
    rows = [
        ("From the catalog", f"Vc = {vc:g} m/min, Fz = {fz:g} mm"),
        ("From the Tool Bit", f"D = {diameter:g} mm, Flutes = {flutes}"),
        ("Spindle Speed = Vc × 1000 / (π × D)", f"= {rpm:.0f} rpm"),
        ("Horizontal Feed = Spindle Speed × Flutes × Fz", f"= {feed:.0f} mm/min"),
        (f"Vertical Feed = Horizontal Feed × {ratio:g}", f"= {feed * ratio:.0f} mm/min"),
    ]
    for index, (formula, value) in enumerate(rows):
        y = 60 + index * 50
        body.append(text(x, y, formula, INK, 14, weight="bold" if index >= 2 else "normal"))
        body.append(text(x + 20, y + 20, value, BLUE if index >= 2 else GRAY, 14))
    body.append(text(x, 312, "Example values. The vertical feed ratio 0.33 applies if the Preset gives no ratio.", GRAY, 12))
    save("explanation/feeds-and-speeds/formulas.svg", 940, 330, body)


if __name__ == "__main__":
    for make in (workflow, depths, coordinates, job, tools, dressups, operations, post_processing, feeds):
        make()
        print("made", make.__name__)
