# SPDX-License-Identifier: LGPL-2.1-or-later
"""Show the task panel captures of tools/figures/panels.py on the reference pages.

    python3 tools/place_panels.py

For each modules/ROOT/images/reference/commands/<page>/panel.png, the script puts the image
under "== Options" of pages/reference/commands/<page>.adoc, if the page does not show it yet.
A person can change the title and the alternative text later; the script does not touch an
image that is on the page.
"""
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "modules", "ROOT", "images", "reference", "commands")
PAGES = os.path.join(ROOT, "modules", "ROOT", "pages", "reference", "commands")
#: The display width is this part of the captured width: the text of the panel stays near the
#: size of the text of the page.
SCALE = 0.72


def width_of(path):
    result = subprocess.run(["identify", "-format", "%w", path], capture_output=True, text=True, check=True)
    return int(result.stdout)


def block(page, title, kind, image, width):
    if kind == "job":
        alt = f"The task panel of the {title} with the Setup tab open: the groups Stock, Selection Target, Origin and Alignment, and Transform."
        caption = f"The task panel of the {title}, Setup tab"
    elif kind == "operation":
        alt = f"The task panel of the {title} operation with the Operation tab open."
        caption = f"The {title} panel, Operation tab"
    elif kind == "dressup":
        alt = f"The task panel of the {title} dressup."
        caption = f"The {title} panel"
    else:
        alt = f"The task panel of the {title}."
        caption = f"The {title} panel"
    # Quote the alt text: a comma in it would start the next attribute.
    return f".{caption}\nimage::reference/commands/{page}/panel.png[\"{alt}\",{width}]\n\n"


def main():
    changed = []
    for page in sorted(os.listdir(IMAGES)):
        image = os.path.join(IMAGES, page, "panel.png")
        adoc = os.path.join(PAGES, page + ".adoc")
        if not (os.path.exists(image) and os.path.exists(adoc)):
            continue
        text = open(adoc, encoding="utf-8").read()
        if f"reference/commands/{page}/panel.png" in text:
            continue
        heading = re.search(r"^= (.+)$", text, re.M)
        if heading is None:
            print(f"{page}: no title")
            continue
        title = heading.group(1).strip()
        tabs = os.listdir(os.path.join(IMAGES, page))
        if page == "job":
            kind = "job"
        elif page.startswith("dressup-"):
            kind = "dressup"
        elif page == "tool-controller":
            kind = "other"
        else:
            kind = "operation"
        width = round(width_of(image) * SCALE)
        insert = block(page, title, kind, image, width)
        if page == "job":
            anchor = re.search(r"^=== Job task panel\n\n.*?\n\n", text, re.M | re.S)
        else:
            anchor = re.search(r"^== Options\n\n", text, re.M)
        if anchor is None:
            print(f"{page}: no anchor")
            continue
        text = text[: anchor.end()] + insert + text[anchor.end():]
        open(adoc, "w", encoding="utf-8").write(text)
        changed.append(f"{page} ({kind}, {width} px)")
    print(f"{len(changed)} pages changed")
    for item in changed:
        print("  " + item)


if __name__ == "__main__":
    main()
