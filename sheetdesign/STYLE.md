# Sheet Design documentation style guide

Draft 0.1, 2026-11-28. The mechanics (sections 6 to 10) come from the style guide of the FreeCAD
CAM documentation (`STYLE.md` in `CAM_DOC`). The organization (section 5) follows Diátaxis. The
language (sections 2 to 4) follows ASD-STE100 Simplified Technical English and ADR-000 of the
workbench.

Normative words: *must*, *must not*, *should*. `tools/lint.py` checks each *must* that a tool can
check. A *should* is a default. A page can depart from it with a reason.

## 1. Purpose and reader

The documentation describes what the Sheet Design workbench does. It is for an end user: a person
who designs a folded part of sheet metal or of board.

The reader knows the FreeCAD interface (tree view, property editor, task panel, Sketcher). The
reader does not need to know the code. A page links to the FreeCAD wiki for interface topics.

## 2. Language

Write in Simplified Technical English.

- Use one word for one thing. The glossary gives the word (section 4).
- A sentence in a procedure has a maximum of 20 words. A sentence in a description has a maximum
  of 25 words. `tools/lint.py` gives a warning above 25.
- One instruction in one sentence. Write the instructions in the sequence that the reader does
  them.
- Use the imperative for an instruction: "Select the edge." Use the active voice.
- Use the simple present, the simple past, or the simple future.
- Do not use the "-ing" form of a verb, but a technical name can have it.
- No analogies, no metaphors, no idioms, no humor.
- No history ("in earlier versions") and no promises ("a later version will").
- Do not write "simply", "just", "please", "note that", "easy", "the user", "users".
- Address the reader as "you" in a tutorial and a how-to guide.

## 3. Sentences and paragraphs

- One topic in one paragraph. A paragraph has a maximum of six sentences.
- Use a numbered list for a sequence of steps. Use a bulleted list for a set of items.
- Start a warning with a short command. Then give the risk.
- A sentence must be clear with no help from the sentence before it. Name the subject again.

## 4. Vocabulary

ADR-000 of the workbench (`src/Mod/SheetDesign/Roadmap/ADR/ADR-000.md`) is the glossary.
`reference/glossary.adoc` is generated from it. To change a term, change ADR-000.

- Use each term as ADR-000 writes it, with its capitals: **Sheet Rule**, **Flat Pattern**,
  **Bend**, **Score**, **Panel**, **Piece**, **Fold Blank**, **Sketched Bend**.
- Do not use a word from an `_Avoid_` list. `tools/lint.py` gives a warning.
- "Bend" is a noun: a thing in the model. "Fold" is a verb or a state. A feature "adds a bend".
  A command "folds" a part.
- The first use of a term on a page should link to its glossary entry:
  `xref:reference/glossary.adoc#sheet-rule[Sheet Rule]`.
- Quote a text of the interface as the interface writes it, and mark it (section 6.3).
- Write a property name as the property editor shows it ("Bend Radius"). Use the code name
  (`BendRadius`) only in an expression or a script.
- Where the two domains have different words, use the canonical term and give the domain word
  one time: "a Bend (packaging: a score or crease)".

## 5. Page forms

Each page has one of the four Diátaxis forms. `structure.yml` gives the form. The form decides
the headings. Do not mix forms on one page: move the content to a page of the correct form and
link to it.

| Form | The reader | The page |
|---|---|---|
| Tutorial | wants to learn | A lesson with a result. Each step works. No choices, no theory. |
| How-to guide | has a task | The steps for the task. Assumes the basics. Names the alternatives in one line. |
| Reference | needs a fact | Complete and dry. The structure follows the workbench. No steps, no opinions. |
| Explanation | wants to understand | Background and reasons. No steps. Can compare and give context. |

### 5.1 Tutorial

```
= Your first sheet metal part
:page-form: tutorial
:page-status: draft
:description: One sentence: what the reader makes.

== What you make
== Before you start
== Steps
=== 1. Draw the outline        (one level-three heading for each stage)
== Result
== Next steps
```

- Each step gives one action and what the reader sees after it.
- A tutorial names its FreeCAD version in *Before you start*.
- A tutorial is made again, not corrected in parts, when the interface changes.

### 5.2 How-to guide

```
= Use the bend data of your shop
:page-form: how-to

== Before you start        (what the reader must have; optional)
== Steps
== Result                  (how the reader knows that it worked; optional)
== Related
```

The title starts with a verb and names the task.

### 5.3 Explanation

```
= The sheet model
:page-form: explanation

== Overview
(free level-two headings)
== Related
```

An explanation names the commands that use the idea and links to them. It does not list their
options.

### 5.4 Reference: a command page

One page for each command of the menu. The tools make the infobox and the property list.

```
= Flange
:page-form: reference
:page-command: SheetDesign_Flange

include::partial$generated/commands/flange.adoc[]

== Description
== Usage
== Options
== Properties
include::partial$generated/properties/flange.adoc[]
== Notes and limitations
== Related
```

- **Description**: two to six sentences. What the command makes, what it needs.
- **Usage**: the minimum steps from the selection to **OK**. A longer task is a how-to guide.
- **Options**: the task panel, one bullet for each control: `*Label*: what it does.`
- **Properties**: the generated list. Text that a person adds goes below the include.
- **Notes and limitations**: behavior that is correct but not expected, and what is not possible.

### 5.5 Reference: other pages

Tables and lists of facts. A page with `generated: true` in `structure.yml` comes from the tools
in full. Do not edit it.

## 6. AsciiDoc mechanics

### 6.1 Page attributes

Necessary on each page: the title, `:page-form:`, `:page-status:`, and `:description:` (one
sentence, for the search and for link previews). A command page also has `:page-command:`.
`:page-sources:` lists the source files that the page describes. The tools write it into a stub.

### 6.2 Cross-references

Use `xref:` with a link text. The link text is the page title or the term, not "here". In a
page, use `<<section-id,Section title>>`.

### 6.3 Interface elements

| Element | Markup | Example |
|---|---|---|
| Menu path | `menu:` | `menu:Sheet Design[Flange]` |
| Button | `btn:` | `btn:[OK]` |
| Key | `kbd:` | `kbd:[Ctrl+Z]` |
| Property, checkbox, field label | bold | `*Bend Radius*` |
| Dialog, tab, panel, group box name | italic | `_Flat Pattern_ panel` |
| Value of a list, file name, code name, expression | monospace | `` `Overlap` ``, `` `.dxf` `` |
| Toolbar icon in a sentence | `image:` 16 px | `image:SheetDesign_Flange.svg[Flange,16]` |

### 6.4 Lists

Numbered (`.`) for steps. Bulleted (`*`) for all other lists. A maximum of two levels.

### 6.5 Admonitions

`NOTE:`, `WARNING:`, and `CAUTION:` in the form of one line. `WARNING:` is for damage to a part
or a tool in production, for example a flat pattern with incorrect bend data. `CAUTION:` is for
loss of work in the document. No `TIP:` and no `IMPORTANT:`.

### 6.6 Tables

Pipe tables (`|===`) with a header row, for data that has columns. Not for layout.

### 6.7 Code

`[source,python]` for scripts. Each code block runs as the page shows it.

## 7. Status

`:page-status:` has one of these values:

| Value | Meaning |
|---|---|
| `stub` | The page is in the navigation. Its text is not written. |
| `draft` | Written, but not compared with a FreeCAD that runs. |
| `generated` | Made by the tools. |
| (empty) | A person compared the page with a FreeCAD that runs. |

`tools/status.py` counts them.

## 8. Links outside the documentation

- FreeCAD interface topics link to the wiki with the page name of the wiki, for example
  `https://wiki.freecad.org/Property_editor`.
- No links to forum topics, videos, issues, or pull requests in the text of a page.

## 9. Images

- `modules/ROOT/images/<page>/<what>.png`, with small letters and hyphens. The icons of the
  workbench are in `images/` with their source names. The tools copy them.
- One figure for one idea. The sentence before the figure refers to it.
- Alternative text is necessary. It describes the content, not the file.
- Capture rules: the default preferences, the light theme, the English interface, and metric
  units. A task panel is captured complete. No marks drawn on an image: the text has them.
- A figure comes from a script, when that is possible, so that a tool can make it again.

## 10. What a tool writes and what a person writes

| Content | Owner |
|---|---|
| `structure.yml`: the pages, their sequence, their form, their goal | A person |
| The text of a tutorial, a how-to guide, and an explanation | A person, or a writer agent with a review by a person |
| On a command page: Description, Usage, Options, Notes | A person or a writer agent |
| The infobox and the property list of a command page | `tools/generate.py`, from the workbench |
| The navigation and the lists on the section pages | `tools/generate.py`, from `structure.yml` |
| The glossary, the Box Style Catalog page, the material models page | `tools/generate.py` |

A person does not edit a generated file. A tool does not change a page after it made the stub.

## Appendix: review list

- [ ] The page is in `structure.yml`, and its form agrees.
- [ ] The headings agree with section 5.
- [ ] Each ADR-000 term is as ADR-000 writes it. No word from an avoid list.
- [ ] No sentence above 25 words. No sentence that needs the sentence before it.
- [ ] Interface texts are as the interface writes them, with the markup of section 6.3.
- [ ] `tools/lint.py` gives no error. The site builds with no warning.
