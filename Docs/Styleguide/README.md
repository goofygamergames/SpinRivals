# Spin Rivals Style Guide

The visual style guide as a folder of markdown files, plus a website (`index.html`) that renders
them. **The `.md` files are the single source of truth.** Edit a file, refresh the browser, done.
The site finds files on its own: add `props-style.md` and it appears as a new section.

The guide starts mostly empty and grows as the art direction is decided. Only the Technical Spec
is filled in.

## Asset Review

Art made from this guide is filed and reviewed in [`../AssetReview/`](../AssetReview/) (http://localhost:8042).
Lessons from the reviews come back into these sections through `/asset-feedback`.

## Viewing it

Double-click `serve.bat` (or run `python serve.py` in this folder). It opens
http://localhost:8041. Opening `index.html` directly via `file://` does **not** work: browsers
block it from reading the md files, and the page will tell you so.

## Adding or editing a section

Create or edit any `*.md` file in this folder. Optional frontmatter controls presentation:

```markdown
---
title: Environment        # nav and section title (default: first heading in the file)
emoji: 🌳                 # icon (default: 📄)
order: 50                 # sort position, ascending (default: last, then alphabetical)
status: draft             # shows an "In progress" label; remove it once the section is written
hidden: true              # leave the file off the site
---

## Environment
...normal markdown...
```

- **Images:** put them in `images/` and reference them normally: `![Footman turnaround](images/footman.png)`.
  An image on its own line renders as a captioned figure.
- **Colour swatches:** an inline-code hex value like `` `#4CAF3A` `` renders with a swatch.
- Supported markdown: headings, bold/italic, inline code, code blocks, links, images, tables,
  blockquotes, nested lists, horizontal rules.
- Files starting with `_` and this README are ignored by the site.

## Files

| File | Purpose |
|---|---|
| `*.md` | Style guide sections (source of truth) |
| `images/` | Images referenced by the md files |
| `index.html` | The viewer: self-contained, no build step, no dependencies |
| `serve.py` / `serve.bat` | Local server (generates the file list on the fly) |
| `AGENTS.md` / `CLAUDE.md` | Rules for AI agents reading this guide |
