# SPDX-License-Identifier: LGPL-2.1-or-later
"""Put the command icon before each menu path of a command, as the reader sees it in FreeCAD.

    python3 ../tools/place_icons.py [--check]

For each menu:A[B > C] macro in the pages whose path is the menu path of a command of the facts,
the script puts image:<icon>[<menu text>,16] in front of it. It does not change a macro that
already has an image in front of it, or a line that already shows the icon of that command.
generate.py copies the icons to the images folder. --check only counts the missing icons and
exits with 1 if there are some.
"""
import glob
import json
import os
import re
import sys

import config

MACRO = re.compile(r"menu:([^\[\]]+)\[([^\]]*)\]")
IMAGE_BEFORE = re.compile(r"image:[^\s\[]+\[[^\]]*\]\s*$")


def menu_icons():
    facts = json.load(open(config.FACTS, encoding="utf-8"))
    found = {}
    for command in facts.get("commands", []):
        if not (command.get("menu_path") and command.get("icon") and command.get("menu")):
            continue
        text = command["menu"].replace("&", "")
        found[" > ".join(command["menu_path"] + [text])] = (command["icon"], text)
    return found


def place(line, icons):
    """The line with the icons in front of the menu paths, and the number of new icons."""
    out, last, count = [], 0, 0
    for match in MACRO.finditer(line):
        path = " > ".join([match.group(1).strip()] + [part.strip() for part in match.group(2).split(">") if part.strip()])
        entry = icons.get(path)
        before = line[:match.start()]
        if entry is None or IMAGE_BEFORE.search(before) or f"image:{entry[0]}[" in line:
            continue
        icon, text = entry
        out.append(line[last:match.start()])
        out.append(f"image:{icon}[{text},16] ")
        last = match.start()
        count += 1
    out.append(line[last:])
    return "".join(out), count


def main():
    check = "--check" in sys.argv
    icons = menu_icons()
    total, files = 0, 0
    for path in sorted(glob.glob(os.path.join(config.PAGES, "**", "*.adoc"), recursive=True)):
        lines = open(path, encoding="utf-8").read().split("\n")
        changed = 0
        in_listing = False
        for index, line in enumerate(lines):
            if line.startswith(("----", "....")):
                in_listing = not in_listing
            if in_listing or line.startswith(("=", "//", ":")):
                continue
            lines[index], count = place(line, icons)
            changed += count
        if changed:
            files += 1
            total += changed
            if not check:
                open(path, "w", encoding="utf-8").write("\n".join(lines))
    verb = "missing" if check else "placed"
    print(f"{total} icons {verb} in {files} pages")
    if check and total:
        sys.exit(1)


if __name__ == "__main__":
    main()
