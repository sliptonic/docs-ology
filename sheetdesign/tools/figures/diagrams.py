#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""The diagrams of the documentation, as SVG files. Plain Python: no FreeCAD is necessary.

    python3 tools/figures/diagrams.py
"""
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMAGES = os.path.join(ROOT, "modules", "ROOT", "images")
INK, STEEL, BLUE, GREEN, RED, GRAY = "#1a2028", "#a9b8cf", "#1f5fbf", "#1b8a3a", "#c0392b", "#6b7785"
FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'


def save(path, width, height, body):
    target = os.path.join(IMAGES, path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n'
            f'<rect width="{width}" height="{height}" fill="#ffffff"/>\n' + "\n".join(body) + "\n</svg>\n"
        )


def text(x, y, value, color=INK, size=15, anchor="start", weight="normal"):
    return f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{value}</text>'


def line(x1, y1, x2, y2, color=INK, width=1.5, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"{extra}/>'


def bend_data():
    """The section of a bend of 90 degrees: legs, bend allowance, outer sizes, virtual sharp."""
    t, r = 44.0, 44.0  # thickness and inner radius, in pixels
    cx, cy = 430.0, 215.0  # the center of the bend
    leg1, leg2 = 250.0, 170.0
    body = []
    # The sheet: a horizontal leg to the left of the bend, and a vertical leg down from it.
    outer, inner, neutral = r + t, r, r + 0.42 * t
    path = (
        f"M {cx - leg1:.1f} {cy - outer:.1f} L {cx:.1f} {cy - outer:.1f} A {outer} {outer} 0 0 1 {cx + outer:.1f} {cy:.1f} "
        f"L {cx + outer:.1f} {cy + leg2:.1f} L {cx + inner:.1f} {cy + leg2:.1f} L {cx + inner:.1f} {cy:.1f} "
        f"A {inner} {inner} 0 0 0 {cx:.1f} {cy - inner:.1f} L {cx - leg1:.1f} {cy - inner:.1f} Z"
    )
    body.append(f'<path d="{path}" fill="{STEEL}" stroke="{INK}" stroke-width="2"/>')
    # The neutral line: the bend allowance is its length in the bend.
    body.append(line(cx - leg1, cy - neutral, cx, cy - neutral, GRAY, 1.2, "6 4"))
    body.append(line(cx + neutral, cy, cx + neutral, cy + leg2, GRAY, 1.2, "6 4"))
    body.append(f'<path d="M {cx:.1f} {cy - neutral:.1f} A {neutral} {neutral} 0 0 1 {cx + neutral:.1f} {cy:.1f}" fill="none" stroke="{GREEN}" stroke-width="4"/>')
    # The tangent lines: where the bend starts and ends.
    body.append(line(cx, cy - outer - 14, cx, cy + 8, INK, 1, "3 3"))
    body.append(line(cx - 8, cy, cx + outer + 14, cy, INK, 1, "3 3"))
    # The virtual sharp: where the outer faces meet.
    vx, vy = cx + outer, cy - outer
    body.append(line(cx, cy - outer, vx, vy, RED, 1.2, "5 4"))
    body.append(line(vx, vy, vx, cy, RED, 1.2, "5 4"))
    body.append(f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="5" fill="{RED}"/>')
    body.append(text(vx + 12, vy - 8, "Virtual Sharp", RED, 15, "start", "bold"))
    # Dimensions.
    y = cy - outer - 46
    body.append(line(cx - leg1, y, cx, y, BLUE, 1.5))
    body.append(text(cx - leg1 / 2, y - 8, "leg 1", BLUE, 15, "middle"))
    body.append(line(cx - leg1, y - 34, vx, y - 34, RED, 1.5))
    body.append(text((cx - leg1 + vx) / 2, y - 42, "outer size 1", RED, 15, "middle"))
    for x in (cx - leg1, cx):
        body.append(line(x, y - 6, x, y + 6, BLUE, 1.5))
    for x in (cx - leg1, vx):
        body.append(line(x, y - 40, x, y - 28, RED, 1.5))
    x = cx + outer + 46
    body.append(line(x, cy, x, cy + leg2, BLUE, 1.5))
    body.append(text(x + 10, cy + leg2 / 2 + 5, "leg 2", BLUE))
    body.append(line(x + 74, vy, x + 74, cy + leg2, RED, 1.5))
    body.append(text(x + 84, (vy + cy + leg2) / 2 + 5, "outer size 2", RED))
    for yy in (cy, cy + leg2):
        body.append(line(x - 6, yy, x + 6, yy, BLUE, 1.5))
    for yy in (vy, cy + leg2):
        body.append(line(x + 68, yy, x + 80, yy, RED, 1.5))
    # Labels.
    mid = (cx + neutral * math.cos(math.radians(45)), cy - neutral * math.sin(math.radians(45)))
    body.append(line(cx - 60, cy + 78, mid[0], mid[1], GREEN, 1.2))
    body.append(text(cx - 66, cy + 84, "bend allowance", GREEN, 15, "end", "bold"))
    body.append(text(cx - 14, cy + 30, "bend radius", INK, 14, "end"))
    body.append(line(cx, cy, cx + inner * math.cos(math.radians(45)), cy - inner * math.sin(math.radians(45)), INK, 1.2))
    body.append(text(cx - leg1 + 6, cy - inner + 22, "thickness", INK, 14))
    body.append(line(cx - leg1 + 80, cy - outer, cx - leg1 + 80, cy - inner, INK, 1.2))
    body.append(text(40, 440, "Flat length = leg 1 + leg 2 + bend allowance", GREEN, 16, "start", "bold"))
    body.append(text(40, 466, "Flat length = outer size 1 + outer size 2 − bend deduction", RED, 16, "start", "bold"))
    save("explanation/bend-data/section.svg", 820, 490, body)


def score():
    """One score line across three panels: the model has three bends on it."""
    body = []
    # A blank: a main panel with three flaps on one side, divided by slots.
    body.append(f'<path d="M 60 60 L 660 60 L 660 150 L 660 250 L 470 250 L 470 150 L 460 150 L 460 250 L 270 250 L 270 150 L 260 150 L 260 250 L 60 250 Z" fill="#f2dfa9" stroke="{INK}" stroke-width="2"/>')
    body.append(line(60, 150, 660, 150, GRAY, 1, "3 3"))
    for x1, x2, name in ((60, 260, "Bend 1"), (270, 460, "Bend 2"), (470, 660, "Bend 3")):
        body.append(line(x1 + 4, 150, x2 - 4, 150, BLUE, 4))
        body.append(text((x1 + x2) / 2, 200, name, BLUE, 15, "middle", "bold"))
    body.append(text(360, 110, "one main panel", INK, 15, "middle"))
    body.append(text(360, 290, "three flaps", INK, 15, "middle"))
    body.append(line(700, 150, 730, 150, RED, 2))
    body.append(text(738, 144, "Score 1", RED, 16, "start", "bold"))
    body.append(text(738, 166, "one line, one action", RED, 14))
    save("explanation/fold-and-bend/score.svg", 900, 320, body)


def rule_search():
    """The tree of a document with sheet rules on three levels."""
    rows = [
        (0, "Document", None, INK),
        (1, "Sheet Rule (1 mm)", "rule", GREEN),
        (1, "Group: Brackets", None, INK),
        (2, "Sheet Rule (3 mm)", "rule", BLUE),
        (2, "Bracket A", "uses the rule of the group: 3 mm", BLUE),
        (2, "Bracket B", "uses the rule of the group: 3 mm", BLUE),
        (2, "Bracket C", None, INK),
        (3, "Sheet Rule (5 mm)", "rule", RED),
        (3, "Body", "uses its own rule: 5 mm", RED),
        (1, "Loose part", "uses the rule of the document: 1 mm", GREEN),
    ]
    body = []
    y = 40
    for depth, label, note, color in rows:
        x = 40 + depth * 36
        if depth:
            body.append(line(x - 22, y - 5, x - 6, y - 5, GRAY, 1))
            body.append(line(x - 22, y - 30, x - 22, y - 5, GRAY, 1))
        weight = "bold" if note == "rule" else "normal"
        body.append(text(x, y, label, color if note else INK, 16, "start", weight))
        if note and note != "rule":
            body.append(text(330, y, note, color, 15))
        y += 30
    save("explanation/rules-and-materials/search.svg", 720, y, body)


if __name__ == "__main__":
    bend_data()
    score()
    rule_search()
    with open(os.path.join(ROOT, "facts", "figures.log"), "a") as handle:
        handle.write("diagrams: ok\n")
