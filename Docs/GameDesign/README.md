# Spin Rivals Game Design

The game design document as a folder of markdown files, plus a website (`index.html`) that renders
them, built the same way as the [style guide](../Styleguide/README.md). **The `.md` files are the
single source of truth.** Edit a file, refresh the browser, done. The site finds files on its own:
add `kingdom.md` and it appears as a new section.

The main design is split into one file per chapter (Overview, Core Loop, Spin Draft …). References
that go deeper on one topic, such as [Ruler Avatars](ruler-avatars.md), are sections of their own
and are linked from the chapter they belong to.

## Viewing it

Double-click `serve.bat` (or run `python serve.py` in this folder). It opens
http://localhost:8043. Opening `index.html` directly via `file://` does **not** work: browsers
block it from reading the md files, and the page will tell you so.

The style guide runs on http://localhost:8041 and Asset Review on http://localhost:8042.

## Adding or editing a section

Create or edit any `*.md` file in this folder. Optional frontmatter controls presentation:

```markdown
---
title: Kingdom             # nav and section title (default: first heading in the file)
emoji: 🏯                  # icon (default: 📄)
order: 65                  # sort position, ascending (default: last, then alphabetical)
status: draft              # shows an "In progress" label; remove it once the section is decided
hidden: true               # leave the file off the site
---

## Kingdom
...normal markdown...
```

- **Links between sections:** link to the file, `[Monetization](monetization.md)`; on the site it
  jumps to that section.
- Supported markdown and images work as in the style guide (see its README).
- Files starting with `_` and this README are ignored by the site.

## Files

| File | Purpose |
|---|---|
| `*.md` | Game design chapters and references (source of truth) |
| `index.html` | The viewer: self-contained, no build step, no dependencies |
| `serve.py` / `serve.bat` | Local server (generates the file list on the fly) |
