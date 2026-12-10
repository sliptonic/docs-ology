# CAM documentation style guide

Draft 0.3, 2026-12-10, for the development version (branch `main`). It is the style guide of the
Sheet Design documentation, with the examples of CAM. The organization (section 5) follows
Diátaxis. The language (sections 2 to 4) follows ASD-STE100 Simplified Technical English and
ADR-000 of the workbench.

Normative words: *must*, *must not*, *should*. `tools/lint.py` checks each *must* that a tool can
check. A *should* is a default. A page can depart from it with a reason.

## 1. Purpose and reader

The documentation describes what the CAM workbench does. It is for an end user: a person who
makes toolpaths and G-code for a CNC machine from a 3D model.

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

ADR-000 of the workbench (`src/Mod/CAM/Roadmap/ADR/ADR-000.md`) is the glossary.
`reference/glossary.adoc` is generated from it. To change a term, change ADR-000.

- Use each term as ADR-000 writes it, with its capitals: **Job**, **Model**, **Stock**,
  **Operation**, **Tool Controller**, **Tool Bit**, **Dressup**, **Post-Processor**, **Work Plane**. A menu text
  keeps the spelling of the interface ("New Toolbit").
- Do not use a word from an `_Avoid_` list. `tools/lint.py` gives a warning.
- An **Operation** makes a **Toolpath**. A **Dressup** changes the **Toolpath** of one
  **Operation**. Do not call an Operation a "step" or a "task".
- The first use of a term on a page should link to its glossary entry:
  `xref:reference/glossary.adoc#tool-controller[Tool Controller]`.
- Quote a text of the interface as the interface writes it, and mark it (section 6.3).
- Write a property name as the property editor shows it ("Final Depth"). Use the code name
  (`FinalDepth`) only in an expression or a script.
- Where a shop word differs from the term, use the term and give the shop word one time:
  "a Tool Controller (in a different program: a tool table entry)".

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
= Your first CAM job
:page-form: tutorial
:page-status: draft
:description: One sentence: what the reader makes.

== What you make
== Before you start
== Steps
=== 1. Make the Job            (one level-three heading for each stage)
== Result
== Next steps
```

- Each step gives one action and what the reader sees after it.
- A tutorial names its FreeCAD version in *Before you start*.
- A tutorial is made again, not corrected in parts, when the interface changes.

### 5.2 How-to guide

```
= Hold a part with tags
:page-form: how-to

== Before you start        (what the reader must have; optional)
== Steps
== Result                  (how the reader knows that it worked; optional)
== Related
```

The title starts with a verb and names the task.

### 5.3 Explanation

```
= Depths and heights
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
= Profile
:page-form: reference
:page-command: CAM_Profile

include::partial$generated/commands/profile.adoc[]

== Description
== Usage
== Options
== Properties
include::partial$generated/properties/profile.adoc[]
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
| Menu path | `menu:` | `menu:CAM[Profile]` |
| Button | `btn:` | `btn:[OK]` |
| Key | `kbd:` | `kbd:[Ctrl+Z]` |
| Property, checkbox, field label | bold | `*Final Depth*` |
| Dialog, tab, panel, group box name | italic | `_Depths_ group` |
| Value of a list, file name, code name, expression | monospace | `` `Climb` ``, `` `.nc` `` |
| Toolbar icon in a sentence | `image:` 16 px | `image:CAM_Profile.svg[Profile,16]` |

### 6.4 Lists

Numbered (`.`) for steps. Bulleted (`*`) for all other lists. A maximum of two levels.

### 6.5 Admonitions

`NOTE:`, `WARNING:`, and `CAUTION:` in the form of one line. `WARNING:` is for damage to a part
or a tool or a machine, for example a toolpath that cuts into a fixture. `CAUTION:` is for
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
| The glossary, the tool bit shapes page, the post-processors page | `tools/generate.py` |

A person does not edit a generated file. A tool does not change a page after it made the stub.

## 11. When a change needs documentation

The documentation must be correct, but it must not become long and pedantic. These rules decide
which FreeCAD changes need documentation work. camwatch uses them to screen each merged pull
request (PR). A writer uses them to keep an edit small.

### 11.1 The test

A merged PR needs documentation work when one of these conditions is true:

- A reader sees something wrong in the documentation: a sentence, a figure, or a code example.
- A reader, a script writer, or a post-processor author cannot do a documented task without
  something that no page gives: a step, a choice, a value, or an interface.

When nobody can name the wrong item or the missing item, the PR needs no work. Each issue gives the
kinds of work that it needs: text, figures, interface.

### 11.2 Text

1. A new command, Operation, or Dressup needs an entry in `structure.yml`. A person adds it.
2. A command, a menu entry, a task panel control, or a property that a page names is renamed or
   removed. Change each sentence that names it.
3. A default, a unit, a limit, or an output that a page gives is different. Change that sentence.
4. A new choice in a task panel gets one bullet in *Options* of the command page.
5. A procedure changes (a control moves, or the sequence of steps changes). Change the tutorial or
   the how-to guide that uses it.
6. A fix makes a documented limitation, warning, or workaround false. Remove that text.

### 11.3 Figures

7. The content of a task panel changes: a control is added, removed, renamed, or moved, a group
   changes, or a default that the panel shows changes. Capture the panel of that command again.
8. A figure shows a toolpath that the page discusses: the text refers to the figure, or the figure
   shows the result of the steps or the effect that the page explains. The PR changes the toolpath
   that the Operation makes for that case. Capture that figure again. A figure in which the
   toolpath is incidental (a hero image, a decoration, an overview of the interface) needs no new
   capture.
9. A change of appearance only (theme, colors, icons) needs no work for each PR. The full capture
   before each release (`make figures`) shows it.

### 11.4 Interface for scripts and post-processors

10. A change to an interface that a script or a custom post-processor uses needs documentation work,
    also when the graphical interface does not change. These are the interfaces:
    - Python access to a Job, an Operation, and a Tool Controller (make, change, recompute);
    - `Path.Command` and `Path.Path`;
    - the `Processor` class, its arguments and its hooks, and the `export()` and `parse()` contract of
      a legacy post-processor script;
    - the path commands that a post-processor gets (`GCode-description.md`);
    - the file format of a Machine.
11. A rename, a removal, a changed signature, and a changed behavior with the same signature are
    changes. Example: `Command.Parameters` replaces the parameters, and before it merged them.
12. A code example on a page that does not run, or that gives a different result, is wrong text.
13. The pages of this kind are `reference/python-api.adoc`, `how-to/script-a-job.adoc`,
    `how-to/customize-a-post-processor.adoc`, `explanation/post-processing.adoc`, and
    `reference/post-processors.adoc`.

### 11.5 No work

14. A fix after which the software does what the pages, the figures, and the examples show.
15. Refactoring, performance, internal code that no script and no post-processor uses, tests, CI,
    build, and translations.
16. Content that the tools make: property lists, infoboxes, menu texts, tooltips, the glossary, and
    the list of post-processors. `make facts generate` updates it. It needs no issue.
17. A feature behind the preference for experimental features, until it is not experimental.

### 11.6 Size

18. One fact has one page. The other pages link to it. A change edits that page. It edits a
    different page only when the different page has something wrong.
19. Make the smallest edit that makes the page correct. An issue for a change does not ask for
    general improvements. The improvement of pages against the current code is a different task.
20. An issue has text work on a maximum of three pages. A change that needs more pages is a
    question about the structure for the owner of `structure.yml`. Figures do not count.
21. A rare case gets no text, unless a user meets it in normal work.
22. The central pages (post-processors, Job, Machine) change only for a value that a user selects or
    sets, or for an interface change of section 11.4.
23. No history and no change notes (section 2).

## Appendix: review list

- [ ] The page is in `structure.yml`, and its form agrees.
- [ ] The headings agree with section 5.
- [ ] Each ADR-000 term is as ADR-000 writes it. No word from an avoid list.
- [ ] No sentence above 25 words. No sentence that needs the sentence before it.
- [ ] Interface texts are as the interface writes them, with the markup of section 6.3.
- [ ] `tools/lint.py` gives no error. The site builds with no warning.
